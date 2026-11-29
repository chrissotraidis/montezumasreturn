// Enemies shared by the N64 engine and the host simulator: the flying (bat2)
// and walking (land) controllers of the original's intelligent actors, Max's
// strikes against them and their bites. Fitted to the native entity traces
// (docs/N64_ACTORS.md). Plain C.
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "events.h"
#include "player.h"
#include "combat.h"
#include "enemy_counts.h"
#include "walker_navigation.h"

enum { ACTOR_FLYER = 1, ACTOR_WALKER = 2, ACTOR_MOVABLE = 3, ACTOR_TIMED = 4, ACTOR_COBRA = 5 };
enum { ACTOR_ASLEEP = 1 };     // START_ASLEEP: waits for a wake message
enum { ACTOR_NOT_ENEMY = 2, ACTOR_SCARED = 4, ACTOR_TEMPLATE = 8, ACTOR_FINITE_LIFE = 16, ACTOR_CONTACT_PENALTY = 32 };
enum { ACTOR_GRAVITY_ON = 1, ACTOR_ENV_COLLIDE = 2, ACTOR_BODY_COLLIDE = 4, ACTOR_PUNCHABLE = 8, ACTOR_OTHER_COLLIDE = 16 };

// actors.bin record (MR64AC05, big-endian on disc).
typedef struct {
    char name[16];             // ID, for traces and route fixtures
    int16_t event, room;       // event object (death actions), room
    uint8_t kind, flags;
    uint16_t physics;
    float pos[3], yaw;
    float health, radius, mass;
    float force;               // Walker/flyer force or cobra horizontal anchor stiffness
    float speed;
    union { float walk_speed; float default_target_yaw; }; // Serialized by controller kind
    float turn_rate;           // rad/s while attacking
    float attack_dist;         // starts chasing Max inside this distance
    float reach;               // bites or punches Max inside this distance
    float damage;              // health taken per bite or punch
    float bites, lurk;         // bites in a row (NUM_BITES_HI), then lurk this long
    float scared_retreat;      // SCARED_RETREAT_DIST; independent of enemy statistics
    float bounce, death_lifetime;
    float depth_start, depth_target, depth_period;
    float air_factor, surface_friction, gravity_factor;
} actor_def_t;

// Pickups (CAN_PICKUP objects: pearls, gems, bananas), after the actors.
typedef struct {
    int16_t event, room;
    uint16_t flags, pad;       // PICKUP_TREASURE
    float pos[3], radius;
    float points, health;
} pickup_def_t;
enum { PICKUP_TREASURE = 1, PICKUP_TEMPLATE = 2, PICKUP_BODY_CENTER = 4 };

typedef struct {
    const actor_def_t *def;
    const walker_area_t *area;
    walker_plan_t plan;
    float p[3], v[3], yaw, health;
    float pitch, pitch_rate, yaw_rate;
    float repulsion[3], friction_normal[3], bounce_impulse[3];
    int room;
    bool alive, awake, grounded;
    float cooldown, stun, clock;   // clock: seconds awake
    int bitten;                // bites since the last lurk
    uint32_t hit_serial;       // Max's strike that last hit it
    uint32_t generation;       // fresh factory identity when a fixed lineage slot is reused
    // Positive remaining time with alive=true is an authored OBJECT/DIE
    // lifetime; the controller continues while the body shrinks.
    float death_remaining, death_elapsed;
    bool hit_active;
    float pending_damage;
    uint32_t hit_pulse;
} actor_t;

typedef struct {
    actor_t *list;
    int count;
    combat_def_t *combat;
    void *hit_ctx;
    bool (*hit_complete)(void *ctx,int actor,float dt);
    uint32_t audit_tick;
    void (*audit_write)(const char *,...);
    const pickup_def_t *pickups;
    const uint8_t *contact_penalties;
    const uint8_t *initial_motion; // optional five big-endian floats per placed actor
    bool *taken;
    int pickup_count, treasure, treasure_total;
    enemy_counts_t enemies;
    const level_rope_t *ropes;
    int rope_count;
    const uint8_t *rope_records; // optional AC06: local geometry and event binding
    int rope_room_capacity;
    level_rope_t *owned_ropes;  // unpacked AC06 geometry; same lifetime as actors
    world_t *rope_world;
    events_t *events;
} actors_t;

// Bind AC06 geometry/actions after the event scene is available. AC05 keeps
// the accepted fixed Temple rope controller and wire representation.
bool actors_bind_ropes(actors_t *actors,world_t *world);

bool actors_init(actors_t *actors, const uint8_t *data, int size, const world_t *level);
void actors_reset(actors_t *actors, const world_t *level);
void actors_spawn(actors_t *actors, int slot, const world_t *world,
                  const float position[3], const float velocity[3],
                  const float rotation[3], const float angular[3]);
void actors_strike_movable(actor_t *actor,const player_t *player);
void actors_passive_step(actor_t *actor,const world_t *world,float dt);
void actors_bubble_step(actor_t *actor,const world_t *world,float dt,scene_empty_region_t *cache,
                       float lift,const float impulse[3]);
void actors_passive_step_cached(actor_t *actor,const world_t *world,float dt,scene_empty_region_t *cache);
// Moves every actor in a room Max saw last tick (or already chasing him),
// lands Max's strikes and the actors' bites, fires death actions, and gives
// Max the pickups he touches (points go to events->points).
void actors_pickup_position(const pickup_def_t *pickup,const events_t *events,float position[3]);
void actors_tick(actors_t *actors, const world_t *level, player_t *pl, events_t *events, float dt);
// WAKE_UP messages (Gog): by event object. Matches events_t's wake hook.
void actors_wake(void *actors, int event_object);
void actors_bind_events(actors_t *actors,events_t *events);

// Compact, read-only lifecycle diagnostics for independent host/ROM proofs.
int actors_children_enabled(const events_t *events,int root);

void actors_audit_hits(actors_t *actors,uint32_t tick,void (*write)(const char *,...));
