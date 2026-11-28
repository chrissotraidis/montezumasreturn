#pragma once
#include "objects.h"
#include "factories.h"
#include "scene_lights.h"

// These input blobs remain backing storage for fields inside the stage.
typedef struct { void *events, *actors, *clips, *gameplay; } stage_assets_t;

void campaign_stage_close(level_t *level, objects_t *objects, events_t *events,
                          actors_t *actors, factories_t *factories, particles_t *particles,
                          scene_lights_t *lights, stage_assets_t *assets);
void effects_stage_close(void);
void music_stage_close(void);
