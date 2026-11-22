#include "session.h"
#include "particles.h"
#include "scene_lights.h"

void session_restart(world_t *world, events_t *events, actors_t *actors,
                     animations_t *animations, campaign_t *campaign, player_t *player) {
    particles_reset(world->particles);
    if(world->scene_lights)scene_lights_reset(world->scene_lights);
    bodies_reset(world->bodies);
    events_reset(events);
    actors_reset(actors, world);
    animations_reset(animations);
    campaign_reset(campaign, player, world);
    bodies_refresh(world->bodies);
}
