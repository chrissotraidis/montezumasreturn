// Enemies shared by the N64 engine and the host simulator: the flying (bat2)
// and walking (land) controllers of the original's intelligent actors, Max's
// strikes against them and their bites. Fitted to the native entity traces
// (docs/N64_ACTORS.md). Plain C.
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "events.h"
#include "player.h"

enum { ACTOR_FLYER = 1, ACTOR_WALKER = 2 };
enum { ACTOR_ASLEEP = 1 };     // START_ASLEEP: waits for a wake message
enum { ACTOR_NOT_ENEMY = 2, ACTOR_SCARED = 4 };

// actors.bin record (MR64AC03, big-endian on disc).
typedef struct {
    char name[16];             // ID, for traces and route fixtures
    int16_t event, room;       // event object (death actions), room
    uint8_t kind, flags;
    uint16_t pad;
    float pos[3], yaw;
    float health, radius, mass;
    float force;               // MAX_FORCE (walkers) or attack acceleration force (flyers)
    float speed, walk_speed;   // run and walk limits (flyers use speed)
    float turn_rate;           // rad/s while attacking
    float attack_dist;         // starts chasing Max inside this distance
    float reach;               // bites or punches Max inside this distance
    float damage;              // health taken per bite or punch
    float bites, lurk;         // bites in a row (NUM_BITES_HI), then lurk this long
    float scared_retreat;      // SCARED_RETREAT_DIST; independent of enemy statistics
} actor_def_t;

// Pickups (CAN_PICKUP objects: pearls, gems, bananas), after the actors.
typedef struct {
    int16_t event, room;
    uint16_t flags, pad;       // PICKUP_TREASURE
    float pos[3], radius;
    float points, health;
} pickup_def_t;
enum { PICKUP_TREASURE = 1 };

typedef struct {
    const actor_def_t *def;
    float p[3], v[3], yaw, health;
    int room;
    bool alive, awake, grounded;
    float cooldown, stun, clock;   // clock: seconds awake
    int bitten;                // bites since the last lurk
    uint32_t hit_serial;       // Max's strike that last hit it
} actor_t;

typedef struct {
    actor_t *list;
    int count;
    const pickup_def_t *pickups;
    bool *taken;
    int pickup_count, treasure, treasure_total;
    const level_rope_t *ropes;
    int rope_count;
} actors_t;

bool actors_init(actors_t *actors, const uint8_t *data, int size, const world_t *level);
void actors_reset(actors_t *actors, const world_t *level);
// Moves every actor in a room Max saw last tick (or already chasing him),
// lands Max's strikes and the actors' bites, fires death actions, and gives
// Max the pickups he touches (points go to events->points).
void actors_tick(actors_t *actors, const world_t *level, player_t *pl, events_t *events, float dt);
// WAKE_UP messages (Gog): by event object. Matches events_t's wake hook.
void actors_wake(void *actors, int event_object);
