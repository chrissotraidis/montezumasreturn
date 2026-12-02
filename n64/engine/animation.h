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
// Exact effective sampler inputs, independent of controller clocks and speed.
typedef struct {
    uint16_t clip, previous;
    uint32_t frame, old_frame, blend;
} animation_pose_key_t;
typedef struct {
    const uint8_t *data;
    int size, clip_count, binding_count, instance_count;
    bool consecutive_tracks; // all clip tables use node IDs 1 through track count
    int16_t *binding_of;
    animation_state_t *states;
    const uint8_t *program;
    void *payload_ctx;
    const uint8_t *(*payload)(void *ctx,int clip);
    int program_bindings, program_definitions;
    int16_t *program_of;
    void *entry_ctx;
    void (*on_entry)(void *ctx, int definition);
    void *pose_cache; // copied local samples; no pointers into streamed clips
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
// All nodes in a hierarchy share one immutable clip, frame and blend key for this pose.
bool animations_sample_key(const animations_t *a,const animation_pose_key_t *key,int node,float r[9],float t[3]);
// Drawing only: equals animations_sample_key unless animations_fast_draw is
// set (player ROMs), where close quaternion keys use normalized lerp.
extern bool animations_fast_draw;
bool animations_sample_key_draw(const animations_t *a,const animation_pose_key_t *key,int node,float r[9],float t[3]);
bool animations_pose_key(const animations_t *a,int instance,animation_pose_key_t *key);
// A frame cue fires only on traversal, including wrap, never while frozen.
bool animations_crossed(const animation_state_t *state, const animation_cursor_t *previous, float frame);

// Whether the next visible update reaches a mode cue or finishes a finite clip.
bool animations_reaches(const animations_t *a,int instance,float dt,float cue_frame);
