#include "animation.h"
#include "pose_text.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

enum { POSE_CACHE_COUNT = 128, POSE_CACHE_WAYS=4, POSE_CACHE_SETS=POSE_CACHE_COUNT/POSE_CACHE_WAYS };
typedef struct {
    animation_pose_key_t animation;
    int32_t node;
} pose_key_t;
typedef struct {
    pose_key_t key;
    float rotation[9], translation[3];
    bool valid, sampled;
} pose_sample_t;
// Immutable quaternion endpoint pairs share angular parameters across frames.
// Cache only values keyed by file offset, never an evictable payload pointer.
typedef struct { float theta,sine; bool spherical; } slerp_parameters_t;
typedef struct {
    uint32_t offset;
    slerp_parameters_t parameters[2];
    bool valid;
} rotation_segment_t;
enum { ROTATION_CACHE_BITS=9, ROTATION_CACHE_COUNT=1u<<ROTATION_CACHE_BITS };
typedef struct {
    pose_sample_t samples[POSE_CACHE_COUNT];
    uint32_t used[POSE_CACHE_COUNT],clock;
    rotation_segment_t rotations[ROTATION_CACHE_COUNT];
} pose_cache_t;
_Static_assert(sizeof(pose_key_t)==20,"pose key has no padding");
static uint32_t float_bits(float value) {
    uint32_t bits; memcpy(&bits,&value,sizeof bits); return bits;
}

#ifdef N64
// The N64 is big-endian like the asset files: load the same bits directly.
static uint16_t u16(const uint8_t *p) { uint16_t v; memcpy(&v,p,sizeof v); return v; }
static uint32_t u32(const uint8_t *p) { uint32_t v; memcpy(&v,p,sizeof v); return v; }
#else
static uint16_t u16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }
static uint32_t u32(const uint8_t *p) {
    return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3];
}
#endif
static float f32(const uint8_t *p) { uint32_t bits = u32(p); float f; memcpy(&f, &bits, 4); return f; }
static bool span(int size, uint32_t off, uint32_t count, uint32_t width) {
    return off <= (uint32_t)size && count <= ((uint32_t)size - off) / width;
}
static const uint8_t *clip_at(const animations_t *a, int clip) { return a->data + 16 + 20 * clip; }
static const uint8_t *binding_at(const animations_t *a, int binding) {
    return a->data + 16 + 20 * a->clip_count + 16 * binding;
}

bool animations_init_stream(animations_t *a,const uint8_t *data,int header_size,int size,int instances,
                            void *ctx,const uint8_t *(*payload)(void *,int)) {
    memset(a, 0, sizeof *a);
    if (!data || header_size < 16 || header_size>size || size < 16 || memcmp(data, "MR64AN01", 8) || instances < 0) return false;
    a->data = data; a->size = size; a->payload_ctx=ctx; a->payload=payload;
    a->clip_count = u16(data + 8); a->binding_count = u16(data + 10); a->instance_count = instances;
    if (!span(header_size, 16, (uint32_t)a->clip_count, 20) ||
        !span(header_size, 16 + 20u * (uint32_t)a->clip_count, (uint32_t)a->binding_count, 16)) return false;
    a->consecutive_tracks = true;
    for (int c = 0; c < a->clip_count; ++c) {
        const uint8_t *clip = clip_at(a, c);
        const uint32_t off = u32(clip + 16), tracks = u16(clip + 10);
        if (u16(clip + 8) < 1 || !(f32(clip + 12) > 0) || !span(size, off, tracks, 16)) return false;
        const uint32_t end=c+1<a->clip_count ? u32(clip_at(a,c+1)+16) : (uint32_t)size;
        if (end<off || end>(uint32_t)size || !span((int)(end-off),0,tracks,16)) return false;
        const uint8_t *chunk=tracks ? (payload ? payload(ctx,c) : data+off) : NULL;
        if (tracks && !chunk) return false;
        for (uint32_t t = 0; t < tracks; ++t) {
            const uint8_t *track = chunk + 16 * t;
            if (u16(track) != t + 1) a->consecutive_tracks = false;
            if (!u16(track + 2) || !u16(track + 4) ||
                !span((int)(end-off), u32(track + 8)-off, u16(track + 2), 52) ||
                !span((int)(end-off), u32(track + 12)-off, u16(track + 4), 52)) return false;
        }
    }
    a->binding_of = malloc((size_t)(instances + 1) * sizeof(int16_t));
    a->states = calloc((size_t)(a->binding_count + 1), sizeof(animation_state_t));
    if (!a->binding_of || !a->states) return false;
    // Optional derived cache: allocation failure retains the direct sampler.
    a->pose_cache=calloc(1,sizeof(pose_cache_t));
    for (int i = 0; i < instances; ++i) a->binding_of[i] = -1;
    for (int i = 0; i < a->binding_count; ++i) {
        const uint8_t *b = binding_at(a, i);
        const int instance = u16(b);
        if (instance >= instances || a->binding_of[instance] >= 0) return false;
        for (int role = 0; role < ANIM_LEGACY_ROLES; ++role) {
            const int clip = u16(b + 2 + 2 * role);
            if (clip != 0xffff && clip >= a->clip_count) return false;
        }
        a->binding_of[instance] = (int16_t)i;
        a->states[i].clip = u16(b + 2);
        a->states[i].definition = 0xffff;
        a->states[i].previous_clip = 0xffff;
        a->states[i].random = 1u + (uint32_t)i;
    }
    return true;
}

