#pragma once
#include "objects.h"
#include "campaign.h"

bool effects_init(const char *path, const objects_t *objects, const events_t *events);
void effects_reset(const player_t *player, const actors_t *actors);
void effects_loaded(const player_t *player, const actors_t *actors, const campaign_t *campaign);
void effects_tick(const objects_t *objects, const player_t *player, const events_t *events,
                  const actors_t *actors, const campaign_t *campaign, float dt);
void effects_report(void);
// Explicit synthetic codec fixture; never called by normal gameplay.
bool effects_probe(int player_role);

// Optional scheduler audit; no audio state mutation.
void effects_audit_factories(bool enabled);
