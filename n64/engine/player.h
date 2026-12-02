// Max: a sphere driven by forces in ten substeps per tick, following the
// original movement model described in docs/N64_PHYSICS.md.
#pragma once
#include "input.h"
#include "world.h"

#define PLAYER_MAX_CONTACTS 8

typedef struct {
    float n[3];      // unit normal, pointing from the surface to Max
    float depth;     // how far Max had sunk into the surface
    float v[3];      // surface velocity at the contact
    uint16_t flags;  // the triangle's TRI_* flags
    uint16_t texture;
} contact_t;

typedef struct {
    float p[3], v[3];
    float yaw, yaw_rate, pitch;
    float jump_timer;
    float jump_pose_seconds;    // elapsed time in the dry take-off animation
    bool walking;
    uint8_t walk_variant;       // gait or resting foot selected by the last stride
    float walk_frame;
    bool jump_spent;        // jump held since the last take-off (a new jump needs a fresh press)
    int room;
    bool grounded;               // touching anything in the last substep
    float ground_v[3];           // velocity of the surface Max pushes against
    float previous_load[3];      // previous substep gravity and drag for slide friction
    int contact_count;
    contact_t contacts[PLAYER_MAX_CONTACTS];
    // Rooms seen from Max's eye at the end of the last tick: the original
    // updates their objects during the next tick (eye room first).
    int seen[WORLD_MAX_VISIBLE], seen_count;
    float health;                // 1 is full
    float dizzy_elapsed;         // seconds since a hard landing, zero outside recovery
    bool view_settling;
    float view_rotation[4];      // displayed orientation during recovery entry
    float landing_impact;        // strongest ordinary landing this tick, for audio
    float surface_rate;          // largest SAT penalty touching Max this substep
    // Phase 1 extends the strike (an airborne stomp can be held), phase 2
    // recovers (combat_phase in the native trace). serial counts strikes.
    uint8_t attack_phase, attack_kind, strike_pose;
    bool attack_spent;
    float attack_timer;
    uint32_t attack_serial;
    int rope;                    // the rope Max hangs on (world->ropes), or -1
    float rope_cooldown;         // seconds before a rope can catch him again
    float air, swim_clock, pitch_rate;
    float swim_pitch;            // SW03 body orientation; pitch remains the camera angle
    uint8_t water_mode;          // 0 dry, 2 underwater, 3 surface
    bool spawn_fall_view;        // authored downward entrance before the first supporting contact
    bool fall_view;              // persistent automatic downward camera target
} player_t;

// The original's locomotion modes (campaign trace): on foot or in the air, and on a rope.
#define PLAYER_LOCOMOTION(pl) ((pl)->rope >= 0 ? 4 : (pl)->water_mode ? (pl)->water_mode : (pl)->dizzy_elapsed > 0 ? 6 : 1)

enum { ATTACK_PUNCH = 1, ATTACK_KICK = 2 };
enum { STRIKE_STRAIGHT, STRIKE_TURN_LEFT, STRIKE_TURN_RIGHT, STRIKE_AIR_KICK, STRIKE_STOMP };
enum { GAIT_WALK, GAIT_RIGHT_SHUFFLE, GAIT_LEFT_SHUFFLE, GAIT_RIGHT_REST, GAIT_LEFT_REST };
#define SHUFFLE_FRAMES 20.999f
#define WALK_FRAMES 38.999f
static inline float gait_frame_limit(unsigned variant) {
    if (variant >= GAIT_RIGHT_REST) return 10.f;
    return variant == GAIT_WALK ? WALK_FRAMES : SHUFFLE_FRAMES;
}
#define JUMP_POSE_DURATION 1.25f  // 75 retail animation frames at 60 fps
#define ATTACK_ACTIVE 0.112f     // 7 ticks of 16 ms in the native trace
#define STOMP_EXTEND_SECONDS .075f  // first five kick frames at 66.67 fps
#define STOMP_MAX_SECONDS .60f
#define ATTACK_RECOVER 0.256f    // 16 ticks

#define STRIKE_LAST_FRAME 24.f
static inline float strike_recovery_frame(float timer) {
    return 4.9999f + (ATTACK_RECOVER - timer) * 73.64f;
}

#define PLAYER_MASS 100.0f
#define PLAYER_RADIUS 0.5f      // PLAYER.OAT RADIUS
#define PLAYER_SUBSTEPS 10

void player_spawn(player_t *player, const world_t *level, const float p[3], float yaw, float pitch);
bool player_swim_config(world_t *world,const uint8_t *data,int size);
void player_tick(player_t *player, const world_t *level, const input_t *in);
// The camera: 0.1 above the sphere centre plus a 0.15 arm tilted with the
// pitch (0.25 above when level), as traced.
float player_view_roll(const player_t *player);
void player_recovery_view_step(player_t *player,float previous_elapsed,float previous_yaw,
                               float previous_pitch,float dt);
void player_view_angles(const player_t *player,float *yaw,float *pitch,float *roll);
void player_eye(const player_t *player, float eye[3]);
// Recomputes seen[] from the eye (player_tick does this after moving).
void player_look(player_t *player, const world_t *level);
// Every room and body triangle within reach of p, in room and its linked
// rooms (for actors; Max's own queries use a per-tick cache).
void scene_query(const world_t *level, int room, const float p[3], float reach,
                 void (*touch)(void *ctx, const float n[3], float distance), void *ctx);
// Walkable surface within rise/drop of a proposed foot position.
bool scene_support(const world_t *world,int room,const float foot[3],float rise,float drop,
                   bool environment,bool objects);

// Optional timing hooks (microsecond clock and counters), for profiling.
extern uint32_t (*player_clock)(void);
extern uint32_t player_time_bodies, player_time_sweep, player_time_jump, player_time_rest;

// Independently select room environment and placed-body collision.
typedef struct {
    const world_t *world;
    int room;
    uint64_t epoch;
    float lo[3],hi[3],reach;
    bool valid,empty;
} scene_empty_region_t;
// Optional caller-owned proof that nearby points have no static candidates.
// Clear on reset/load. All nonempty queries and moving bodies use the normal path.
void scene_query_parts_cached(const world_t *level,int room,const float p[3],float reach,
                              bool environment,bool objects,
                              void (*touch)(void *ctx,const float n[3],float distance),void *ctx,
                              scene_empty_region_t *cache);
void scene_query_parts_excluding(const world_t *level,int room,const float p[3],float reach,
                                 bool environment,bool objects,
                                 void (*touch)(void *ctx,const float n[3],float distance),void *ctx,
                                 scene_empty_region_t *cache,int owner);
void scene_query_parts(const world_t *level,int room,const float p[3],float reach,
                       bool environment,bool objects,
                       void (*touch)(void *ctx,const float n[3],float distance),void *ctx);
