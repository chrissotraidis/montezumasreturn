#include "animation.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

static uint16_t u16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }
static uint32_t u32(const uint8_t *p) {
    return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3];
}
static float f32(const uint8_t *p) { uint32_t bits = u32(p); float f; memcpy(&f, &bits, 4); return f; }
static bool span(int size, uint32_t off, uint32_t count, uint32_t width) {
    return off <= (uint32_t)size && count <= ((uint32_t)size - off) / width;
}
static const uint8_t *clip_at(const animations_t *a, int clip) { return a->data + 16 + 20 * clip; }
static const uint8_t *binding_at(const animations_t *a, int binding) {
    return a->data + 16 + 20 * a->clip_count + 16 * binding;
}

bool animations_init(animations_t *a, const uint8_t *data, int size, int instances) {
    memset(a, 0, sizeof *a);
    if (!data || size < 16 || memcmp(data, "MR64AN01", 8) || instances < 0) return false;
    a->data = data; a->size = size;
    a->clip_count = u16(data + 8); a->binding_count = u16(data + 10); a->instance_count = instances;
    if (!span(size, 16, (uint32_t)a->clip_count, 20) ||
        !span(size, 16 + 20u * (uint32_t)a->clip_count, (uint32_t)a->binding_count, 16)) return false;
    for (int c = 0; c < a->clip_count; ++c) {
        const uint8_t *clip = clip_at(a, c);
        const uint32_t off = u32(clip + 16), tracks = u16(clip + 10);
        if (u16(clip + 8) < 1 || !(f32(clip + 12) > 0) || !span(size, off, tracks, 16)) return false;
        for (uint32_t t = 0; t < tracks; ++t) {
            const uint8_t *track = data + off + 16 * t;
            if (!u16(track + 2) || !u16(track + 4) ||
                !span(size, u32(track + 8), u16(track + 2), 52) ||
                !span(size, u32(track + 12), u16(track + 4), 52)) return false;
        }
    }
    a->binding_of = malloc((size_t)(instances + 1) * sizeof(int16_t));
    a->states = calloc((size_t)(a->binding_count + 1), sizeof(animation_state_t));
    if (!a->binding_of || !a->states) return false;
    for (int i = 0; i < instances; ++i) a->binding_of[i] = -1;
    for (int i = 0; i < a->binding_count; ++i) {
        const uint8_t *b = binding_at(a, i);
        const int instance = u16(b);
        if (instance >= instances || a->binding_of[instance] >= 0) return false;
        for (int role = 0; role < ANIM_ROLES; ++role) {
            const int clip = u16(b + 2 + 2 * role);
            if (clip != 0xffff && clip >= a->clip_count) return false;
        }
        a->binding_of[instance] = (int16_t)i;
        a->states[i].clip = u16(b + 2);
    }
    return true;
}

bool animations_bound(const animations_t *a, int instance) {
    return a->data && instance >= 0 && instance < a->instance_count && a->binding_of[instance] >= 0;
}

void animations_reset(animations_t *a) {
    for (int i = 0; i < a->binding_count; ++i) {
        memset(&a->states[i], 0, sizeof a->states[i]);
        a->states[i].clip = u16(binding_at(a, i) + 2);
    }
}

void animations_step(animations_t *a, int instance, int role, float dt) {
    if (!animations_bound(a, instance) || role < 0 || role >= ANIM_ROLES) return;
    const int binding = a->binding_of[instance];
    animation_state_t *s = &a->states[binding];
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

static void quaternion(const uint8_t *p, float q[4]) { for (int k = 0; k < 4; ++k) q[k] = f32(p + 4 * k); }

static void slerp(const float p[4], const float q[4], float t, float out[4]) {
    float dot = 0;
    for (int k = 0; k < 4; ++k) dot += p[k] * q[k];
    const float sign = dot < 0 ? -1 : 1;
    dot = fabsf(dot);
    float a = 1 - t, b = t;
    if (dot < .9995f) {
        const float theta = acosf(fminf(1, dot)), sine = sinf(theta);
        a = sinf((1 - t) * theta) / sine;
        b = sinf(t * theta) / sine;
    }
    float norm = 0;
    for (int k = 0; k < 4; ++k) { out[k] = a * p[k] + b * sign * q[k]; norm += out[k] * out[k]; }
    norm = sqrtf(norm);
    if (norm > 0) for (int k = 0; k < 4; ++k) out[k] /= norm;
}

bool animations_sample(const animations_t *a, int clip, int node, float frame, float r[9], float pos[3]) {
    if (!a->data || clip < 0 || clip >= a->clip_count) return false;
    const uint8_t *c = clip_at(a, clip), *track = a->data + u32(c + 16);
    int found = -1;
    for (int i = 0; i < u16(c + 10); ++i)
        if (u16(track + 16 * i) == node) { found = i; break; }
    if (found < 0) return false;
    track += 16 * found;
    float t;
    const uint8_t *next;
    const uint8_t *p = segment(a->data + u32(track + 8), u16(track + 2), frame, &t, &next);
    for (int k = 0; k < 3; ++k) {
        const uint8_t *v = p + 4 + 16 * k;
        pos[k] = f32(v) + f32(v + 4) * t + f32(v + 8) * t * t + f32(v + 12) * t * t * t;
    }
    p = segment(a->data + u32(track + 12), u16(track + 4), frame, &t, &next);
    float q[4];
    quaternion(p + 4, q);
    if (next) {
        float end[4], ca[4], cb[4], linear[4], curve[4];
        quaternion(next + 4, end); quaternion(p + 20, ca); quaternion(p + 36, cb);
        slerp(q, end, t, linear); slerp(ca, cb, t, curve);
        slerp(linear, curve, 2 * t * (1 - t), q);
    }
    const float x = q[0], y = q[1], z = q[2], w = q[3];
    const float matrix[9] = {1 - 2 * (y*y + z*z), 2 * (x*y - z*w), 2 * (x*z + y*w),
                           2 * (x*y + z*w), 1 - 2 * (x*x + z*z), 2 * (y*z - x*w),
                           2 * (x*z - y*w), 2 * (y*z + x*w), 1 - 2 * (x*x + y*y)};
    // KIP rotations use the same row-vector convention as VRX transforms.
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j) r[3 * i + j] = matrix[3 * j + i];
    return true;
}

bool animations_pose(const animations_t *a, int instance, int node, float r[9], float t[3]) {
    if (!animations_bound(a, instance)) return false;
    const animation_state_t *s = &a->states[a->binding_of[instance]];
    if (s->clip == 0xffff) return false;
    const uint8_t *clip = clip_at(a, s->clip);
    const float last = (float)u16(clip + 8) - 1;
    float frame = s->seconds * f32(clip + 12);
    if (s->role == ANIM_DEATH) frame = fminf(frame, last);
    else frame = last > 0 ? fmodf(frame, last) : 0;
    return animations_sample(a, s->clip, node, frame, r, t);
}
