// Two independently packed walls meet at y=0. Exercise the production room
// blocks, segment binding and both matrix slots without game data.
#include <libdragon.h>
#include <t3d/t3d.h>
#include "../camera.h"
#include "../harness.h"
#include "../level.h"

typedef struct {
    level_batch_t header;
    T3DVertPacked vertices[2];
    uint8_t triangles[8];
} wall_t;

static int32_t word(const T3DMat4FP *m,int c,int r) {
    return (int32_t)((uint32_t)(uint16_t)m->m[c].i[r]<<16 | m->m[c].f[r]);
}
int main(void) {
    harness_init("joined room seams");
    display_init(RESOLUTION_320x240,DEPTH_16_BPP,3,GAMMA_NONE,FILTERS_RESAMPLE);
    rdpq_init();t3d_init((T3DInitParams){});
    wall_t *walls=malloc_uncached(2*sizeof *walls);
    level_room_t rooms[2]={{{0}},{{0}}};
    residency_entry_t entries[2]={{0}};
    rspq_block_t *blocks[2]={0};
    for (int r=0;r<2;++r) {
        rooms[r].scale=512;rooms[r].translation[1]=r ? -40 : 40;rooms[r].batch_count=1;
        walls[r]=(wall_t){.header={LEVEL_NO_TEXTURE,4,2,0},.triangles={0,1,2,0,2,3}};
        const int16_t bottom=r ? -24*512 : -40*512,top=r ? 40*512 : 24*512;
        const int16_t vertices[4][3]={{-4096,bottom,0},{4096,bottom,0},{4096,top,0},{-4096,top,0}};
        for (int i=0;i<4;++i) {
            int16_t *p=i&1 ? walls[r].vertices[i/2].posB : walls[r].vertices[i/2].posA;
            memcpy(p,vertices[i],sizeof vertices[i]);
            if (i&1) walls[r].vertices[i/2].rgbaB=0x50A0C8FF;
            else walls[r].vertices[i/2].rgbaA=0x50A0C8FF;
        }
        entries[r].data=(uint8_t *)&walls[r];entries[r].size=sizeof(wall_t);
    }
    level_t level={.world={.rooms=rooms,.room_count=2},.blocks=blocks,
        .room_stream={.cache={.entries=entries,.count=2}},
        .matrices=malloc_uncached(2*sizeof(T3DMat4FP))};
    T3DViewport viewport=t3d_viewport_create_buffered(3);
    unsigned failures=0;
    for (int sample=0;sample<24;++sample) {
        camera_mirror=sample>=12;level_set_mirror(&level);
        for (int room=0;room<2;++room) for (int c=0;c<4;++c) for (int r=0;r<4;++r) {
            const int32_t expected=c==3 ? (r==1 ? (room ? -40 : 40)*16*65536 : r==3 ? 65536 : 0)
                : c==r ? (c==0 && camera_mirror ? -2048 : 2048) : 0;
            assertf(word(&level.matrices[room],c,r)==expected,"inexact base room matrix");
        }
        const camera_t camera={.x=(sample%3-1)*.13f,.y=(sample%4-1)*.07f,
            .z=.71f+(sample%5)*.13f,.yaw=(sample%3-1)*.19f,.pitch=(sample%4-2)*.27f};
        camera_apply(&viewport,&camera,NULL);
        surface_t *fb=display_get();rdpq_attach(fb,display_get_zbuf());
        t3d_frame_start();t3d_viewport_attach(&viewport);
        level_begin_frame(&level,&viewport,(float[3]){camera.x,camera.y,camera.z});
        t3d_screen_clear_color(RGBA32(255,0,255,255));t3d_screen_clear_depth();
        t3d_light_set_ambient((uint8_t[4]){255,255,255,255});t3d_light_set_count(0);
        // A stale caller binding must never affect a cached room command.
        t3d_segment_set(2,&level.matrices[1]);
        for (int i=0;i<2;++i) {
            const int room=(sample+i)%2;
            entries[room].keep=sample%3!=0; // cached and transient direct paths
            level_draw_room(&level,room);
        }
        rdpq_detach_wait();
        unsigned holes=0;
        for (int y=16;y<224;++y) {
            const uint16_t *row=(const uint16_t *)((const uint8_t *)fb->buffer+y*fb->stride);
            for (int x=16;x<304;++x) holes+=row[x]==0xF83F;
        }
        debugf("MR64 room_seam sample=%d slot=%u mirror=%d cached=%d clear_pixels=%u\n",
            sample,level.matrix_slot,camera_mirror,entries[0].keep,holes);
        failures+=holes!=0;harness_dump_at(harness_frame_number());harness_frame(fb);display_show(fb);
    }
    debugf("MR64 room_seam cases=24 failures=%u\n",failures);
    harness_done(failures ? "fail joined room seams" : "ok joined room seams");
}
