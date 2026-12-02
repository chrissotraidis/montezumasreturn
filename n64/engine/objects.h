// Placed objects from the room scripts (objects.bin v6 from n64/tools/mr64conv.py):
// models made of parts in a hierarchy, drawn with the level's textures.
// Still objects use recorded draw lists; objects on paths are posed from
// their body (bodies.c) every frame.
#pragma once
#include "render_queue.h"
#include "bodies.h"
#include "level.h"
#include "actors.h"
#include "animation.h"
#include "poses.h"
#include "particles.h"
#include "stream.h"

typedef struct objects_s {
    uint8_t *data;
    bodies_t *bodies;        // poses (shared with collision)
    T3DMat4FP **matrices;    // per instance: one matrix per node (two sets if moving)
    rspq_block_t **blocks;   // per still instance draw list
    rspq_block_t **geometry_blocks; // resident model; segmented current node matrices
    uint8_t *sprite_instances; // optional placed-body camera-facing flags
    bool *drawable_models; // immutable model metadata: at least one draw batch
    void *matrix_cache;     // exact pose inputs and readiness of each fenced matrix set
    const actors_t *actors;
    int16_t *actor_of;       // instance -> actor, -1 for ordinary bodies
    int draw_first[64];
    int *draw_next;          // drawable instances, in original order within each room
    int16_t *draw_actor_rooms;
    bool draw_rooms_ready;
    animations_t animations;
    stream_t animation_stream,model_stream;
    uint64_t resident_rooms;
    int16_t *resident_actor_rooms;
    bool *resident_body_models; // placed and actor models before particle additions
    bool resident_ready,resident_particles;
    poses_t poses;
    particles_t *particles;
    T3DMat4FP *particle_matrices;
    int particle_nodes;
    int frame;
    render_fence_t matrix_fence[2];
    bool matrix_fence_valid[2],frame_open;
    int depth_actor;
    uint32_t depth_tick;
    sprite_axes_t sprite_axes;
    float eye[3], forward[3];   // for culling (objects_set_view)
} objects_t;

// Loads objects.bin and sets up bodies for collision (world->bodies).
bool objects_load(objects_t *objects, world_t *world, const char *path);
// Bind live actor poses before preparing draw lists.
void objects_bind_actors(objects_t *objects, actors_t *actors, const events_t *events);
bool objects_load_animations(objects_t *objects, const char *path);
void objects_step_animations(objects_t *objects, float dt, const int *seen, int seen_count);
// Preload bounded model payloads and prime both initial pose-matrix sets.
bool objects_bind_particles(objects_t *objects,particles_t *particles);
void objects_prepare(objects_t *objects, level_t *level);
// Call once per displayed frame before drawing.
void objects_audit_depth(objects_t *objects,int actor,uint32_t tick);
void objects_begin_frame(objects_t *objects);
void objects_end_frame(objects_t *objects);
// Objects behind the camera or far away are skipped.
void objects_set_view(objects_t *objects, const float eye[3], const float forward[3]);
// Draws the instances placed in a room, using the level's textures.
void objects_pose_to_fixed(T3DMat4FP *out, const xform_t *pose);
void objects_draw_room(objects_t *objects, level_t *level, int room);

bool objects_resident(objects_t *objects,uint64_t rooms);
void objects_invalidate(objects_t *objects);
void objects_mark_textures(objects_t *objects,level_t *level);
