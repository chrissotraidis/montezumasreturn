#pragma once
#include "snapshot.h"

typedef enum {
    PAK_OK, PAK_MISSING, PAK_INVALID, PAK_FULL, PAK_EMPTY,
    PAK_BAD_SAVE, PAK_IO, PAK_TOO_LARGE
} pak_result_t;

pak_result_t pak_save(snapshot_state_t *state, uint32_t *generation);
pak_result_t pak_load(snapshot_state_t *state, uint32_t *generation);
const char *pak_message(pak_result_t result, bool saved);
