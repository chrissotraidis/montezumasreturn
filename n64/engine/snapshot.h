// Versioned, endian-independent progress snapshots. No pointers or padding.
#pragma once
#include <stddef.h>
#include "session.h"

#define SNAPSHOT_MAGIC "MR64SV05"
#define SNAPSHOT_HEADER 40
#define SNAPSHOT_MAX 32768
// Keep legacy dense records byte-compatible while they fit the two-copy Pak.
#define SNAPSHOT_DENSE_LIMIT 14336
typedef struct {
    world_t *world;
    events_t *events;
    actors_t *actors;
    animations_t *animations;
    campaign_t *campaign;
    player_t *player;
    uint32_t asset_id;
} snapshot_state_t;

uint32_t snapshot_crc(const void *data, size_t size);
// Returns encoded length, or zero if state/capacity is invalid.
size_t snapshot_write(const snapshot_state_t *state, uint32_t generation, void *data, size_t capacity);
// Both operations validate the entire record before mutating any game state.
bool snapshot_accepts_asset(uint32_t current,uint32_t saved);
bool snapshot_validate(const snapshot_state_t *state, const void *data, size_t size, uint32_t *generation);
bool snapshot_read(snapshot_state_t *state, const void *data, size_t size, uint32_t *generation);
