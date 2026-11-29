#pragma once
#include "snapshot.h"

typedef enum {
    PAK_OK, PAK_MISSING, PAK_INVALID, PAK_FULL, PAK_EMPTY,
    PAK_BAD_SAVE, PAK_IO, PAK_TOO_LARGE
} pak_result_t;

pak_result_t pak_save(snapshot_state_t *state, uint32_t *generation);
pak_result_t pak_load(snapshot_state_t *state, uint32_t *generation);
const char *pak_message(pak_result_t result, bool saved);

#ifdef MR64_ASSEMBLED
#include "player_names.h"
pak_result_t pak_players_read(player_names_t *players);
pak_result_t pak_player_select(const char *name,player_names_t *players);
void pak_use_player(const player_names_t *players);
#endif
