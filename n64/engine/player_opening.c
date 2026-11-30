#include "player_opening.h"
#include "objects.h"
#include "camera.h"
#include "stage_paths.h"
#include <math.h>
#include <string.h>

static bodies_t bodies;
static animations_t animations;
static level_t materials;
static T3DMat4FP *matrices;
static uint8_t *geometry;
static unsigned nodes_per_slot;
static level_batch_bounds_t *bounds[2];
static struct {
    xform_t *nodes;
    float yaw;
    uint16_t clip;
    float seconds;
    bool valid;
} drawn_pose[2];

static void player_require(bool ok, const char *message) {
    if (ok) return;
    assertf(false, "%s", message);
    fprintf(stderr, "%s\n", message);
    abort();
}

static void load_opening(void) {
    int bytes;
    geometry = asset_load(PLAYER_ROM("objects.bin"), &bytes);
    const int geometry_bytes = bytes;
    player_require(geometry && bodies_init(&bodies, geometry, bytes, 1), "player geometry");
    const uint8_t *clips = asset_load(PLAYER_ROM("animations.bin"), &bytes);
    player_require(clips && animations_init(&animations, clips, bytes, bodies.count), "player clips");
    animations_reset(&animations);
    const level_texture_t *textures = asset_load(PLAYER_ROM("textures.bin"), &bytes);
    player_require(textures && bytes > 0 && bytes % sizeof(*textures) == 0, "player textures");
    const unsigned count = bytes / sizeof(*textures);
    materials.world.textures = textures;
    materials.world.texture_count = count;
    materials.sprites = calloc(count, sizeof(*materials.sprites));
    materials.sprite_used = calloc(count, sizeof(*materials.sprite_used));
    player_require(materials.sprites && materials.sprite_used, "player texture table");
    for (unsigned t = 0; t < count; ++t) {
        char path[80];
        snprintf(path, sizeof(path), PLAYER_ROM("%.8s.sprite"), textures[t].name);
        materials.sprites[t] = sprite_load(path);
        player_require(materials.sprites[t] != NULL, path);
    }
    uint32_t *lighting = asset_load(PLAYER_ROM("lighting.bin"), &bytes);
    player_require(lighting && bytes > 4 && level_lighting_init(&materials,(const uint8_t *)(lighting+1),
            bytes-4,lighting[0]), "player lighting");
    free(lighting);
    materials.palette_lighting = true;
    for (int part = 0; part < 2; ++part) {
        const object_node_t *nodes = bodies_nodes(&bodies, part);
        const int count = bodies.models[part].node_count;
        drawn_pose[part].nodes = malloc(count * sizeof(xform_t));
        player_require(drawn_pose[part].nodes != NULL, "player pose cache");
        bounds[part] = calloc(count, sizeof(*bounds[part]));
        player_require(bounds[part] != NULL, "player mesh bounds");
        for (int i = 0; i < count; ++i) {
            if (!nodes[i].batch_count) continue;
            player_require(level_bake_ambient(&materials, geometry + nodes[i].batches, nodes[i].batch_count,
                                              &bounds[part][i]), "player ambient colors");
        }
    }
    data_cache_hit_writeback(geometry, geometry_bytes);
    nodes_per_slot = bodies.models[0].node_count + bodies.models[1].node_count;
    matrices = malloc_uncached(2 * nodes_per_slot * sizeof(*matrices));
    player_require(matrices != NULL, "player pose matrices");
}

static bool in_view(const T3DViewport *viewport, const level_batch_bounds_t *box, const xform_t *pose) {
    T3DVec3 lo, hi;
    for (int i = 0; i < 3; ++i) {
        float center = pose->t[i], radius = 0;
        for (int j = 0; j < 3; ++j) {
            const float basis = pose->r[3*i+j];
            center += basis * box->center.v[j];
            radius += fabsf(basis) * box->extent.v[j];
        }
        // Keep a full near-plane distance around limbs crossing the camera.
        // This also covers fixed-point model and view rounding.
        lo.v[i] = (center-radius-.10f) * RENDER_UNITS_PER_WORLD_UNIT;
        hi.v[i] = (center+radius+.10f) * RENDER_UNITS_PER_WORLD_UNIT;
    }
    return t3d_frustum_vs_aabb(&viewport->viewFrustum, &lo, &hi);
}

