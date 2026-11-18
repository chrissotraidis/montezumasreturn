// Temple life/hat loss and data-driven regeneration, shared by host and ROM.
#pragma once
#include "events.h"
#include "player.h"

typedef struct {
    const uint8_t *regens;
    int regen_count;
    int lives, deaths;
    bool game_over;
    float seconds;
    float spawn[3], yaw, pitch;
    float initial_spawn[3], initial_yaw, initial_pitch;
    int initial_lives;
} campaign_t;

// Loads contact damage tables into the world and starts at the current player
// spawn. The caller supplies the starting hat/life count.
bool campaign_init(campaign_t *c, world_t *world, const player_t *player,
                   int lives, const uint8_t *data, int size);
// Run after player, events and actors. Regeneration preserves enemies, score,
// inventory and elapsed stage time, as in the native boss-death trace.
void campaign_tick(campaign_t *c, player_t *player, const world_t *world, float dt);
void campaign_reset(campaign_t *c, player_t *player, const world_t *world);
