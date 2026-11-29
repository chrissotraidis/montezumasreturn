#pragma once
#include "player.h"

// Uses the scene's current fenced matrix slot and simulation clock.
void player_opening_draw(const player_t *player, const char room[8], float seconds, unsigned slot);
