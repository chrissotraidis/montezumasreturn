// Placed objects from the room scripts (objects.bin from n64/tools/mr64conv.py):
// models made of parts in a hierarchy, drawn with the level's textures.
#pragma once
#include "level.h"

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
    char name[8];
    uint16_t node_count, pad;
    uint32_t nodes;
} object_model_t;

typedef struct {
    int16_t model, room;
    uint32_t flags;
    float position[3], rotation[3], scale[3];
    uint32_t pad;
} object_instance_t;

typedef struct {
    uint8_t *data;
    int model_count, instance_count;
    const object_model_t *models;
    const object_instance_t *instances;
    T3DMat4FP **matrices;    // per instance: one matrix per model node
    rspq_block_t **blocks;   // per instance draw list
} objects_t;

bool objects_load(objects_t *objects, const char *path);
// Draws the instances placed in a room, using the level's textures.
void objects_draw_room(objects_t *objects, level_t *level, int room);