bool animations_init(animations_t *a,const uint8_t *data,int size,int instances) {
    return animations_init_stream(a,data,size,size,instances,NULL,NULL);
}

static const uint8_t *program_binding(const animations_t *a, int index) {
    return a->program + 16 + 56 * index;
}

static const uint8_t *program_definition(const animations_t *a, int index) {
    return a->program + 16 + 56 * a->program_bindings + 24 * index;
}

bool animations_program(animations_t *a, const uint8_t *data, int size) {
    if (!data || size < 16 || u16(data + 12) != ANIM_ROLES) return false;
    const bool weighted_program = !memcmp(data, "MR64AP02", 8);
    if (!weighted_program && memcmp(data, "MR64AP01", 8)) return false;
    const int bindings = u16(data + 8), definitions = u16(data + 10);
    if (size != 16 + 56 * bindings + 24 * definitions) return false;
    a->program = data; a->program_bindings = bindings; a->program_definitions = definitions;
    a->program_of = malloc((size_t)(a->instance_count + 1) * sizeof(int16_t));
    if (!a->program_of) return false;
    for (int i = 0; i < a->instance_count; ++i) a->program_of[i] = -1;
    for (int i = 0; i < bindings; ++i) {
        const uint8_t *b = program_binding(a, i);
        const int instance = u16(b);
        if (!animations_bound(a, instance) || a->program_of[instance] >= 0) return false;
        const int flags = u16(b + 2);
        if (flags > (weighted_program ? 2 : 1)) return false;
        a->program_of[instance] = (int16_t)i;
        for (int role = 0; role < ANIM_ROLES; ++role) {
            const int first = u16(b + 4 + 4 * role), count = u16(b + 6 + 4 * role);
            if (first + count > definitions) return false;
            if (flags == 2 && role == ANIM_IDLE) {
                if (count < 2) return false;
                for (int k = 0; k < count; ++k) {
                    const uint16_t bits = u16(program_definition(a, first + k) + 2);
                    if (!(bits >> 1) || (bits & 1)) return false;
                }
            }
        }
        for (int k = 0; k < 6; ++k) if (!isfinite(f32(b + 32 + 4*k)) || f32(b + 32 + 4*k) < 0) return false;
    }
    for (int i = 0; i < definitions; ++i) {
        const uint8_t *d = program_definition(a, i);
        if (u16(d) >= a->clip_count || (!weighted_program && u16(d + 2) > 1) ||
            !isfinite(f32(d + 4)) || f32(d + 4) < 0 ||
            !isfinite(f32(d + 8)) || f32(d + 8) < f32(d + 4) ||
            !isfinite(f32(d + 12)) || f32(d + 12) < 0 ||
            !isfinite(f32(d + 16)) || f32(d + 16) < 0 ||
            !isfinite(f32(d + 20)) || f32(d + 20) < 0) return false;
    }
    animations_reset(a);
    return true;
}

