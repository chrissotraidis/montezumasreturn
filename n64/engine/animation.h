// KIP cubic position and quaternion rotation playback. Portable C; keys and
// role bindings are loaded from the player's converted animations.bin.
#pragma once
#include <stdbool.h>
#include <stdint.h>

enum { ANIM_IDLE, ANIM_MOVE, ANIM_RUN, ANIM_ATTACK, ANIM_HIT, ANIM_DEATH,
       ANIM_LEGACY_ROLES, ANIM_SLEEP = ANIM_LEGACY_ROLES, ANIM_ROLES };
typedef struct {
    uint16_t clip;
    uint8_t role;
    float seconds;
    uint16_t definition, choice;
    float frame, fps, duration;
    uint32_t random, pulse, revision, loops;
    bool finished;
    uint16_t previous_clip;
    float previous_frame, blend_elapsed;
} animation_state_t;
typedef struct { uint32_t revision, loops; float frame; } animation_cursor_t;
typedef struct {
    const uint8_t *data;
    struct animation_segment_cache_s *segment_cache;
    int size, clip_count, binding_count, instance_count;
    int16_t *binding_of;
    animation_state_t *states;
    const uint8_t *program;
    void *payload_ctx;
    const uint8_t *(*payload)(void *ctx,int clip);
    int program_bindings, program_definitions;
    int16_t *program_of;
} animations_t;

bool animations_init(animations_t *a, const uint8_t *data, int size, int instances);
// Header/table bytes remain resident; callback returns one contiguous clip payload.
bool animations_init_stream(animations_t *a,const uint8_t *header,int header_size,int file_size,
                            int instances,void *ctx,const uint8_t *(*payload)(void *,int));
bool animations_program(animations_t *a, const uint8_t *data, int size);
void animations_reset(animations_t *a);
void animations_reset_instance(animations_t *a,int instance);
bool animations_bound(const animations_t *a, int instance);
void animations_step(animations_t *a, int instance, int role, float dt);
void animations_control(animations_t *a, int instance, int role, float dt, float speed, uint32_t pulse);
bool animations_visible(const animations_t *a, int instance);
// Samples a raw clip at an original KIP frame (also used by the host verifier).
bool animations_sample(const animations_t *a, int clip, int node, float frame, float r[9], float t[3]);
bool animations_sample_blended(const animations_t *a,int previous,float old_frame,int current,
                               float frame,float elapsed,int node,float r[9],float pos[3]);
bool animations_pose(const animations_t *a, int instance, int node, float r[9], float t[3]);
// A frame cue fires only on traversal, including wrap, never while frozen.
bool animations_crossed(const animation_state_t *state, const animation_cursor_t *previous, float frame);

// Whether the next visible update reaches a mode cue or finishes a finite clip.
bool animations_reaches(const animations_t *a,int instance,float dt,float cue_frame);

// Discard derived interpolation terms when a streamed clip leaves its cache.
void animations_forget_clip(animations_t *a,int clip);
void animations_segment_stats(const animations_t *a,uint32_t *queries,uint32_t *hits);
