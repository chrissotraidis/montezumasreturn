// Shared actor roots, model hierarchies and body-part attachments.
#pragma once
#include "actors.h"
#include "animation.h"

typedef struct {
    bodies_t *bodies;
    const actors_t *actors;
    animations_t *animations;
    float (*actor_angles)[2]; // orientation used to build the current actor root
    int16_t *actor_of;
    int cached_instance, cached_node;
    uint32_t cached_epoch;
    xform_t cached_pose;
} poses_t;

void poses_bind(poses_t *poses, bodies_t *bodies, actors_t *actors,
                const events_t *events, animations_t *animations);
void poses_static_nodes(const bodies_t *bodies,int instance,const xform_t *root,xform_t *world);
void poses_nodes(const poses_t *poses, int instance, xform_t *world);
void poses_step(poses_t *poses, float dt, const int *seen, int seen_count);

// Draw-only part scaling; these functions never alter shared model/joint frames.
float poses_depth_pulse(float part_depth,float threshold);
float poses_depth_value(const actor_t *actor);
float poses_render_scale(const actor_t *actor,const object_node_t *node);

void poses_draw_nodes(const poses_t *poses,int instance,xform_t *draw);
void poses_trace_draw(const poses_t *poses,int instance,uint32_t tick,const xform_t *draw,
                      void (*write)(const char *,...));