bool animations_bound(const animations_t *a, int instance) {
    return a->data && instance >= 0 && instance < a->instance_count && a->binding_of[instance] >= 0;
}

void animations_reset(animations_t *a) {
    for (int i = 0; i < a->binding_count; ++i) {
        memset(&a->states[i], 0, sizeof a->states[i]);
        a->states[i].clip = u16(binding_at(a, i) + 2);
        a->states[i].definition = 0xffff;
        a->states[i].previous_clip = 0xffff;
        a->states[i].random = 1u + (uint32_t)i;
    }
}

void animations_step(animations_t *a, int instance, int role, float dt) {
    animations_control(a, instance, role, dt, 0, 0);
}

static void select_definition(animations_t *a, animation_state_t *s, int definition, int role, int choice,float dt) {
    const uint8_t *d = program_definition(a, definition);
    const uint16_t next_clip=u16(d);
    if (!s->revision) s->previous_clip=0xffff;
    else if (s->clip!=next_clip) {
        s->previous_clip=s->clip; s->previous_frame=s->frame; s->blend_elapsed=dt;
    }
    s->definition = (uint16_t)definition; s->choice = (uint16_t)choice;
    s->role = (uint8_t)role; s->clip = u16(d); s->seconds = 0;
    s->frame = f32(d + 12); s->finished = false;
    ++s->revision; s->loops = 0;
    s->random = s->random * 1664525u + 1013904223u;
    const float unit = (float)(s->random >> 8) / 16777216.f;
    s->fps = f32(d + 4) + (f32(d + 8) - f32(d + 4)) * unit;
    s->duration = f32(d + 16) + fmaxf(0, f32(d + 20) - f32(d + 16)) * unit;
    if (a->on_entry) a->on_entry(a->entry_ctx, definition);
}

// Each candidate has MAX_REPEAT 1. The number of traversals inside the
// selected clip is independent and is handled by the finite playback clock.
static int weighted_choice(const animations_t *a, int first, int count, int exclude, uint32_t random) {
    uint32_t total = 0;
    for (int i = 0; i < count; ++i)
        if (i != exclude) total += u16(program_definition(a, first + i) + 2) >> 1;
    uint32_t draw = (uint32_t)(((uint64_t)random * total) >> 32);
    for (int i = 0; i < count; ++i) {
        if (i == exclude) continue;
        uint32_t weight = u16(program_definition(a, first + i) + 2) >> 1;
        if (draw < weight) return i;
        draw -= weight;
    }
    return 0;
}

