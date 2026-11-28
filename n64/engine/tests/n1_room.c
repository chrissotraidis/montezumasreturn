// N1: draw the converted Temple from a camera and dump frames. With
// rom:/poses.bin (x y z yaw pitch per pose, from a reference trace) each pose
// is drawn mirrored and unmirrored; otherwise use the Temple or first authored room camera.
#include <libdragon.h>
#include <t3d/t3d.h>
#include "../camera.h"
#include "../harness.h"
#include "../level.h"
#include "../objects.h"

static objects_t objects;
static bool have_objects;

static void draw(level_t *level, T3DViewport *viewport, const camera_t *camera, bool dump) {
    const uint8_t ambient[4] = {255, 255, 255, 255};
    camera_apply(viewport,camera,NULL);
    if (have_objects) objects_begin_frame(&objects);
    surface_t *fb = display_get();
    rdpq_attach(fb, display_get_zbuf());
    t3d_frame_start();
    t3d_viewport_attach(viewport);
    level_begin_frame(level,viewport,(float[3]){camera->x,camera->y,camera->z});
    t3d_screen_clear_color(RGBA32(0, 0, 0, 255));
    t3d_screen_clear_depth();
    t3d_light_set_ambient(ambient);
    t3d_light_set_count(0);
    rdpq_mode_filter(FILTER_BILINEAR);
    for (int r = 0; r < level->world.room_count; ++r) {
        level_draw_room(level, r);
        if (have_objects) objects_draw_room(&objects, level, r);
    }
    rdpq_detach_wait();
    level_end_frame(level);
    if (dump) harness_dump_at(harness_frame_number());
    harness_frame(fb);
    display_show(fb);
}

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
    debugf("MR64 level rooms=%d textures=%d load_ms=%lu\n", level.world.room_count,
           level.world.texture_count, (unsigned long)((uint32_t)get_ticks_ms() - t0));
    have_objects = objects_load(&objects, &level.world, "rom:/objects.bin");
    debugf("MR64 objects models=%d instances=%d\n", have_objects ? objects.bodies->model_count : 0,
           have_objects ? objects.bodies->count : 0);
    T3DViewport viewport = t3d_viewport_create_buffered(3);
    int pose_size = 0;
    const float *poses = dfs_open("/poses.bin") >= 0 ? asset_load("rom:/poses.bin", &pose_size) : NULL;
    if (poses) {
        for (int i = 0; i < pose_size / 20; ++i) {
            const float *p = poses + 5 * i;
            const camera_t cam = {p[0], p[1], p[2], p[3], p[4]};
            for (int mirror = 1; mirror >= 0; --mirror) {
                camera_mirror = mirror;
                level_set_mirror(&level);
                for (int f = 0; f < 3; ++f) draw(&level, &viewport, &cam, f == 2);
                debugf("MR64 pose %d mirror=%d frame=%lu\n", i, mirror,
                       (unsigned long)harness_frame_number() - 1);
            }
        }
        harness_done("ok");
    }
    if (!level.world.room_count) harness_done("fail missing room camera");
    const int temple_start = world_find_room(&level.world, "CANNY");
    const level_room_t *room = &level.world.rooms[temple_start >= 0 ? temple_start : 0];
    debugf("MR64 viewer camera room=%.8s\n", room->name);
    const camera_t camera = {room->camera[0], room->camera[1], room->camera[2], room->camera[3],
                             room->camera[4]};
    uint32_t last = (uint32_t)get_ticks_us();
    for (int f = 0; f <= 20; ++f) {
        draw(&level, &viewport, &camera, f == 20);
        const uint32_t now = (uint32_t)get_ticks_us();
        if (f >= 10) debugf("MR64 frame %d us=%lu\n", f, (unsigned long)(now - last));
        last = now;
    }
    heap_stats_t heap;
    sys_get_heap_stats(&heap);
    debugf("MR64 heap used=%d total=%d\n", heap.used, heap.total);
    harness_done("ok");
}
