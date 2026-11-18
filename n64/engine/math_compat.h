// Deterministic single-precision math for host/controller replays and N64.
// Sine and atan2 polynomials adapted from libdragon's Unlicense fmath.c,
// pinned in third_party/deps.lock.json. Not derived from the original game.
#pragma once
#include <math.h>

static inline float mr64_sinf(float x) {
    const float pi_hi = 3.14159274e+00f, pi_lo = -8.74227766e-08f;
    x += pi_hi;
    x -= floorf(x * (1.0f / (2 * pi_hi))) * (2 * pi_hi);
    x -= pi_hi;
    const float s = x * x;
    float p = 1.3291330536e-10f;
    p = p * s - 2.3317808128e-8f;
    p = p * s + 2.5222900603e-6f;
    p = p * s - 1.7350520647e-4f;
    p = p * s + 6.6208802163e-3f;
    p = p * s - 1.0132116824e-1f;
    return x * ((x - pi_hi) - pi_lo) * ((x + pi_hi) + pi_lo) * p;
}

static inline float mr64_cosf(float x) { return mr64_sinf(1.57079637e+0f - x); }

static inline float mr64_atan2f(float y, float x) {
    const float ay = fabsf(y), ax = fabsf(x);
    if (ay == 0 && ax == 0) return 0;
    const float a = ay < ax ? ay / ax : ax / ay, s = a * a;
    float r = ((-0.0464964749f * s + 0.15931422f) * s - 0.327622764f) * s * a + a;
    if (ay > ax) r = 1.57079637e+0f - r;
    if (signbit(x)) r = 3.14159274e+00f - r;
    return copysignf(r, y);
}

static inline float mr64_fmodf(float x, float y) {
    return x - truncf(x / y) * y;
}

#define sinf mr64_sinf
#define cosf mr64_cosf
#define atan2f mr64_atan2f
#define fmodf mr64_fmodf
