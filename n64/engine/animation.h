// KIP cubic position and quaternion rotation playback. Portable C; keys and
// role bindings are loaded from the player's converted animations.bin.
#pragma once
#include <stdbool.h>
#include <stdint.h>

enum { ANIM_IDLE, ANIM_MOVE, ANIM_RUN, ANIM_ATTACK, ANIM_HIT, ANIM_DEATH, ANIM_ROLES };
typedef struct {
    uint16_t clip;
    uint8_t role;
    float seconds;
} animation_state_t;
typedef struct {
    const uint8_t *data;
    int size, clip_count, binding_count, instance_count;
    int16_t *binding_of;
    animation_state_t *states;
} animations_t;

bool animations_init(animations_t *a, const uint8_t *data, int size, int instances);
void animations_reset(animations_t *a);
bool animations_bound(const animations_t *a, int instance);
void animations_step(animations_t *a, int instance, int role, float dt);
bool animations_visible(const animations_t *a, int instance);
// Samples a raw clip at an original KIP frame (also used by the host verifier).
bool animations_sample(const animations_t *a, int clip, int node, float frame, float r[9], float t[3]);
bool animations_pose(const animations_t *a, int instance, int node, float r[9], float t[3]);
