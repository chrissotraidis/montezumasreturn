#pragma once
#include <stdint.h>

// Slot zero opens the existing unprefixed campaign notes. Named slots use
// the name itself in each note so a damaged directory cannot reassign saves.
enum { PLAYER_NAME_LENGTH=8, PLAYER_NAME_COUNT=16 };
typedef struct {
    uint8_t count, selected;
    char names[PLAYER_NAME_COUNT][PLAYER_NAME_LENGTH+1];
} player_names_t;
