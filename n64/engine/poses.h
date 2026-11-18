// Shared actor roots, model hierarchies and body-part attachments.
#pragma once
#include "actors.h"
#include "animation.h"

typedef struct {
    bodies_t *bodies;
    const actors_t *actors;
    animations_t *animations;
    int16_t *actor_of;
    int cached_instance, cached_node;
    uint32_t cached_epoch;
    xform_t cached_pose;
} poses_t;

void poses_bind(poses_t *poses, bodies_t *bodies, const actors_t *actors,
                const events_t *events, animations_t *animations);
void poses_static_nodes(const bodies_t *bodies,int instance,const xform_t *root,xform_t *world);
void poses_nodes(const poses_t *poses, int instance, xform_t *world);
void poses_step(poses_t *poses, float dt, const int *seen, int seen_count);
