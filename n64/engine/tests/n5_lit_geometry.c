// Actual production batch shading, material decoding and fenced vertex pool.
// Synthetic tiled plane; no retail geometry or assets.
#include "../level.h"
#include "../camera.h"
#include "../harness.h"
#include <string.h>
#include <math.h>
typedef struct {
    level_batch_t header;
    T3DVertPacked vertices[13]; // 25 vertices, duplicated padding vertex
    uint8_t triangles[96];
} tile_t;
_Static_assert(sizeof(tile_t)%8==0,"aligned synthetic batch");
static void real(uint8_t *p,float value) {
    uint32_t bits;memcpy(&bits,&value,4);for(int i=0;i<4;++i)p[i]=(uint8_t)(bits>>(24-8*i));
}
int main(void) {
    harness_init("lit geometry buffers");
    display_init(RESOLUTION_320x240,DEPTH_16_BPP,3,GAMMA_NONE,FILTERS_RESAMPLE);
    rdpq_init();t3d_init((T3DInitParams){});
    uint8_t dictionary[80]={0};memcpy(dictionary,"MR64LM01",8);dictionary[9]=2;
    real(dictionary+16+8,1);for(int k=0;k<3;++k)real(dictionary+16+12+4*k,1);
    real(dictionary+16+24,.1f);real(dictionary+16+28,.05f);
    memcpy(dictionary+48,dictionary+16,32); // same material at a nonzero packed index
    level_t level={0};
    if(level_lighting_init(&level,dictionary,sizeof dictionary-1,64) || level.light_materials)
        harness_done("fail material size rejection");
    dictionary[10]=1;
    if(level_lighting_init(&level,dictionary,sizeof dictionary,64) || level.light_materials)
        harness_done("fail material reserved-field rejection");
    dictionary[10]=0;
    if(!level_lighting_init(&level,dictionary,sizeof dictionary,64))harness_done("fail lighting material init");
    tile_t *tiles=malloc_uncached(4*sizeof *tiles);memset(tiles,0,4*sizeof *tiles);
    for(int tile=0;tile<4;++tile) {
        tile_t *t=&tiles[tile];t->header=(level_batch_t){LEVEL_NO_TEXTURE,25,32,0};
        for(int y=0;y<5;++y)for(int x=0;x<5;++x) {
            const int i=5*y+x;int16_t *p=i&1 ? t->vertices[i/2].posB : t->vertices[i/2].posA;
            p[0]=(int16_t)((x+4*(tile&1)-4)*128);p[1]=(int16_t)((y+4*(tile>>1)-4)*128);
            if(i&1) { t->vertices[i/2].rgbaB=0x60c0ffff;t->vertices[i/2].normB=1; }
            else t->vertices[i/2].rgbaA=0x60c0ffff;
        }
        t->vertices[12].posB[0]=t->vertices[12].posA[0];t->vertices[12].posB[1]=t->vertices[12].posA[1];
        t->vertices[12].rgbaB=t->vertices[12].rgbaA;
        int triangle=0;
        for(int y=0;y<4;++y)for(int x=0;x<4;++x) {
            const uint8_t a=(uint8_t)(5*y+x),indices[6]={a,(uint8_t)(a+1),(uint8_t)(a+6),a,(uint8_t)(a+6),(uint8_t)(a+5)};
            memcpy(t->triangles+triangle,indices,6);triangle+=6;
        }
    }
    static tile_t saved[4],saved_unlit[4];memcpy(saved,tiles,sizeof saved);
    tile_t *unlit=malloc_uncached(sizeof saved);memcpy(unlit,tiles,sizeof saved);
    for(int tile=0;tile<4;++tile)for(int i=0;i<25;++i) {
        if(i&1)unlit[tile].vertices[i/2].normB=0xffff;else unlit[tile].vertices[i/2].normA=0xffff;
    }
    memcpy(saved_unlit,unlit,sizeof saved_unlit);
    T3DViewport viewport=t3d_viewport_create_buffered(3);T3DMat4FP *model=malloc_uncached(22*sizeof *model);
    const camera_t camera={3,4,17,0,0};
    const light_flicker_def_t flicker={.low=.05f,.high=1,.speed_low=-1,.speed_high=1,.minor_low=-.1f,.minor_high=.1f};
    light_flicker_t flicker_state={1,0},saved_flicker={0};uint32_t flicker_rng=1,saved_rng=0;
    for(int frame=0;frame<22;++frame) {
        xform_t world={{1.0f/128,0,0,0,1.0f/128,0,0,0,1.0f/128},{3,4,5}};
        if(frame==12)world.r[2]=.5f/128; // inverse-transpose test: plane remains unchanged
        if(frame==13)world.r[0]*=-1;
        T3DMat4 matrix;
        for(int row=0;row<4;++row)for(int col=0;col<4;++col)
            matrix.m[col][row]=row==3 ? (col==3 ? 1 : 0) :
                RENDER_UNITS_PER_WORLD_UNIT*(col==3 ? world.t[row] : world.r[3*row+col]);
        // Each model matrix remains immutable for the entire run. RDP capture
        // completion alone is not a substitute for fencing RSP matrix users.
        t3d_mat4_to_fixed(&model[frame],&matrix);
        camera_apply(&viewport,&camera,NULL);t3d_state_set_cull_invert(frame==13);
        level_lighting_begin(&level);
        light_point_t point={.position={3,4,9},.intensity=100};
        if(frame==0)point.position[0]-=3;
        if(frame==2)point.position[0]+=3;
        if(frame>=3 && frame<=10)point.position[0]+=(frame&1 ? -3 : 3);
        if(frame==16) { point.kind=LIGHT_PLANAR_FILL;point.direction[2]=1; }
        if(frame==17) { point.kind=LIGHT_INFINITE_DIRECTIONAL;point.direction[2]=-1;point.intensity=10; }
        if(frame==18) { point.kind=LIGHT_PLANAR;point.direction[2]=1; }
        if(frame>=19) {
            if(frame==21) { flicker_state=saved_flicker;flicker_rng=saved_rng; }
            float value=0;const unsigned steps=frame==19 ? 1 : 64;
            for(unsigned i=0;i<steps;++i)
                if(!lights_flicker_step(&flicker,&flicker_state,&flicker_rng,.016f,&value))harness_done("fail flicker intensity");
            if(frame==19) { saved_flicker=flicker_state;saved_rng=flicker_rng; }
            point.intensity=20*fmaxf(.1f,value);
        }
        const tile_t *geometry=frame==14 ? unlit : tiles;
        const light_point_t default_light={0};
        const light_candidate_t candidate={.light=point,.home=0,.active=frame!=15};
        light_point_t selected[LIGHT_MAX_RENDER];unsigned light_count=0;
        if(!lights_select(&default_light,&candidate,1,0,selected,&light_count))harness_done("fail room light selection");
        surface_t *fb=display_get();rdpq_attach(fb,display_get_zbuf());
        t3d_frame_start();t3d_viewport_attach(&viewport);rdpq_set_mode_standard();
        t3d_screen_clear_color(RGBA32(16,16,48,255));t3d_screen_clear_depth();
        t3d_matrix_push(&model[frame]);
        if(frame==0) {
            tiles[0].vertices[0].normA=2; // dictionary has only entries zero and one
            if(level_draw_lit_batches(&level,(const uint8_t *)geometry,4,&world,selected,light_count) || level.light_used)
                harness_done("fail material index rejection");
            tiles[0].vertices[0].normA=0;
        }
        if(!level_draw_lit_batches(&level,(const uint8_t *)geometry,4,&world,selected,light_count))harness_done("fail lit batch");
        t3d_matrix_pop(1);
        if(memcmp(saved,tiles,sizeof saved) || memcmp(saved_unlit,unlit,sizeof saved_unlit))
            harness_done("fail immutable source vertices");
        if(level.light_used!=52 || level.light_peak!=52)harness_done("fail lighting pool accounting");
        // The draw consumes 52 of 64 pairs: another identical draw must fail
        // before submitting commands or overwriting an occupied allocation.
        if(level_draw_lit_batches(&level,(const uint8_t *)geometry,4,&world,selected,light_count) || level.light_used!=52)
            harness_done("fail lighting pool overflow rejection");
        if(frame<3 || frame>=11) {
            rdpq_detach_wait();
            const uint16_t *pixels=CachedAddr(fb->buffer);data_cache_hit_invalidate((void *)pixels,fb->stride*fb->height);
            unsigned visible=0;
            for(int y=0;y<fb->height;++y)for(int x=0;x<fb->width;++x)
                visible+=pixels[y*(fb->stride/2)+x]!=pixels[0];
            debugf("MR64 lit view frame=%d visible=%u\n",frame,visible);
            if(visible<10000 || visible>13000)harness_done("fail lit surface coverage");
            harness_dump_at((uint32_t)frame);harness_frame(fb);display_show(fb);
        } else { rdpq_detach_show();harness_frame(NULL); }
    }
    rspq_wait();debugf("MR64 lighting pool pairs=%u peak=%u bytes=%lu\n",level.light_capacity,level.light_peak,
                       (unsigned long)(2*level.light_capacity*sizeof(T3DVertPacked)));
    harness_done("ok lit geometry buffers");
}
