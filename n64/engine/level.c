#include "level.h"
#include <string.h>

_Static_assert(sizeof(level_room_t) == 92, "room record layout");
_Static_assert(sizeof(level_texture_t) == 12, "texture record layout");

bool level_load(level_t *level, const char *path) {
    int size = 0;
    uint8_t *data = asset_load(path, &size);
    if (!data || size < 12 || memcmp(data, "MR64LV02", 8)) {
        debugf("level: bad file %s\n", path);
        return false;
    }
    level->data = data;
    level->room_count = data[8] << 8 | data[9];
    level->texture_count = data[10] << 8 | data[11];
    level->textures = (const level_texture_t *)(data + 12);
    level->rooms = (const level_room_t *)(data + 12 + 12 * level->texture_count);
    data_cache_hit_writeback(data, size);
    level->sprites = calloc(level->texture_count, sizeof(sprite_t *));
    for (int i = 0; i < level->texture_count; ++i) {
        char name[40];
        snprintf(name, sizeof name, "rom:/tex/%.8s.sprite", level->textures[i].name);
        level->sprites[i] = sprite_load(name);
    }
    level->blocks = calloc(level->room_count, sizeof(rspq_block_t *));
    level->matrices = malloc_uncached(level->room_count * sizeof(T3DMat4FP));
    for (int i = 0; i < level->room_count; ++i) {
        const level_room_t *r = &level->rooms[i];
        const float s = 1.0f / r->scale;
        // The original world is left-handed; mirror X (see camera.h).
        t3d_mat4fp_from_srt_euler(&level->matrices[i], (float[3]){-s, s, s}, (float[3]){0, 0, 0},
                                  (float[3]){-r->translation[0], r->translation[1],
                                             r->translation[2]});
    }
    return true;
}

int level_find_room(const level_t *level, const char *name) {
    for (int i = 0; i < level->room_count; ++i)
        if (!strncmp(level->rooms[i].name, name, 8))
            return i;
    return -1;
}

static void record_room(level_t *level, int index) {
    const level_room_t *room = &level->rooms[index];
    const uint8_t *p = level->data + room->offset;
    int texture = -2;
    rspq_block_begin();
    t3d_matrix_push(&level->matrices[index]);
    for (int b = 0; b < room->batch_count; ++b) {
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
    t3d_matrix_pop(1);
    level->blocks[index] = rspq_block_end();
}

void level_draw_room(level_t *level, int room) {
    if (!level->blocks[room])
        record_room(level, room);
    rspq_block_run(level->blocks[room]);
}