void animations_control(animations_t *a, int instance, int role, float dt, float speed, uint32_t pulse) {
    if (!animations_bound(a, instance) || role < 0 || role >= ANIM_ROLES) return;
    const int binding = a->binding_of[instance];
    animation_state_t *s = &a->states[binding];
    s->blend_elapsed=fminf(.3f,s->blend_elapsed+dt);
    if (a->program && a->program_of[instance] >= 0) {
        const uint8_t *b = program_binding(a, a->program_of[instance]);
        const int first = u16(b + 4 + 4*role), count = u16(b + 6 + 4*role);
        // An absent death definition leaves the native controller's current
        // animation running during the actor's remaining lifetime.
        const bool retain = !count && role == ANIM_DEATH;
        if (retain && s->definition == 0xffff) return;
        if (!count && !retain) { s->clip = 0xffff; s->definition = 0xffff; return; }
        const bool sequence = !retain && role == ANIM_IDLE && (u16(b + 2) & 1);
        const bool weighted = !retain && role == ANIM_IDLE && u16(b + 2) == 2;
        const bool advance = weighted && s->role == role && s->finished;
        if (!retain && (advance || s->definition == 0xffff || s->role != role || s->pulse != pulse)) {
            s->random = s->random * 1664525u + 1013904223u;
            int choice = sequence ? 0 : (int)(s->random % (uint32_t)count);
            if (weighted) choice = weighted_choice(a, first, count, advance ? s->choice : -1, s->random);
            select_definition(a, s, first + choice, role, choice,dt);
            s->pulse = pulse;
            return;
        }
        const uint8_t *d = program_definition(a, s->definition);
        s->seconds += dt;
        if (sequence && f32(d + 16) > 0 && s->seconds >= s->duration) {
            const int next = (s->choice + 1) % count;
            select_definition(a, s, first + next, role, next,dt);
            return;
        }
        if (role == ANIM_MOVE || role == ANIM_RUN) {
            const uint8_t *rates = b + 32 + (role == ANIM_RUN ? 12 : 0);
            if (f32(rates) > 0) s->fps = fmaxf(f32(rates + 8), speed * f32(rates + 4) / f32(rates));
        }
        s->frame += s->fps * dt;
        const float last = (float)u16(clip_at(a, s->clip) + 8) - 1;
        if (u16(d + 2) & 1) {
            if (last > 0) { s->loops += (uint32_t)(s->frame / last); s->frame = fmodf(s->frame, last); }
            else s->frame = 0;
        }
        else if (!s->finished && last > 0) {
            const uint32_t wraps = (uint32_t)(s->frame / last);
            const uint32_t repetitions = (uint32_t)fmaxf(1, f32(d + 20));
            s->loops += wraps;
            s->finished = s->loops >= repetitions;
            s->frame = s->finished ? last : fmodf(s->frame, last);
        } else {
            s->frame = last;
            if (weighted && last == 0) s->finished = true;
        }
        return;
    }
    if (role >= ANIM_LEGACY_ROLES) role = ANIM_IDLE;
    const int clip = u16(binding_at(a, binding) + 2 + 2 * role);
    if (s->clip != clip || s->role != role) s->seconds = 0;
    else s->seconds += dt;
    s->clip = (uint16_t)clip; s->role = (uint8_t)role;
}

bool animations_visible(const animations_t *a, int instance) {
    if (!animations_bound(a, instance)) return false;
    const animation_state_t *s = &a->states[a->binding_of[instance]];
    if (s->clip == 0xffff) return false;
    const uint8_t *clip = clip_at(a, s->clip);
    if (a->program && s->definition != 0xffff) return s->role != ANIM_DEATH || !s->finished;
    return s->role != ANIM_DEATH || s->seconds * f32(clip + 12) < (float)u16(clip + 8);
}

MR64_POSE_TEXT static const uint8_t *segment(const uint8_t *keys, int count, float frame, float *t, const uint8_t **next) {
    int k = 0;
    while (k + 1 < count && f32(keys + 52 * (k + 1)) <= frame) ++k;
    const uint8_t *key = keys + 52 * k;
    *next = k + 1 < count ? key + 52 : NULL;
    const float width = *next ? f32(*next) - f32(key) : 0;
    *t = width > 0 ? fminf(1, fmaxf(0, (frame - f32(key)) / width)) : 0;
    return key;
}

bool animations_crossed(const animation_state_t *s, const animation_cursor_t *previous, float frame) {
    if (s->definition == 0xffff) return false;
    if (s->revision != previous->revision) return fabsf(frame - s->frame) < .0001f;
    if (s->loops > previous->loops && !s->finished)
        return frame > previous->frame || frame <= s->frame;
    return frame > previous->frame && frame <= s->frame;
}

static void quaternion(const uint8_t *p, float q[4]) { for (int k = 0; k < 4; ++k) q[k] = f32(p + 4 * k); }

MR64_POSE_TEXT static slerp_parameters_t slerp_parameters(const float p[4],const float q[4]) {
    float dot=0;
    for (int k=0;k<4;++k) dot+=p[k]*q[k];
    slerp_parameters_t parameters={.spherical=dot<.9995f};
    if (parameters.spherical) {
        parameters.theta=acosf(fmaxf(-1,fminf(1,dot)));
        parameters.sine=sinf(parameters.theta);
    }
    return parameters;
}
MR64_POSE_TEXT static void slerp_evaluate(const float p[4],const float q[4],float t,float out[4],
                           const slerp_parameters_t *parameters) {
    float a=1-t,b=t;
    if (parameters->spherical) {
        a=sinf((1-t)*parameters->theta)/parameters->sine;
        b=sinf(t*parameters->theta)/parameters->sine;
    }
    float norm=0;
    for (int k=0;k<4;++k) {out[k]=a*p[k]+b*q[k];norm+=out[k]*out[k];}
    norm=sqrtf(norm);
    if (norm>0) for (int k=0;k<4;++k) out[k]/=norm;
}
static void slerp(const float p[4],const float q[4],float t,float out[4]) {
    const slerp_parameters_t parameters=slerp_parameters(p,q);
    slerp_evaluate(p,q,t,out,&parameters);
}