static void draw_part(const player_t *player, int part, int role, int variant, float seconds, unsigned slot,
                      const light_point_t *lights, unsigned light_count, const T3DViewport *viewport) {
    body_t *body = &bodies.list[part];
    animations_step(&animations, part, role, 0);
    animation_state_t *state = &animations.states[animations.binding_of[part]];
    // The exporter orders each part's directional clips immediately after
    // its straight strike, in strike_pose order.
    state->clip += variant;
    state->seconds = seconds;
    state->previous_clip = UINT16_MAX; // PLAYER.OAT disables smoothing on both bodies.
    const poses_t pose = {.bodies = &bodies, .animations = &animations};
    const int count = bodies.models[part].node_count;
    xform_t *nodes = drawn_pose[part].nodes;
    if (!drawn_pose[part].valid || drawn_pose[part].clip != state->clip ||
        drawn_pose[part].seconds != seconds || drawn_pose[part].yaw != player->yaw ||
        memcmp(body->now.t, player->p, sizeof(player->p))) {
        const float c = cosf(player->yaw), s = sinf(player->yaw);
        body->now = (xform_t){.r = {c, 0, -s, 0, 1, 0, s, 0, c}};
        memcpy(body->now.t, player->p, sizeof(body->now.t));
        poses_draw_nodes(&pose, part, nodes);
        drawn_pose[part].yaw = player->yaw;
        drawn_pose[part].clip = state->clip;
        drawn_pose[part].seconds = seconds;
        drawn_pose[part].valid = true;
    }
    const object_node_t *metadata = bodies_nodes(&bodies, part);
    T3DMat4FP *frame = matrices + slot * nodes_per_slot + (part ? bodies.models[0].node_count : 0);
    for (int n = 0; n < count; ++n) {
        if (!metadata[n].batch_count || (viewport && !in_view(viewport, &bounds[part][n], &nodes[n]))) continue;
        objects_pose_to_fixed(&frame[n], &nodes[n]);
        t3d_matrix_push(&frame[n]);
        const uint8_t *batches = geometry + metadata[n].batches;
        player_require(level_draw_player_batches(&materials, batches, metadata[n].batch_count, &nodes[n],
                    lights, light_count, &bounds[part][n]), "player limb shading");
        t3d_matrix_pop(1);
    }
}

void player_opening_draw(const player_t *player, level_t *scene, float seconds, unsigned slot, const T3DViewport *viewport) {
    const char *room = scene->world.rooms[player->room].name;
    // A ceiling touch can set grounded while Max is still falling from spawn.
    const bool entrance_fall = player->spawn_fall_view && player->v[1] < 0;
    const bool descending = player->v[1] < 0 &&
        (player->spawn_fall_view || !strncmp(room, "CANNY", 8) || !strncmp(room, "FUNNEL", 8));
    // The settled stance is visible on a downward glance. Measure motion
    // relative to the supporting surface so a stationary rider keeps it.
    // A released shuffle has already selected a resting foot while yaw coasts.
    const bool settling = player->walk_variant >= GAIT_RIGHT_REST;
    bool standing = !entrance_fall && player->pitch < 0 && player->grounded && PLAYER_LOCOMOTION(player) == 1 &&
                    (settling || fabsf(player->yaw_rate) < .01f);
    if (standing) {
        float speed_squared = 0;
        for (int i = 0; i < 3; ++i) {
            float relative = player->v[i] - player->ground_v[i];
            speed_squared += relative * relative;
        }
        standing = speed_squared < .25f;
    }
    bool walking = !entrance_fall && player->walking && player->pitch < 0;
    if (!walking && !standing && !descending && !player->attack_phase && !player->jump_pose_seconds) return;
    if (!geometry) load_opening();
    light_point_t selected[LIGHT_MAX_RENDER];
    unsigned count = 0;
    const light_point_t *lights = NULL;
    // Room geometry and Max render from the same simulation tick. Reuse the
    // ordered light list only if this room submitted vertices this frame.
    const room_light_cache_t *cache = scene->room_light_cache ? &scene->room_light_cache[player->room] : NULL;
    if (cache && cache->valid && scene->light_started &&
        cache->slot_frame[scene->light_slot] == scene->light_frame) {
        count = cache->count;
        if (count) lights = cache->lights;
    } else if (level_select_lights(scene,player->room,selected,&count) && count) {
        lights = selected;
    }
    if (lights) level_lighting_begin(&materials);
    bool kick = player->attack_kind == ATTACK_KICK && player->attack_phase;
    if (player->jump_pose_seconds > 0 && !kick) {
        // Hold the last authored pose if a long jump outlasts the clip.
        draw_part(player, 0, ANIM_MOVE, 0, fminf(player->jump_pose_seconds, JUMP_POSE_DURATION-.0001f),
                  slot, lights, count, viewport);
    } else if (walking && !kick) {
        draw_part(player, 0, ANIM_HIT, player->walk_variant, player->walk_frame / 30.f, slot, lights, count, viewport);
    } else if (standing && !kick) {
        draw_part(player, 0, ANIM_IDLE, player->walk_variant == GAIT_LEFT_REST,
                  (settling ? player->walk_frame : 9.999f) / 30.f, slot, lights, count, viewport);
    } else if (descending && !kick) draw_part(player, 0, ANIM_RUN, STRIKE_STRAIGHT, seconds, slot, lights, count, viewport);
    if (player->attack_phase) {
        // The original extends to frame five, holds, then retracts toward
        // frame 24. The controller's strike/recovery timer survives Pak loads.
        float frame = player->attack_phase == 1
            ? fminf(4.9999f, (ATTACK_ACTIVE - player->attack_timer) * (kick ? 66.67f : 100.f))
            : fminf(STRIKE_LAST_FRAME, strike_recovery_frame(player->attack_timer));
        draw_part(player, kick ? 0 : 1, ANIM_ATTACK, player->strike_pose, frame / 30.f, slot, lights, count, viewport);
    }
}
