// Temple life/hat loss and data-driven regeneration, shared by host and ROM.
#pragma once
#include "events.h"
#include "enemy_counts.h"
#include "player.h"

enum { CAMPAIGN_MAP_STAGES = 9 };
typedef struct {
    int32_t score;
    uint32_t seconds;
    uint16_t treasure, total;
    enemy_counts_t enemies;
} boss_checkpoint_t;

typedef struct {
    uint8_t unlocked;
    uint16_t bonus_access, perfect_bonuses;
    uint8_t best_bonus_percent[CAMPAIGN_MAP_STAGES];
    int32_t score;
    uint16_t boss_access;
    bool enemy_stats; // Save live and checkpoint counters when alternate layouts are present.
    uint8_t active_boss;  // One-based stage when playing the alternate layout.
    boss_checkpoint_t boss[CAMPAIGN_MAP_STAGES];
} campaign_map_t;

typedef struct {
    const uint8_t *regens;
    int regen_count;
    int lives, deaths;
    bool game_over, bonus_perfect;
    float seconds, remaining;
    uint16_t time_limit;
    const char *objective[2];
    float spawn[3], yaw, pitch;
    float initial_spawn[3], initial_yaw, initial_pitch;
    int initial_lives;
    campaign_map_t map;
} campaign_t;

static inline bool campaign_timed_out(const campaign_t *c) {
    return c->time_limit && c->remaining <= 0;
}

static inline bool campaign_finished(const campaign_t *c) {
    return c->game_over || c->bonus_perfect || campaign_timed_out(c);
}

// Loads contact damage tables into the world and starts at the current player
// spawn. The caller supplies the starting hat/life count.
bool campaign_init(campaign_t *c, world_t *world, const player_t *player,
                   int lives, const uint8_t *data, int size);
// Run after player, events and actors. Regeneration preserves enemies, score,
// inventory and elapsed stage time, as in the native boss-death trace.
void campaign_tick(campaign_t *c, player_t *player, const world_t *world, float dt, int treasure, int total);
void campaign_reset(campaign_t *c, player_t *player, const world_t *world);