// Drawing-only interpolation for the player ROMs: normalized lerp with
// Kapoulkine's corrected blend factor ("onlerp", 2015). For quaternion
// dot >= 0 it stays within 0.045 degrees of slerp (checked over 0-180 degree
// spans) without acosf or sinf. Negative-dot spans keep exact slerp. Gameplay
// sampling, attachments and every exact-replay ROM keep the exact path.
bool animations_fast_draw;
MR64_POSE_TEXT static void draw_slerp(const float p[4],const float q[4],float t,float out[4]) {
    float dot=0;
    for (int k=0;k<4;++k) dot+=p[k]*q[k];
    if (dot<0) { slerp(p,q,t,out); return; }
    const float A=1.0904f+dot*(-3.2452f+dot*(3.55645f-dot*1.43519f));
    const float B=0.848013f+dot*(-1.06021f+dot*0.215638f);
    const float h=t-.5f,k=A*h*h+B;
    const float u=t+t*h*(t-1)*k,a=1-u;
    float norm=0;
    for (int i=0;i<4;++i) {out[i]=a*p[i]+u*q[i];norm+=out[i]*out[i];}
    if (!(norm>0)) { memcpy(out,q,4*sizeof *out); return; }
    const float inverse=1/sqrtf(norm);
    for (int i=0;i<4;++i) out[i]*=inverse;
}

MR64_POSE_TEXT static bool sample_curve_mode(const animations_t *a, int clip, int node, float frame, float q[4], float pos[3],
                                             bool draw) {
    if (!a->data || clip < 0 || clip >= a->clip_count) return false;
    const uint8_t *c = clip_at(a, clip);
    if (!u16(c+10)) return false;
    const uint32_t base=u32(c+16);
    const uint8_t *chunk=a->payload ? a->payload(a->payload_ctx,clip) : a->data+base;
    if (!chunk) return false;
    const int count = u16(c + 10);
    const uint8_t *track;
    if (a->consecutive_tracks) {
        if (node < 1 || node > count) return false;
        track = chunk + 16 * (node - 1);
    } else {
        int i = 0;
        while (i < count && u16(chunk + 16 * i) != node) ++i;
        if (i == count) return false;
        track = chunk + 16 * i;
    }
    float t;
    const uint8_t *next;
    const uint8_t *p = segment(chunk + (u32(track + 8)-base), u16(track + 2), frame, &t, &next);
    for (int k = 0; k < 3; ++k) {
        const uint8_t *v = p + 4 + 16 * k;
        pos[k] = f32(v) + f32(v + 4) * t + f32(v + 8) * t * t + f32(v + 12) * t * t * t;
    }
    p = segment(chunk + (u32(track + 12)-base), u16(track + 4), frame, &t, &next);
    quaternion(p + 4, q);
    if (next) {
        float end[4], ca[4], cb[4], linear[4], curve[4];
        quaternion(next + 4, end); quaternion(p + 20, ca); quaternion(p + 36, cb);
        if (draw) {
            draw_slerp(q,end,t,linear);draw_slerp(ca,cb,t,curve);
            draw_slerp(linear,curve,2*t*(1-t),q);
            return true;
        }
        if (a->pose_cache) {
            pose_cache_t *cache=a->pose_cache;
            const uint32_t offset=base+(uint32_t)(p-chunk);
            const uint32_t hash=(offset>>2)*UINT32_C(2654435761);
            rotation_segment_t *segment=&cache->rotations[hash>>(32-ROTATION_CACHE_BITS)];
            if (!segment->valid || segment->offset!=offset) {
                segment->parameters[0]=slerp_parameters(q,end);
                segment->parameters[1]=slerp_parameters(ca,cb);
                segment->offset=offset;segment->valid=true;
            }
            slerp_evaluate(q,end,t,linear,&segment->parameters[0]);
            slerp_evaluate(ca,cb,t,curve,&segment->parameters[1]);
        } else {
            slerp(q,end,t,linear);slerp(ca,cb,t,curve);
        }
        slerp(linear, curve, 2 * t * (1 - t), q);
    }
    return true;
}
MR64_POSE_TEXT static bool sample_curve(const animations_t *a, int clip, int node, float frame, float q[4], float pos[3]) {
    return sample_curve_mode(a,clip,node,frame,q,pos,false);
}

