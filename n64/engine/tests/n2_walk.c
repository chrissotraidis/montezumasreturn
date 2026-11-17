// N2: walk the original route through connected Temple rooms. An autopilot
// steers Max with controller actions toward the reference path; walls,
// floors and gravity decide where he goes. Ticks use t1.rec's timing.
// Variants (see the Makefile):
//   MR64_REPLAY   N3: Max gets only t1.rec's actions (no autopilot).
//   MR64_ROUTE    a later part of the route ("rom:/t1routeB.bin"), spawned
//                 at its first point.
#include <libdragon.h>
#include <math.h>
#include <t3d/t3d.h>
#include "../autopilot.h"
#include "../camera.h"
#include "../harness.h"
#include "../input.h"
#include "../level.h"
#include "../player.h"

#ifdef MR64_ROUTE
#define ROUTE_FILE MR64_ROUTE
#else
#define ROUTE_FILE "rom:/t1route.bin"
#endif
#define DRAW_MAX 16

// The current room and rooms up to two links away.
static int visible_rooms(const level_t *level, int start, int out[DRAW_MAX]) {
    int count = 0;
    out[count++] = start;
    for (int i = 0; i < count && count < DRAW_MAX; ++i) {
        if (i > 0 && count > 6) break;
        const level_room_t *r = &level->world.rooms[out[i]];
        for (int l = 0; l < 6 && count < DRAW_MAX; ++l) {
            int link = r->links[l], seen = 0;
            if (link < 0) continue;
            for (int k = 0; k < count; ++k) seen |= out[k] == link;
            if (!seen) out[count++] = link;
        }
    }
    return count;
}

