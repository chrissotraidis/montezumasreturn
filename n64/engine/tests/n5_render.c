// Synthetic enclosed room: every central ray must hit a wall, including
// when tall packed triangles cross the camera plane. No retail assets.
#include <libdragon.h>
#include <math.h>
#include <t3d/t3d.h>
#include "../camera.h"
#include "../harness.h"
#include "../level.h"

typedef struct {
    level_batch_t header;
    T3DVertPacked vertices[4];
    uint8_t triangles[36];
} box_t;

int main(void) {
    harness_init("packed-room clipping");
    display_init(RESOLUTION_320x240, DEPTH_16_BPP, 3, GAMMA_NONE, FILTERS_RESAMPLE);
    rdpq_init();
    t3d_init((T3DInitParams){});
    box_t *box=malloc_uncached(sizeof *box);
    *box=(box_t){.header={LEVEL_NO_TEXTURE,8,12,0},.triangles={
        0,1,2, 0,2,3, 4,6,5, 4,7,6,
        0,4,5, 0,5,1, 3,2,6, 3,6,7,
        0,3,7, 0,7,4, 1,5,6, 1,6,2}};
    const int16_t corners[8][3]={
        {-5120,-28672,-9216},{5120,-28672,-9216},
        {5120,28672,-9216},{-5120,28672,-9216},
        {-5120,-28672,9216},{5120,-28672,9216},
        {5120,28672,9216},{-5120,28672,9216}};
    for (int i=0;i<8;++i) {
        int16_t *p=i&1 ? box->vertices[i/2].posB : box->vertices[i/2].posA;
        memcpy(p,corners[i],sizeof corners[i]);
        if (i&1) box->vertices[i/2].rgbaB=0x50A0C8FF;
        else box->vertices[i/2].rgbaA=0x50A0C8FF;
    }
    level_room_t room={.translation={-16,103,222},.scale=512};
    level_t level={.world={.rooms=&room,.room_count=1},
                   .matrices=malloc_uncached(sizeof(T3DMat4FP))};
    level_set_mirror(&level);
    T3DViewport viewport=t3d_viewport_create_buffered(3);
    // The last two views approach within 0.18 world units of a wall. A larger
    // near plane must not be substituted for fixing the coordinate precision.
    const camera_t cameras[]={
        {-16,75,222,0,-1.5697f},{-16,95,222,0,-1.5697f},
        {-16,75,222,.7f,-1.2f},{-16,75,222,-.7f,-.7f},
        {-16,75,222,0,1.5697f},{-16,75,222,1.4f,.8f},
        {-6.18f,75,222,1.5707963f,0},{-25.82f,75,222,-1.5707963f,0}};
    unsigned failures=0;
    for (unsigned i=0;i<sizeof cameras/sizeof *cameras;++i) {
        if (i>=6) {
            // Leave only the nearby wall. A farther wall must not conceal a
            // near-clip regression by filling the same screen pixels.
            static const uint8_t side[2][6]={{1,5,6,1,6,2},{0,3,7,0,7,4}};
            box->header.triangle_count=2;
            memcpy(box->triangles,side[i-6],6);
        }
        camera_apply(&viewport,&cameras[i],NULL);
        // Recover the actual depth range from the projection, independently
        // of the constants used to construct it. Coverage alone can conceal
        // a changed near plane when the RDP clamps negative depth.
        const float a=viewport.matProj.m[2][2],b=viewport.matProj.m[3][2];
        const float near_world=b/(a-1)/RENDER_UNITS_PER_WORLD_UNIT;
        const float far_world=b/(a+1)/RENDER_UNITS_PER_WORLD_UNIT;
        const bool range_ok=fabsf(near_world-.1f)<.00001f && fabsf(far_world-1000)<1;
        debugf("MR64 render range case=%u near_world=%.6f far_world=%.3f valid=%d\n",
               i,near_world,far_world,range_ok);
        failures+=!range_ok;
        surface_t *fb=display_get();
        rdpq_attach(fb,display_get_zbuf());
        t3d_frame_start();
        t3d_viewport_attach(&viewport);
        t3d_screen_clear_color(RGBA32(255,0,255,255));
        t3d_screen_clear_depth();
        t3d_light_set_ambient((uint8_t[4]){255,255,255,255});
        t3d_light_set_count(0);
        t3d_matrix_push(level.matrices);
        level_draw_batches(&level,(const uint8_t *)box,1);
        t3d_matrix_pop(1);
        rdpq_detach_wait();
        unsigned holes=0;
        for (int y=16;y<224;++y) {
            const uint16_t *row=(const uint16_t *)((const uint8_t *)fb->buffer+y*fb->stride);
            for (int x=16;x<304;++x) holes+=row[x]==0xF83F;
        }
        debugf("MR64 render case=%u clear_pixels=%u sampled_pixels=59904\n",i,holes);
        failures+=holes!=0;
        harness_dump_at(harness_frame_number());
        harness_frame(fb);
        display_show(fb);
    }
    // A nearer, back-facing red quad must not cover the farther front-facing
    // green quad. Coverage alone would accept that incorrect opaque cover.
    *box=(box_t){.header={LEVEL_NO_TEXTURE,8,4,0},.triangles={0,1,2,0,2,3,4,6,5,4,7,6}};
    for (int i=0;i<8;++i) {
        static const int16_t xy[4][2]={{-1536,-1536},{1536,-1536},{1536,1536},{-1536,1536}};
        int16_t *p=i&1 ? box->vertices[i/2].posB : box->vertices[i/2].posA;
        p[0]=xy[i%4][0];p[1]=xy[i%4][1];p[2]=i<4 ? -2048 : -1024;
        const uint32_t color=i<4 ? 0x40c040ff : 0xc04040ff;
        if (i&1) box->vertices[i/2].rgbaB=color;
        else box->vertices[i/2].rgbaA=color;
    }
    for (int mirror=0;mirror<2;++mirror) {
        camera_mirror=mirror;level_set_mirror(&level);
        camera_apply(&viewport,&(camera_t){-16,103,222,0,0},NULL);
        surface_t *fb=display_get();rdpq_attach(fb,display_get_zbuf());
        t3d_frame_start();t3d_viewport_attach(&viewport);
        t3d_screen_clear_color(RGBA32(255,0,255,255));t3d_screen_clear_depth();
        t3d_light_set_ambient((uint8_t[4]){255,255,255,255});t3d_light_set_count(0);
        t3d_matrix_push(level.matrices);level_draw_batches(&level,(const uint8_t *)box,1);t3d_matrix_pop(1);
        rdpq_detach_wait();
        unsigned front=0;
        for (int y=88;y<152;++y) {
            const uint16_t *row=(const uint16_t *)((const uint8_t *)fb->buffer+y*fb->stride);
            for (int x=128;x<192;++x) {
                const uint16_t v=row[x];
                front+=((v>>6)&31)>20 && ((v>>11)&31)<12 && ((v>>1)&31)<12;
            }
        }
        debugf("MR64 backface mirror=%d front_pixels=%u sampled_pixels=4096\n",mirror,front);
        failures+=front!=4096;
        harness_dump_at(harness_frame_number());harness_frame(fb);display_show(fb);
    }
    debugf("MR64 render cases=8 backface_cases=2 failures=%u units=%.0f\n",failures,RENDER_UNITS_PER_WORLD_UNIT);
    harness_done(failures ? "fail packed-room clipping" : "ok packed-room clipping");
}