MR64_POSE_TEXT static void quaternion_matrix(const float q[4],float r[9]) {
    const float x = q[0], y = q[1], z = q[2], w = q[3];
    const float matrix[9] = {1 - 2 * (y*y + z*z), 2 * (x*y - z*w), 2 * (x*z + y*w),
                           2 * (x*y + z*w), 1 - 2 * (x*x + z*z), 2 * (y*z - x*w),
                           2 * (x*z - y*w), 2 * (y*z + x*w), 1 - 2 * (x*x + y*y)};
    // KIP rotations use the same row-vector convention as VRX transforms.
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j) r[3 * i + j] = matrix[3 * j + i];
}

bool animations_sample(const animations_t *a,int clip,int node,float frame,float r[9],float pos[3]) {
    float q[4];
    if (!sample_curve(a,clip,node,frame,q,pos)) return false;
    quaternion_matrix(q,r); return true;
}

MR64_POSE_TEXT static bool sample_blended_mode(const animations_t *a,int previous,float old_frame,int current,
                               float frame,float elapsed,int node,float r[9],float pos[3],bool draw) {
    float q[4],old_q[4],old_pos[3];
    if (!sample_curve_mode(a,current,node,frame,q,pos,draw)) return false;
    if (elapsed<.3f && sample_curve_mode(a,previous,node,old_frame,old_q,old_pos,draw)) {
        const float t=fminf(1,fmaxf(0,elapsed/.3f)),weight=t*t*(3-2*t);
        float dot=0;
        for (int k=0;k<4;++k) dot+=old_q[k]*q[k];
        // Cross-clip blending chooses a common hemisphere; authored curve
        // controls above retain their signs.
        if (dot<0) for (int k=0;k<4;++k) old_q[k]=-old_q[k];
        if (draw) draw_slerp(old_q,q,weight,q); else slerp(old_q,q,weight,q);
        for (int k=0;k<3;++k) pos[k]=old_pos[k]+weight*(pos[k]-old_pos[k]);
    }
    quaternion_matrix(q,r); return true;
}
MR64_POSE_TEXT bool animations_sample_blended(const animations_t *a,int previous,float old_frame,int current,
                               float frame,float elapsed,int node,float r[9],float pos[3]) {
    return sample_blended_mode(a,previous,old_frame,current,frame,elapsed,node,r,pos,false);
}

MR64_POSE_TEXT bool animations_pose_key(const animations_t *a,int instance,animation_pose_key_t *key) {
    if (!animations_bound(a, instance)) return false;
    const animation_state_t *s = &a->states[a->binding_of[instance]];
    if (s->clip == 0xffff) return false;
    const uint8_t *clip = clip_at(a, s->clip);
    const float last = (float)u16(clip + 8) - 1;
    float frame = s->seconds * f32(clip + 12);
    if (a->program && s->definition != 0xffff) frame = s->frame;
    else if (s->role == ANIM_DEATH) frame = fminf(frame, last);
    else frame = last > 0 ? fmodf(frame, last) : 0;
    // A completed or absent blend never reads the previous clip. Canonicalize
    // only those ignored inputs so equal samples can be shared across bodies.
    const bool blending=s->blend_elapsed<.3f && s->previous_clip<a->clip_count;
    *key=(animation_pose_key_t){s->clip,blending ? s->previous_clip : 0xffff,
        float_bits(frame),blending ? float_bits(s->previous_frame) : 0,
        blending ? float_bits(s->blend_elapsed) : 0};
    return true;
}

