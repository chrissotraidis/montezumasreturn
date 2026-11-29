#pragma once
#include "player.h"
#include "level.h"

// Uses the scene's current fenced matrix slot and simulation clock.
void player_opening_draw(const player_t *player, level_t *scene, float seconds, unsigned slot, const T3DViewport *viewport);
