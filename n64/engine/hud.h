#pragma once
#include "actors.h"
#include "campaign.h"

void hud_init(bool generic_level);
void hud_notice(const char *message);
void hud_draw(const player_t *player, const events_t *events, const actors_t *actors,
              const campaign_t *campaign, const char *room, bool paused, bool live);
