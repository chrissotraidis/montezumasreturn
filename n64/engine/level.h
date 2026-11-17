// Level rendering on the N64: textures, room matrices and recorded draw lists
// on top of the shared world data (world.h).
#pragma once
#include <libdragon.h>
#include <t3d/t3d.h>
#include "world.h"

typedef struct {
    uint16_t texture, vertex_count, triangle_count, pad;
    // followed by T3DVertPacked[(vertex_count + 1) / 2], then uint8_t[3 * triangle_count]
} level_batch_t;

struct level_s {
    world_t world;
    sprite_t **sprites;
    T3DMat4FP *matrices;     // per room: mirror, translate, unscale
    rspq_block_t **blocks;   // one recorded draw list per room
};

bool level_load(level_t *level, const char *path);
// Rebuilds the room matrices for the current camera_mirror setting.
void level_set_mirror(level_t *level);
// Draws one room inside a Tiny3D frame (pushes its own matrix).
void level_draw_room(level_t *level, int room);
// Records every room's draw list now, so first sight of a room costs nothing.
void level_prepare(level_t *level);
// False if the room's bounds lie entirely behind the camera plane.
bool level_room_in_front(const level_t *level, int room, const float eye[3], const float forward[3]);
// Records drawing of a batch list (used for rooms and objects).
void level_draw_batches(level_t *level, const uint8_t *batches, int count);
