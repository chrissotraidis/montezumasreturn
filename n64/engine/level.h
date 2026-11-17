// Level data written by n64/tools/mr64conv.py (big-endian, loaded whole).
#pragma once
#include <libdragon.h>
#include <t3d/t3d.h>

#define LEVEL_NO_TEXTURE 0xFFFF

typedef struct {
    char name[8];
    uint16_t width, height;
} level_texture_t;

typedef struct {
    uint16_t texture, vertex_count, triangle_count, pad;
    // followed by T3DVertPacked[(vertex_count + 1) / 2], then uint8_t[3 * triangle_count]
} level_batch_t;

typedef struct {
    char name[8];
    float translation[3];
    int16_t links[6];        // north, south, east, west, up, down; -1 for none
    float min[3], max[3];    // world bounds
    float camera[6];         // editor camera x y z yaw pitch, valid flag
    float scale;             // vertex units per room-local unit
    uint16_t batch_count, pad;
    uint32_t offset;         // first level_batch_t, from the start of the file
} level_room_t;

typedef struct {
    uint8_t *data;
    int room_count, texture_count;
    const level_texture_t *textures;
    const level_room_t *rooms;
    sprite_t **sprites;
    T3DMat4FP *matrices;     // per room: mirror, translate, unscale
    rspq_block_t **blocks;   // one recorded draw list per room
} level_t;

bool level_load(level_t *level, const char *path);
int level_find_room(const level_t *level, const char *name);
// Draws one room inside a Tiny3D frame (pushes its own matrix).
void level_draw_room(level_t *level, int room);