MR64_POSE_TEXT bool animations_pose(const animations_t *a, int instance, int node, float r[9], float t[3]) {
    animation_pose_key_t key;
    return animations_pose_key(a,instance,&key) && animations_sample_key(a,&key,node,r,t);
}

MR64_POSE_TEXT bool animations_sample_key(const animations_t *a,const animation_pose_key_t *k,
                                          int node,float r[9],float t[3]) {
    const pose_key_t key={.animation=*k,.node=node};
    float frame,old_frame,blend;
    memcpy(&frame,&k->frame,sizeof frame);memcpy(&old_frame,&k->old_frame,sizeof old_frame);
    memcpy(&blend,&k->blend,sizeof blend);
    // An absent previous clip makes elapsed irrelevant to the sampler.
    if (k->previous==0xffff) blend=.3f;
    if (!a->pose_cache)
        return animations_sample_blended(a,k->previous,old_frame,k->clip,frame,blend,node,r,t);
    pose_cache_t *cache=a->pose_cache;
    const uint32_t base=POSE_CACHE_WAYS*(((uint32_t)k->clip*33u+(uint32_t)node)&(POSE_CACHE_SETS-1));
    pose_sample_t *sample=NULL,*empty=NULL;
    uint32_t oldest=base;
    for (int way=0;way<POSE_CACHE_WAYS;++way) {
        const uint32_t index=base+way;
        pose_sample_t *entry=&cache->samples[index];
        if (entry->valid) {
            if (!memcmp(&entry->key,&key,sizeof key)) { sample=entry;break; }
            if ((int32_t)(cache->used[index]-cache->used[oldest])<0) oldest=index;
        } else if (!empty) empty=entry;
    }
    if (!sample) {
        sample=empty ? empty : &cache->samples[oldest];
        sample->sampled=animations_sample_blended(a,k->previous,old_frame,
            k->clip,frame,blend,node,sample->rotation,sample->translation);
        sample->key=key;sample->valid=true;
    }
    cache->used[sample-cache->samples]=++cache->clock;
    if (sample->sampled) {
        memcpy(r,sample->rotation,sizeof sample->rotation);
        memcpy(t,sample->translation,sizeof sample->translation);
    }
    return sample->sampled;
}

MR64_POSE_TEXT bool animations_sample_key_draw(const animations_t *a,const animation_pose_key_t *k,
                                               int node,float r[9],float t[3]) {
    if (!animations_fast_draw) return animations_sample_key(a,k,node,r,t);
    // Approximate samples never enter the shared exact cache. In RBOSS almost
    // every drawn key is new, and probing caches cost more than it saved.
    float frame,old_frame,blend;
    memcpy(&frame,&k->frame,sizeof frame);memcpy(&old_frame,&k->old_frame,sizeof old_frame);
    memcpy(&blend,&k->blend,sizeof blend);
    if (k->previous==0xffff) blend=.3f;
    return sample_blended_mode(a,k->previous,old_frame,k->clip,frame,blend,node,r,t,true);
}

void animations_reset_instance(animations_t *a,int instance) {
    if (!animations_bound(a,instance)) return;
    const int i=a->binding_of[instance];
    memset(&a->states[i],0,sizeof a->states[i]);
    a->states[i].clip=u16(binding_at(a,i)+2);
    a->states[i].definition=0xffff;
    a->states[i].previous_clip=0xffff;
    a->states[i].random=1u+(uint32_t)i;
}

bool animations_reaches(const animations_t *a,int instance,float dt,float cue_frame) {
    if (!animations_bound(a,instance)) return false;
    const animation_state_t *s=&a->states[a->binding_of[instance]];
    if (s->role!=ANIM_HIT || s->definition==0xffff || s->clip==0xffff) return false;
    const float next=s->frame+s->fps*dt;
    if (cue_frame>=0) return next>=cue_frame;
    if (s->finished) return true;
    const uint8_t *d=program_definition(a,s->definition);
    if (u16(d+2)&1) return false;
    const float last=(float)u16(clip_at(a,s->clip)+8)-1;
    if (last<=0) return true;
    return s->loops+(uint32_t)(next/last)>=(uint32_t)fmaxf(1,f32(d+20));
}
