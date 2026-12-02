// Level rendering on the N64: textures, room matrices and recorded draw lists
// on top of the shared world data (world.h).
#pragma once
#include "render_queue.h"
#include <libdragon.h>
#include <t3d/t3d.h>
#include "world.h"
#include "bodies.h"
#include "stream.h"
#include "room_anchor.h"
#include "lights.h"

typedef struct {
    uint16_t texture, vertex_count, triangle_count, pad;
    // followed by T3DVertPacked[(vertex_count + 1) / 2], then uint8_t[3 * triangle_count]
} level_batch_t;

typedef struct { float position[3],normal[3]; } room_light_frame_t;

typedef struct {
    unsigned offset,pairs,count;
    bool valid,frames_ready;
    uint8_t current_colors;
    uint8_t *beam_positions;
    unsigned beam_count;
    unsigned slot_frame[2],slot_offset[2];
    unsigned shaded_frame;  // light_frame of the last full shade (0: none)
    light_point_t lights[LIGHT_MAX_RENDER];
    unsigned hits,misses,held,source_changes[LIGHT_MAX_RENDER];
    uint64_t shade_us,copy_us;
} room_light_cache_t;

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
    render_fence_t matrix_fence[2];
    room_anchor_t anchor;
    light_material_t *light_materials;
    unsigned light_material_count,light_capacity,light_used,light_peak,light_slot;
    T3DVertPacked *light_vertices;
    render_fence_t light_fence[2];
    bool light_started,light_pending[2],palette_lighting;
    unsigned light_frame;
    // CPU colors only; streamed geometry and fenced GPU vertices stay separate.
    room_light_cache_t *room_light_cache;
    uint32_t *room_light_colors;
    room_light_frame_t *room_light_frames;
    float *room_light_contributions; // leading exact source contributions per vertex
    unsigned room_light_allocated,room_light_hits,room_light_misses;
    rspq_block_t **blocks;   // one recorded draw list per room
};

bool level_load(level_t *level, const char *path);
// Rebuilds the room matrices for the current camera_mirror setting.
void level_set_mirror(level_t *level);
// Begins room drawing after viewport attachment. Fences the previous slot's users.
void level_begin_frame(level_t *level,const T3DViewport *viewport,const float eye[3]);
// Draws one room inside a Tiny3D frame (pushes its own matrix).
void level_draw_room(level_t *level, int room);
// Player ROMs: when a room's lights change on consecutive frames, reuse the
// previous frame's colours on alternate frames (lights update at 15 Hz or
// faster). Probes and evidence ROMs leave this off for exact per-frame shading.
extern bool level_light_half_rate;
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

// Explicit opt-in material dictionary. Packed vertex norm fields hold material
// indices (0xffff retains its original RGBA). No legacy scene binds this path.
bool level_select_lights(level_t *level,int room,light_point_t lights[LIGHT_MAX_RENDER],unsigned *count);
typedef struct { T3DVec3 center, extent; unsigned packed_pairs; rspq_block_t *lit, *ambient; } level_batch_bounds_t;
bool level_draw_player_batches(level_t *level,const uint8_t *batches,int count,const xform_t *world,
                               const light_point_t *lights,unsigned count_lights,level_batch_bounds_t *bounds);
bool level_bake_ambient(level_t *level,uint8_t *batches,unsigned count,level_batch_bounds_t *bounds);
bool level_lighting_init(level_t *level,const uint8_t *materials,size_t size,unsigned packed_pairs);
void level_lighting_begin(level_t *level);
bool level_draw_lit_batches(level_t *level,const uint8_t *batches,int count,const xform_t *world,
                            const light_point_t *points,unsigned light_count);
