// N1: draw the converted Temple from CANNY's editor camera, dump a frame,
// and report load and frame timing.
#include <libdragon.h>
#include <t3d/t3d.h>
#include "../camera.h"
#include "../harness.h"
#include "../level.h"

int main(void) {
    harness_init("n1_room");
    dfs_init(DFS_DEFAULT_LOCATION);
    display_init(RESOLUTION_320x240, DEPTH_16_BPP, 3, GAMMA_NONE, FILTERS_RESAMPLE);
    rdpq_init();
    t3d_init((T3DInitParams){});

    const uint32_t t0 = (uint32_t)get_ticks_ms();
    level_t level;
    if (!level_load(&level, "rom:/level.bin"))
        harness_done("fail level");
    const int start = level_find_room(&level, "CANNY");
    if (start < 0)
        harness_done("fail room");
    const level_room_t *room = &level.rooms[start];
    debugf("MR64 level rooms=%d textures=%d load_ms=%lu\n", level.room_count,
           level.texture_count, (unsigned long)((uint32_t)get_ticks_ms() - t0));
    camera_t camera = {room->camera[0], room->camera[1], room->camera[2], room->camera[3],
                       room->camera[4]};
    debugf("MR64 camera %.3f %.3f %.3f %.4f %.4f valid=%d\n", camera.x, camera.y, camera.z,
           camera.yaw, camera.pitch, (int)room->camera[5]);

    T3DViewport viewport = t3d_viewport_create();
    const uint8_t ambient[4] = {255, 255, 255, 255};
    harness_dump_at(20);
    uint32_t last = (uint32_t)get_ticks_us();
    while (harness_frame_number() <= 20) {
        camera_apply(&viewport, &camera);
        surface_t *fb = display_get();
        rdpq_attach(fb, display_get_zbuf());
        t3d_frame_start();
        t3d_viewport_attach(&viewport);
        t3d_screen_clear_color(RGBA32(0, 0, 0, 255));
        t3d_screen_clear_depth();
        t3d_light_set_ambient(ambient);
        t3d_light_set_count(0);
        rdpq_mode_filter(FILTER_BILINEAR);
        for (int r = 0; r < level.room_count; ++r)
            level_draw_room(&level, r);
        rdpq_detach_wait();
        const uint32_t now = (uint32_t)get_ticks_us();
        if (harness_frame_number() >= 10)
            debugf("MR64 frame %lu us=%lu\n", (unsigned long)harness_frame_number(), (unsigned long)(now - last));
        last = now;
        harness_frame(fb);
        display_show(fb);
    }
    heap_stats_t heap;
    sys_get_heap_stats(&heap);
    debugf("MR64 heap used=%d total=%d\n", heap.used, heap.total);
    harness_done("ok");
}