int main(void) {
    harness_init("n2_walk");
    dfs_init(DFS_DEFAULT_LOCATION);
    display_init(RESOLUTION_320x240, DEPTH_16_BPP, 3, GAMMA_NONE, FILTERS_RESAMPLE);
    rdpq_init();
    t3d_init((T3DInitParams){});
    level_t level;
    replay_t replay;
    route_t route = {0};
    if (!level_load(&level, "rom:/level.bin") || !replay_open(&replay, "rom:/t1rec.bin"))
        harness_done("fail load");
    player_t pl;
#ifdef MR64_REPLAY
    // N3 segments: each starts from a reference state and replays the
    // recorded actions (rom:/t1segs.bin from n64/tools/segments.py).
    if (dfs_open("/t1segs.bin") >= 0) {
        int size = 0;
        const uint8_t *segs = asset_load("rom:/t1segs.bin", &size);
        const uint32_t count = *(const uint32_t *)(segs + 8), length = *(const uint32_t *)(segs + 12);
        debugf("MR64 segments=%lu length=%lu\n", (unsigned long)count, (unsigned long)length);
        for (uint32_t s = 0; s < count; ++s) {
            const uint8_t *rec = segs + 16 + 36 * s;
            const uint32_t start = *(const uint32_t *)rec;
            const float *f = (const float *)(rec + 4);   // x y z vx vy vz yaw yaw_rate
            player_spawn(&pl, &level.world, f, f[6], 0);
            pl.v[0] = f[3], pl.v[1] = f[4], pl.v[2] = f[5];
            pl.yaw_rate = f[7];
            replay.next = start - 1;
            input_t in;
            for (uint32_t k = 0; k < length && replay_next(&replay, &in); ++k) {
                player_tick(&pl, &level.world, &in);
                debugf("MR64S %lu %lu %.4f %.4f %.4f %.4f %d %d %04x\n", (unsigned long)start,
                       (unsigned long)replay.next, pl.p[0], pl.p[1], pl.p[2], pl.yaw, pl.grounded,
                       pl.contact_count, in.held);
            }
        }
        harness_done("ok");
    }
    // The original starts Max at CANNY's camera point, looking down (trace tick 1).
    const level_room_t *canny = &level.world.rooms[world_find_room(&level.world, "CANNY")];
    player_spawn(&pl, &level.world, canny->camera, canny->camera[3], canny->camera[4]);
#else
    int route_size = 0;
    const uint8_t *route_data = asset_load(ROUTE_FILE, &route_size);
    if (!route_init(&route, route_data, route_size))
        harness_done("fail route");
#ifdef MR64_ROUTE
    const float *a = &route.points[0], *b = &route.points[3 * 4];
    player_spawn(&pl, &level.world, a, atan2f(b[0] - a[0], -(b[2] - a[2])), 0);
#else
    const level_room_t *canny = &level.world.rooms[world_find_room(&level.world, "CANNY")];
    player_spawn(&pl, &level.world, canny->camera, canny->camera[3], canny->camera[4]);
#endif
#endif
    debugf("MR64 ticks=%lu waypoints=%lu start %.3f %.3f %.3f room=%.8s\n", replay.ticks,
           route.count, pl.p[0], pl.p[1], pl.p[2], level.world.rooms[pl.room].name);

    const int dumps[] = {40, 400, 1200, 1600, 2800, 3600, 4400};
    for (unsigned i = 0; i < sizeof dumps / sizeof *dumps; ++i) harness_dump_at(dumps[i]);
    T3DViewport viewport = t3d_viewport_create();
    const uint8_t ambient[4] = {255, 255, 255, 255};
    uint32_t worst_us = 0, total_us = 0, physics_worst = 0;
    int last_room = -1, rooms_visited = 0;
    input_t in;
    while (replay_next(&replay, &in)) {
#ifndef MR64_REPLAY
        autopilot(&route, &pl, &in);
#endif
        const uint32_t t0 = (uint32_t)get_ticks_us();
        player_tick(&pl, &level.world, &in);
        const uint32_t t1 = (uint32_t)get_ticks_us();
        if (t1 - t0 > physics_worst) physics_worst = t1 - t0;
        if (pl.room != last_room) {
            debugf("MR64 room tick=%lu %.8s\n", (unsigned long)replay.next,
                   level.world.rooms[pl.room].name);
            last_room = pl.room;
            ++rooms_visited;
        }
        debugf("MR64T %lu %.4f %.4f %.4f %.4f %d %d %04x\n", (unsigned long)replay.next, pl.p[0],
               pl.p[1], pl.p[2], pl.yaw, pl.grounded, pl.contact_count, in.held);
        camera_t cam = {pl.p[0], pl.p[1] + PLAYER_EYE, pl.p[2], pl.yaw, 0};
        camera_apply(&viewport, &cam);
        surface_t *fb = display_get();
        rdpq_attach(fb, display_get_zbuf());
        t3d_frame_start();
        t3d_viewport_attach(&viewport);
        t3d_screen_clear_color(RGBA32(0, 0, 0, 255));
        t3d_screen_clear_depth();
        t3d_light_set_ambient(ambient);
        t3d_light_set_count(0);
        rdpq_mode_filter(FILTER_BILINEAR);
        int rooms[DRAW_MAX];
        const int n = visible_rooms(&level, pl.room, rooms);
        for (int r = 0; r < n; ++r) level_draw_room(&level, rooms[r]);
        rdpq_detach_wait();
        const uint32_t frame_us = (uint32_t)get_ticks_us() - t0;
        if (replay.next > 10 && frame_us > worst_us) worst_us = frame_us;
        total_us += frame_us;
        harness_frame(fb);
        display_show(fb);
    }
    heap_stats_t heap;
    sys_get_heap_stats(&heap);
    debugf("MR64 frames avg_us=%lu worst_us=%lu physics_worst_us=%lu rooms_entered=%d heap=%d "
           "waypoint=%lu/%lu\n",
           (unsigned long)(total_us / replay.ticks), (unsigned long)worst_us,
           (unsigned long)physics_worst, rooms_visited, heap.used, route.next, route.count);
    harness_done("ok");
}
