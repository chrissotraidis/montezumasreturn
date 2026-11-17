// N0: one Tiny3D triangle, dumped on frame 30, then the run ends.
#include <libdragon.h>
#include <t3d/t3d.h>
#include "../harness.h"

int main(void) {
    harness_init("n0_triangle");
    display_init(RESOLUTION_320x240, DEPTH_16_BPP, 3, GAMMA_NONE, FILTERS_RESAMPLE);
    rdpq_init();
    t3d_init((T3DInitParams){});
    harness_dump_at(30);

    T3DVertPacked *verts = malloc_uncached(sizeof(T3DVertPacked) * 2);
    const uint16_t norm = t3d_vert_pack_normal(&(fm_vec3_t){{0, 0, 1}});
    verts[0] = (T3DVertPacked){
        .posA = {-16, -14, 0}, .rgbaA = 0xFF2020FF, .normA = norm,
        .posB = {16, -14, 0}, .rgbaB = 0x20FF20FF, .normB = norm,
    };
    verts[1] = (T3DVertPacked){
        .posA = {0, 16, 0}, .rgbaA = 0x2020FFFF, .normA = norm,
        .posB = {0, 16, 0}, .rgbaB = 0x2020FFFF, .normB = norm,
    };
    T3DMat4FP *model = malloc_uncached(sizeof(T3DMat4FP));
    t3d_mat4fp_from_srt_euler(model, (float[3]){0.5f, 0.5f, 0.5f}, (float[3]){0, 0, 0},
                              (float[3]){0, 0, 0});
    T3DViewport viewport = t3d_viewport_create();
    const uint8_t ambient[4] = {255, 255, 255, 255};

    while (harness_frame_number() <= 30) {
        t3d_viewport_set_projection(&viewport, T3D_DEG_TO_RAD(70.0f), 5.0f, 100.0f);
        t3d_viewport_look_at(&viewport, &(fm_vec3_t){{0, 0, -20}}, &(fm_vec3_t){{0, 0, 0}},
                             &(fm_vec3_t){{0, 1, 0}});
        surface_t *fb = display_get();
        rdpq_attach(fb, display_get_zbuf());
        t3d_frame_start();
        t3d_viewport_attach(&viewport);
        rdpq_mode_combiner(RDPQ_COMBINER_SHADE);
        t3d_screen_clear_color(RGBA32(16, 16, 48, 255));
        t3d_screen_clear_depth();
        t3d_light_set_ambient(ambient);
        t3d_light_set_count(0);
        t3d_state_set_drawflags(T3D_FLAG_SHADED | T3D_FLAG_DEPTH);
        t3d_matrix_push(model);
        t3d_vert_load(verts, 0, 3);
        t3d_matrix_pop(1);
        t3d_tri_draw(0, 1, 2);
        t3d_tri_sync();
        rdpq_detach_wait();
        harness_frame(fb);
        display_show(fb);
    }
    harness_done("ok");
}
