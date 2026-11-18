// Restart the current level using existing allocations and original defaults.
#pragma once
#include "actors.h"
#include "animation.h"
#include "campaign.h"

void session_restart(world_t *world, events_t *events, actors_t *actors,
                     animations_t *animations, campaign_t *campaign, player_t *player);
