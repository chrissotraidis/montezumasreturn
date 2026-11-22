// Level rendering on the N64: textures, room matrices and recorded draw lists
// on top of the shared world data (world.h).
#pragma once
#include <libdragon.h>
#include <t3d/t3d.h>
#include "world.h"
#include "stream.h"
#include "room_anchor.h"

typedef struct {
    uint16_t texture, vertex_count, triangle_count, pad;
    // followed by T3DVertPacked[(vertex_count + 1) / 2], then uint8_t[3 * triangle_count]
} level_batch_t;

struct level_s {
    world_t world;
    stream_t room_stream;
    uint64_t resident;
    struct objects_s *objects;
    uint32_t *sprite_sizes,*sprite_used;
    bool *sprite_keep;
    size_t sprite_bytes,sprite_peak;
    bool textures_prewarmed;
    uint32_t sprite_clock,resident_changes,resident_frames;
    size_t payload_peak;
    sprite_t **sprites;
    T3DMat4FP *matrices;     // per room: mirror, translate, unscale
    T3DMat4FP *draw_matrices; // two fenced slots, independent of immutable bases
    bool *matrix_ready;
    unsigned matrix_slot;
    bool matrix_started,matrix_pending[2];
    rspq_syncpoint_t matrix_fence[2];
    room_anchor_t anchor;
    rspq_block_t **blocks;   // one recorded draw list per room
};

bool level_load(level_t *level, const char *path);
// Rebuilds the room matrices for the current camera_mirror setting.
void level_set_mirror(level_t *level);
// Begins room drawing after viewport attachment. Fences the previous slot's users.
void level_begin_frame(level_t *level,const T3DViewport *viewport,const float eye[3]);
// Draws one room inside a Tiny3D frame (pushes its own matrix).
void level_draw_room(level_t *level, int room);
// Records every room's draw list now, so first sight of a room costs nothing.
void level_prepare(level_t *level);
// Conservative room mesh bounds against the actual view frustum.
bool level_room_in_view(const level_t *level,int room,const T3DViewport *viewport);
// Records drawing of a batch list (used for rooms and objects).
void level_draw_batches(level_t *level, const uint8_t *batches, int count);

// Residency is independent of logical portal visibility.
void level_resident(void *level,int room);
void level_end_frame(level_t *level);
void level_mark_textures(level_t *level,const uint8_t *batches,int count);
void level_prefetch_batches(level_t *level,const uint8_t *batches,int count);

void level_report(const level_t *level);
