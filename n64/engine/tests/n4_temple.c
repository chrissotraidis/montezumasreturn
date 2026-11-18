// N4 integration probe: replay controller actions from the host Temple run.
// No player positions or enemy outcomes are supplied by the replay.
#include <libdragon.h>
#include <math.h>
#include "../actors.h"
#include "../camera.h"
#include "../campaign.h"
#include "../harness.h"
#include "../input.h"
#include "../level.h"
#include "../objects.h"

static void trace(uint32_t tick, float stage, const player_t *p, const world_t *w,
                  const events_t *e, const actors_t *a, const campaign_t *c) {
    debugf("MR64C %lu %.6f %.6f %.6f %.6f %.6f %.8s %d %d %d %.4f %d %.6f %d %d\n",
           (unsigned long)tick, p->p[0], p->p[1], p->p[2], p->yaw, p->pitch,
           w->rooms[p->room].name, e->points, e->complete ? 4 : 3,
           e->checkpoint, p->health, a->treasure, stage, c->lives, c->deaths);
}

static uint32_t draw(level_t *level, objects_t *objects, const player_t *p, T3DViewport *viewport) {
    const uint32_t start = (uint32_t)get_ticks_us();
    float eye[3];
    player_eye(p, eye);
    camera_t cam = {eye[0], eye[1], eye[2], p->yaw, p->pitch};
    camera_apply(viewport, &cam);
    objects_begin_frame(objects);
    const float forward[3] = {sinf(p->yaw), 0, -cosf(p->yaw)};
    objects_set_view(objects, eye, forward);
    surface_t *fb = display_get();
    rdpq_attach(fb, display_get_zbuf());
    t3d_frame_start();
    t3d_viewport_attach(viewport);
    t3d_screen_clear_color(RGBA32(0, 0, 0, 255));
    t3d_screen_clear_depth();
    t3d_light_set_ambient((uint8_t[4]){255, 255, 255, 255});
    t3d_light_set_count(0);
    rdpq_mode_filter(FILTER_BILINEAR);
    for (int i = 0; i < p->seen_count; ++i) {
        const int room = p->seen[i];
        if (room != p->room && !level_room_in_front(level, room, eye, forward)) continue;
        level_draw_room(level, room);
        objects_draw_room(objects, level, room);
    }
    const bool dumping = harness_wants_dump();
    if (dumping) rdpq_detach_wait();
    // Exclude ISViewer framebuffer transmission from the frame measurement.
    const uint32_t elapsed = (uint32_t)get_ticks_us() - start;
    if (dumping) {
        harness_frame(fb);
        display_show(fb);
    } else {
        harness_frame(NULL);
        rdpq_detach_show();
    }
    return elapsed;
}

