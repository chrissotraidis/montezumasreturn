#include "player_opening.h"
#include "objects.h"
#include "stage_paths.h"
#include <math.h>
#include <string.h>

static bodies_t bodies;
static animations_t animations;
static level_t materials;
static T3DMat4FP *matrices;
static const uint8_t *geometry;

static void load_opening(void) {
    int bytes;
    geometry = asset_load(STAGE_ROM("player/objects.bin"), &bytes);
    assertf(geometry && bodies_init(&bodies, geometry, bytes, 1), "player geometry");
    const uint8_t *clips = asset_load(STAGE_ROM("player/animations.bin"), &bytes);
    assertf(clips && animations_init(&animations, clips, bytes, bodies.count), "player clips");
    animations_reset(&animations);
    const level_texture_t *textures = asset_load(STAGE_ROM("player/textures.bin"), &bytes);
    assertf(textures && bytes > 0 && bytes % sizeof(*textures) == 0, "player textures");
    const unsigned count = bytes / sizeof(*textures);
    materials.world.textures = textures;
    materials.world.texture_count = count;
    materials.sprites = calloc(count, sizeof(*materials.sprites));
    materials.sprite_used = calloc(count, sizeof(*materials.sprite_used));
    assertf(materials.sprites && materials.sprite_used, "player texture table");
    for (unsigned t = 0; t < count; ++t) {
        char path[80];
        snprintf(path, sizeof(path), "%splayer/%.8s.sprite", stage_rom_root(), textures[t].name);
        materials.sprites[t] = sprite_load(path);
        assertf(materials.sprites[t], "player texture %.8s", textures[t].name);
    }
    matrices = malloc_uncached(2 * bodies.models[0].node_count * sizeof(*matrices));
    assertf(matrices, "player pose matrices");
}

void player_opening_draw(const player_t *player, const char room[8], float seconds, unsigned slot) {
    if ((strncmp(room, "CANNY", 8) && strncmp(room, "FUNNEL", 8)) || player->v[1] >= 0) return;
    if (!geometry) load_opening();
    body_t *legs = &bodies.list[0];
    const float c = cosf(player->yaw), s = sinf(player->yaw);
    legs->now = (xform_t){.r = {c, 0, -s, 0, 1, 0, s, 0, c}};
    memcpy(legs->now.t, player->p, sizeof(legs->now.t));
    animations.states[animations.binding_of[0]].seconds = seconds;
    const poses_t pose = {.bodies = &bodies, .animations = &animations};
    const int count = bodies.models[0].node_count;
    xform_t nodes[count];
    poses_draw_nodes(&pose, 0, nodes);
    const object_node_t *metadata = bodies_nodes(&bodies, 0);
    T3DMat4FP *frame = matrices + slot * count;
    for (int n = 0; n < count; ++n) {
        if (!metadata[n].batch_count) continue;
        objects_pose_to_fixed(&frame[n], &nodes[n]);
        t3d_matrix_push(&frame[n]);
        level_draw_batches(&materials, geometry + metadata[n].batches, metadata[n].batch_count);
        t3d_matrix_pop(1);
    }
}
