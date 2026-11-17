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
} contact_t;

typedef struct {
    float p[3], v[3];
    float yaw, yaw_rate, pitch;
    float jump_timer;
    int room;
    bool grounded;               // touching anything in the last substep
    float ground_v[3];           // velocity of the surface Max pushes against
    int contact_count;
    contact_t contacts[PLAYER_MAX_CONTACTS];
} player_t;

#define PLAYER_RADIUS 0.5f      // PLAYER.OAT RADIUS
#define PLAYER_EYE 0.25f        // camera above the sphere centre (trace)
#define PLAYER_SUBSTEPS 10

void player_spawn(player_t *player, const world_t *level, const float p[3], float yaw, float pitch);
void player_tick(player_t *player, const world_t *level, const input_t *in);

// Optional timing hooks (microsecond clock and counters), for profiling.
extern uint32_t (*player_clock)(void);
extern uint32_t player_time_bodies, player_time_sweep, player_time_jump, player_time_rest;
