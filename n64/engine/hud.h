#pragma once
#include "actors.h"
#include "campaign.h"

void hud_init(bool generic_level);
void hud_reset_feedback(void);
void hud_notice(const char *message);
// Called only after the frontend's retail artwork and font 4 are resident.
void hud_use_retail_skin(void);
void hud_draw(const player_t *player, const events_t *events, const actors_t *actors,
              const campaign_t *campaign, const char *room, bool paused, bool live);
