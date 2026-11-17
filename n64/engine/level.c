#include "level.h"
#include "camera.h"
#include <string.h>

bool level_load(level_t *level, const char *path) {
    int size = 0;
    uint8_t *data = asset_load(path, &size);
    if (!world_init(&level->world, data, size)) {
        debugf("level: bad file %s\n", path);
        return false;
    }
    data_cache_hit_writeback(data, size);
    world_build_grids(&level->world);
    const world_t *w = &level->world;
    level->sprites = calloc(w->texture_count, sizeof(sprite_t *));
    for (int i = 0; i < w->texture_count; ++i) {
        char name[40];
        snprintf(name, sizeof name, "rom:/tex/%.8s.sprite", w->textures[i].name);
        level->sprites[i] = sprite_load(name);
    }
    level->blocks = calloc(w->room_count, sizeof(rspq_block_t *));
    level->matrices = malloc_uncached(w->room_count * sizeof(T3DMat4FP));
    level_set_mirror(level);
    return true;
}

void level_set_mirror(level_t *level) {
    const float m = camera_mirror ? -1.0f : 1.0f;
    for (int i = 0; i < level->world.room_count; ++i) {
        const level_room_t *r = &level->world.rooms[i];
        const float s = 1.0f / r->scale;
        // Recorded draw lists point at these matrices, so updating them in place is enough.
        t3d_mat4fp_from_srt_euler(&level->matrices[i], (float[3]){m * s, s, s}, (float[3]){0, 0, 0},
                                  (float[3]){m * r->translation[0], r->translation[1],
                                             r->translation[2]});
    }
}

static void record_room(level_t *level, int index) {
    const level_room_t *room = &level->world.rooms[index];
    rspq_block_begin();
    t3d_matrix_push(&level->matrices[index]);
    level_draw_batches(level, level->world.data + room->offset, room->batch_count);
    t3d_matrix_pop(1);
    level->blocks[index] = rspq_block_end();
}

void level_draw_batches(level_t *level, const uint8_t *p, int count) {
    int texture = -2;
    for (int b = 0; b < count; ++b) {
        const level_batch_t *batch = (const level_batch_t *)p;
        const T3DVertPacked *verts = (const T3DVertPacked *)(p + 8);
        const uint8_t *tris = p + 8 + 32 * ((batch->vertex_count + 1) / 2);
        if (batch->texture != texture) {
            texture = batch->texture;
            if (texture == LEVEL_NO_TEXTURE) {
                rdpq_mode_combiner(RDPQ_COMBINER_SHADE);
                t3d_state_set_drawflags(T3D_FLAG_SHADED | T3D_FLAG_DEPTH);
            } else {
                rdpq_mode_combiner(RDPQ_COMBINER_TEX_SHADE);
                rdpq_mode_alphacompare(128);   // cutout texels (palette index 255)
                t3d_state_set_drawflags(T3D_FLAG_TEXTURED | T3D_FLAG_SHADED | T3D_FLAG_DEPTH);
                rdpq_sprite_upload(TILE0, level->sprites[texture], &(rdpq_texparms_t){
                    .s.repeats = REPEAT_INFINITE, .t.repeats = REPEAT_INFINITE});
            }
        }
        t3d_vert_load(verts, 0, batch->vertex_count);
        for (int t = 0; t < batch->triangle_count; ++t)
            t3d_tri_draw(tris[3 * t], tris[3 * t + 1], tris[3 * t + 2]);
        t3d_tri_sync();
        int size = 8 + 32 * ((batch->vertex_count + 1) / 2) + 3 * batch->triangle_count;
        p += (size + 7) & ~7;
    }
}

void level_prepare(level_t *level) {
    for (int r = 0; r < level->world.room_count; ++r)
        if (!level->blocks[r]) record_room(level, r);
}

bool level_room_in_front(const level_t *level, int room, const float eye[3], const float forward[3]) {
    const level_room_t *r = &level->world.rooms[room];
    // The bounds corner furthest along the view direction.
    float along = 0;
    for (int i = 0; i < 3; ++i)
        along += ((forward[i] >= 0 ? r->max[i] : r->min[i]) - eye[i]) * forward[i];
    return along > -0.5f;
}

void level_draw_room(level_t *level, int room) {
    if (!level->blocks[room])
        record_room(level, room);
    rspq_block_run(level->blocks[room]);
}
