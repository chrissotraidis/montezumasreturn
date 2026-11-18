// Placed objects from the room scripts (objects.bin v3 from n64/tools/mr64conv.py):
// models made of parts in a hierarchy, drawn with the level's textures.
// Still objects use recorded draw lists; objects on paths are posed from
// their body (bodies.c) every frame.
#pragma once
#include "bodies.h"
#include "level.h"
#include "actors.h"
#include "animation.h"

typedef struct {
    int16_t parent;          // node index, -1 for the root
    uint16_t batch_count;
    uint8_t collide, pad[3];
    float rotation[9];       // row-major, relative to the parent
    float translation[3];
    float scale;             // vertex units per model unit
    uint32_t batches;        // offset of the first level_batch_t
} object_node_t;

typedef struct {
    uint8_t *data;
    bodies_t *bodies;        // poses (shared with collision)
    T3DMat4FP **matrices;    // per instance: one matrix per node (two sets if moving)
    rspq_block_t **blocks;   // two matrix-address variants per instance
    const actors_t *actors;
    int16_t *actor_of;       // instance -> actor, -1 for ordinary bodies
    animations_t animations;
    int frame;
    float eye[3], forward[3];   // for culling (objects_set_view)
} objects_t;

// Loads objects.bin and sets up bodies for collision (world->bodies).
bool objects_load(objects_t *objects, world_t *world, const char *path);
// Bind live actor poses before preparing draw lists.
void objects_bind_actors(objects_t *objects, const actors_t *actors, const events_t *events);
bool objects_load_animations(objects_t *objects, const char *path);
void objects_step_animations(objects_t *objects, float dt, const int *seen, int seen_count);
// Records the draw lists of still objects now (after level textures load).
void objects_prepare(objects_t *objects, level_t *level);
// Call once per displayed frame before drawing.
void objects_begin_frame(objects_t *objects);
// Objects behind the camera or far away are skipped.
void objects_set_view(objects_t *objects, const float eye[3], const float forward[3]);
// Draws the instances placed in a room, using the level's textures.
void objects_draw_room(objects_t *objects, level_t *level, int room);