int main(void) {
    harness_init("n4_temple");
    dfs_init(DFS_DEFAULT_LOCATION);
    display_init(RESOLUTION_320x240, DEPTH_16_BPP, 3, GAMMA_NONE, FILTERS_RESAMPLE);
    rdpq_init();
    t3d_init((T3DInitParams){});
    static level_t level;
    static objects_t objects;
    static events_t events;
    static actors_t actors;
    replay_t replay;
    if (!level_load(&level, "rom:/level.bin") ||
        !objects_load(&objects, &level.world, "rom:/objects.bin") ||
        !replay_open(&replay, "rom:/temple.bin")) harness_done("fail load");
    int size;
    uint8_t *data = asset_load("rom:/portals.bin", &size);
    if (!world_set_portals(&level.world, data, size)) harness_done("fail portals");
    data = asset_load("rom:/events.bin", &size);
    if (!events_init(&events, data, size, objects.bodies)) harness_done("fail events");
    data = asset_load("rom:/actors.bin", &size);
    if (!actors_init(&actors, data, size, &level.world)) harness_done("fail actors");
    level.world.ropes = actors.ropes;
    level.world.rope_count = actors.rope_count;
    events.wake = actors_wake;
    events.wake_ctx = &actors;
    objects_bind_actors(&objects, &actors, &events);
    if (!objects_load_animations(&objects, "rom:/animations.bin")) harness_done("fail animations");
    debugf("MR64 animations clips=%d bindings=%d\n", objects.animations.clip_count,
           objects.animations.binding_count);
    objects_prepare(&objects, &level);
    level_prepare(&level);
    player_t player;
    const level_room_t *start = &level.world.rooms[world_find_room(&level.world, "CANNY")];
    player_spawn(&player, &level.world, start->camera, start->camera[3], start->camera[4]);
    campaign_t campaign;
    data = asset_load("rom:/gameplay.bin", &size);
    if (!campaign_init(&campaign, &level.world, &player, 3, data, size)) harness_done("fail gameplay");
    T3DViewport viewport = t3d_viewport_create();
    float *last_health = malloc((size_t)actors.count * sizeof(float));
    bool *hit_captured = calloc((size_t)actors.count, sizeof(bool));
    bool *score_captured = calloc((size_t)level.world.room_count, sizeof(bool));
    for (int i = 0; i < actors.count; ++i) last_health[i] = -999;
    uint32_t logic_total = 0, logic_worst = 0, frame_total = 0, frame_worst = 0, frames = 0;
    int last_score = -1;
    int last_deaths = 0;
    float stage = 0;
    input_t in;
    trace(1, stage, &player, &level.world, &events, &actors, &campaign);
    for (int i = 0; i < actors.count; ++i)
        debugf("MR64E 1 %.8s %.6f\n", actors.list[i].def->name, actors.list[i].health);
    while (replay_next(&replay, &in)) {
        const uint32_t t0 = (uint32_t)get_ticks_us();
        player_tick(&player, &level.world, &in);
        events_tick(&events, in.dt, player.p);
        actors_tick(&actors, &level.world, &player, &events, in.dt);
        campaign_tick(&campaign, &player, &level.world, in.dt);
        objects_step_animations(&objects, in.dt, player.seen, player.seen_count);
        stage += in.dt;
        const uint32_t logic_us = (uint32_t)get_ticks_us() - t0;
        logic_total += logic_us;
        if (logic_us > logic_worst) logic_worst = logic_us;
        trace(replay.next + 1, stage, &player, &level.world, &events, &actors, &campaign);
        bool capture = replay.next == 1 || events.complete || campaign.deaths != last_deaths;
        if (campaign.deaths != last_deaths) {
            debugf("MR64 regeneration tick=%lu hats=%d deaths=%d pos=%.6f,%.6f,%.6f health=%.4f\n",
                   (unsigned long)(replay.next + 1), campaign.lives, campaign.deaths,
                   player.p[0], player.p[1], player.p[2], player.health);
            last_deaths = campaign.deaths;
        }
        for (int i = 0; i < actors.count; ++i) {
            const actor_t *a = &actors.list[i];
            if (a->health != last_health[i]) {
                debugf("MR64E %lu %.8s %.6f\n", (unsigned long)(replay.next + 1), a->def->name, a->health);
                last_health[i] = a->health;
            }
            if (!hit_captured[i] && a->health < a->def->health && a->alive) {
                capture = true;
                hit_captured[i] = true;
            }
        }
        const bool changed = events.points != last_score;
        if (changed && !score_captured[player.room]) {
            capture = true;
            score_captured[player.room] = true;
        }
        // Logic runs near 60 Hz; draw every other tick for the 30 fps target.
        if (!(replay.next & 1) || capture) {
            if (capture) harness_dump_at(harness_frame_number());
            last_score = events.points;
            const uint32_t frame_us = draw(&level, &objects, &player, &viewport);
            frame_total += frame_us;
            if (frame_us > frame_worst) frame_worst = frame_us;
            ++frames;
        }
        if (campaign.game_over) harness_done("fail no hats remaining");
        if (events.complete) break;
    }
    heap_stats_t heap;
    sys_get_heap_stats(&heap);
    debugf("MR64 campaign ticks=%lu score=%d complete=%d actors=%d pickups=%d ropes=%d lives=%d deaths=%d heap=%d "
           "logic_avg_us=%lu logic_worst_us=%lu draw_avg_us=%lu draw_worst_us=%lu\n",
           (unsigned long)replay.next, events.points, events.complete, actors.count, actors.pickup_count,
           actors.rope_count, campaign.lives, campaign.deaths, heap.used,
           (unsigned long)(logic_total / replay.next), (unsigned long)logic_worst,
           (unsigned long)(frame_total / frames), (unsigned long)frame_worst);
    harness_done(events.complete ? "ok Temple complete" : "fail Temple replay exhausted");
}
