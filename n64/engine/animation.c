#include "animation.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    uint32_t generation;
    bool sampled;
    float rotation[9],translation[3];
} cached_node_t;
typedef struct animation_pose_cache_s {
    uint16_t clip,previous;
    float frame,previous_frame,elapsed;
    uint32_t generation,queries,hits;
    cached_node_t *nodes;
} animation_pose_cache_t;

static uint16_t u16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }
static uint32_t u32(const uint8_t *p) {
    return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3];
}
static float f32(const uint8_t *p) { uint32_t bits = u32(p); float f; memcpy(&f, &bits, 4); return f; }
static bool same_float(float a,float b) { return !memcmp(&a,&b,sizeof a); }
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
            if ((int)u16(track)+1>a->node_capacity) a->node_capacity=(int)u16(track)+1;
            if (!u16(track + 2) || !u16(track + 4) ||
                !span((int)(end-off), u32(track + 8)-off, u16(track + 2), 52) ||
                !span((int)(end-off), u32(track + 12)-off, u16(track + 4), 52)) return false;
        }
    }
    a->binding_of = malloc((size_t)(instances + 1) * sizeof(int16_t));
    a->states = calloc((size_t)(a->binding_count + 1), sizeof(animation_state_t));
    a->pose_cache=calloc((size_t)(a->binding_count+1),sizeof(animation_pose_cache_t));
    if (!a->pose_cache) return false;
    for (int i=0;i<a->binding_count;++i) {
        a->pose_cache[i].nodes=calloc((size_t)(a->node_capacity ? a->node_capacity : 1),sizeof(cached_node_t));
        if (!a->pose_cache[i].nodes) return false;
    }
    if (!a->binding_of || !a->states) return false;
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
    if (!data || size < 16 || memcmp(data, "MR64AP01", 8) || u16(data + 12) != ANIM_ROLES) return false;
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
        a->program_of[instance] = (int16_t)i;
        for (int role = 0; role < ANIM_ROLES; ++role) {
            const int first = u16(b + 4 + 4 * role), count = u16(b + 6 + 4 * role);
            if (first + count > definitions) return false;
        }
        for (int k = 0; k < 6; ++k) if (!isfinite(f32(b + 32 + 4*k)) || f32(b + 32 + 4*k) < 0) return false;
    }
    for (int i = 0; i < definitions; ++i) {
        const uint8_t *d = program_definition(a, i);
        if (u16(d) >= a->clip_count || u16(d + 2) > 1 ||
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
}

void animations_control(animations_t *a, int instance, int role, float dt, float speed, uint32_t pulse) {
    if (!animations_bound(a, instance) || role < 0 || role >= ANIM_ROLES) return;
    const int binding = a->binding_of[instance];
    animation_state_t *s = &a->states[binding];
    s->blend_elapsed=fminf(.3f,s->blend_elapsed+dt);
    if (a->program && a->program_of[instance] >= 0) {
        const uint8_t *b = program_binding(a, a->program_of[instance]);
        const int first = u16(b + 4 + 4*role), count = u16(b + 6 + 4*role);
        if (!count) { s->clip = 0xffff; s->definition = 0xffff; return; }
        const bool sequence = role == ANIM_IDLE && (u16(b + 2) & 1);
        if (s->definition == 0xffff || s->role != role || s->pulse != pulse) {
            s->random = s->random * 1664525u + 1013904223u;
            const int choice = sequence ? 0 : (int)(s->random % (uint32_t)count);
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
        } else s->frame = last;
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

static const uint8_t *segment(const uint8_t *keys, int count, float frame, float *t, const uint8_t **next) {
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

static void slerp(const float p[4], const float q[4], float t, float out[4]) {
    float dot = 0;
    for (int k = 0; k < 4; ++k) dot += p[k] * q[k];
    // Authored KIP controls retain their quaternion signs along the curve.
    float a = 1 - t, b = t;
    if (dot < .9995f) {
        const float theta = acosf(fmaxf(-1,fminf(1, dot))), sine = sinf(theta);
        a = sinf((1 - t) * theta) / sine;
        b = sinf(t * theta) / sine;
    }
    float norm = 0;
    for (int k = 0; k < 4; ++k) { out[k] = a * p[k] + b * q[k]; norm += out[k] * out[k]; }
    norm = sqrtf(norm);
    if (norm > 0) for (int k = 0; k < 4; ++k) out[k] /= norm;
}

static bool sample_curve(const animations_t *a, int clip, int node, float frame, float q[4], float pos[3]) {
    if (!a->data || clip < 0 || clip >= a->clip_count) return false;
    const uint8_t *c = clip_at(a, clip);
    if (!u16(c+10)) return false;
    const uint32_t base=u32(c+16);
    const uint8_t *chunk=a->payload ? a->payload(a->payload_ctx,clip) : a->data+base;
    if (!chunk) return false;
    const uint8_t *track=chunk;
    int found = -1;
    for (int i = 0; i < u16(c + 10); ++i)
        if (u16(track + 16 * i) == node) { found = i; break; }
    if (found < 0) return false;
    track += 16 * found;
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
        slerp(q, end, t, linear); slerp(ca, cb, t, curve);
        slerp(linear, curve, 2 * t * (1 - t), q);
    }
    return true;
}

static void quaternion_matrix(const float q[4],float r[9]) {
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

bool animations_sample_blended(const animations_t *a,int previous,float old_frame,int current,
                               float frame,float elapsed,int node,float r[9],float pos[3]) {
    float q[4],old_q[4],old_pos[3];
    if (!sample_curve(a,current,node,frame,q,pos)) return false;
    if (elapsed<.3f && sample_curve(a,previous,node,old_frame,old_q,old_pos)) {
        const float t=fminf(1,fmaxf(0,elapsed/.3f)),weight=t*t*(3-2*t);
        float dot=0;
        for (int k=0;k<4;++k) dot+=old_q[k]*q[k];
        // Cross-clip blending chooses a common hemisphere; authored curve
        // controls above retain their signs.
        if (dot<0) for (int k=0;k<4;++k) old_q[k]=-old_q[k];
        slerp(old_q,q,weight,q);
        for (int k=0;k<3;++k) pos[k]=old_pos[k]+weight*(pos[k]-old_pos[k]);
    }
    quaternion_matrix(q,r); return true;
}

bool animations_pose(const animations_t *a, int instance, int node, float r[9], float t[3]) {
    if (!animations_bound(a, instance)) return false;
    const animation_state_t *s = &a->states[a->binding_of[instance]];
    if (s->clip == 0xffff) return false;
    const uint8_t *clip = clip_at(a, s->clip);
    const float last = (float)u16(clip + 8) - 1;
    float frame = s->seconds * f32(clip + 12);
    if (a->program && s->definition != 0xffff) frame = s->frame;
    else if (s->role == ANIM_DEATH) frame = fminf(frame, last);
    else frame = last > 0 ? fmodf(frame, last) : 0;
    if (node<0 || node>=a->node_capacity) return false;
    animation_pose_cache_t *cache=&a->pose_cache[a->binding_of[instance]];
    ++cache->queries;
    if (!cache->generation || cache->clip!=s->clip || cache->previous!=s->previous_clip ||
        !same_float(cache->frame,frame) || !same_float(cache->previous_frame,s->previous_frame) ||
        !same_float(cache->elapsed,s->blend_elapsed)) {
        cache->clip=s->clip;cache->previous=s->previous_clip;cache->frame=frame;
        cache->previous_frame=s->previous_frame;cache->elapsed=s->blend_elapsed;
        if (!++cache->generation) {
            memset(cache->nodes,0,(size_t)a->node_capacity*sizeof(cached_node_t));cache->generation=1;
        }
    }
    cached_node_t *cached=&cache->nodes[node];
    if (cached->generation==cache->generation) ++cache->hits;
    else {
        cached->sampled=animations_sample_blended(a,s->previous_clip,s->previous_frame,s->clip,frame,
                                                s->blend_elapsed,node,cached->rotation,cached->translation);
        cached->generation=cache->generation;
    }
    if (cached->sampled) { memcpy(r,cached->rotation,sizeof cached->rotation);memcpy(t,cached->translation,sizeof cached->translation); }
    return cached->sampled;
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

void animations_cache_stats(const animations_t *a,uint32_t *queries,uint32_t *hits) {
    *queries=*hits=0;
    if (a->pose_cache) for (int i=0;i<a->binding_count;++i) {
        *queries+=a->pose_cache[i].queries;*hits+=a->pose_cache[i].hits;
    }
}
