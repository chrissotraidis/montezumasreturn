// Privately supplied room geometry/textures through production batch lighting.
// Diagnostic cameras and point lights; not a retail gameplay scene.
#include "../level.h"
#include "../camera.h"
#include "../harness.h"
#include <math.h>
#include <string.h>
#ifdef MR64_SCENE_LIT
#include "../scene_lights.h"
#include "scene_light_frames_fixture.h"
#endif
static uint16_t half(const uint8_t *p){return (uint16_t)(p[0]<<8|p[1]);}
static float real(const uint8_t *p){uint32_t bits=(uint32_t)p[0]<<24|(uint32_t)p[1]<<16|p[2]<<8|p[3];float f;memcpy(&f,&bits,4);return f;}
static uint8_t *load(const char *name,int *size,const char *magic){
    uint8_t *data=asset_load(name,size);
    if(!data || *size<16 || memcmp(data,magic,8))harness_done("fail room component input");
    return data;
}
int main(void){
    harness_init("lit private room");dfs_init(DFS_DEFAULT_LOCATION);
    display_init(RESOLUTION_320x240,DEPTH_16_BPP,3,GAMMA_NONE,FILTERS_RESAMPLE);rdpq_init();t3d_init((T3DInitParams){});
    int size;uint8_t *raw=load("rom:/geometry.bin",&size,"MR64LG01");
    if(size<32 || half(raw+10) || half(raw+28) || half(raw+30))harness_done("fail room header");
    const unsigned count=half(raw+8);float scale=real(raw+12);
    if(!count || count>4096 || !isfinite(scale) || scale<=0)harness_done("fail room scale");
    xform_t world={{1/scale,0,0,0,1/scale,0,0,0,1/scale},{real(raw+16),real(raw+20),real(raw+24)}};
    for(int i=0;i<3;++i)if(!isfinite(world.t[i]))harness_done("fail room translation");
    int texture_size;uint8_t *texture_data=load("rom:/textures.bin",&texture_size,"MR64LT01");
    const unsigned textures=half(texture_data+8);
    if(!textures || textures>1024 || texture_size!=16+12*(int)textures)harness_done("fail room textures");
    for(int i=10;i<16;++i)if(texture_data[i])harness_done("fail room texture header");
    const uint8_t *p=raw+32,*end=raw+size;unsigned pairs=0;
    for(unsigned i=0;i<count;++i){
        if(end-p<8)harness_done("fail room truncated batch");
        const unsigned texture=half(p),vertices=half(p+2),triangles=half(p+4);
        unsigned bytes=(8+32*((vertices+1)/2)+3*triangles+7)&~7u;
        if(!vertices || vertices>70 || !triangles || half(p+6) || (texture!=0xffff && texture>=textures) || bytes>(unsigned)(end-p))harness_done("fail room invalid batch");
        pairs+=(vertices+1)/2;p+=bytes;
    }
    if(p!=end || pairs>8192)harness_done("fail room geometry extent");
    level_t level={0};level.world.texture_count=textures;level.world.textures=(level_texture_t *)(texture_data+16);
    level.sprites=calloc(textures,sizeof *level.sprites);level.sprite_sizes=calloc(textures,sizeof *level.sprite_sizes);
    level.sprite_used=calloc(textures,sizeof *level.sprite_used);level.sprite_keep=calloc(textures,sizeof *level.sprite_keep);
    if(!level.sprites || !level.sprite_sizes || !level.sprite_used || !level.sprite_keep)harness_done("fail room sprite allocation");
    int material_size;uint8_t *materials=asset_load("rom:/materials.bin",&material_size);
    if(!materials || !level_lighting_init(&level,materials,material_size,pairs))harness_done("fail room material dictionary");
    level_prefetch_batches(&level,raw+32,count);
    int pose_size;uint8_t *poses=load("rom:/cameras.bin",&pose_size,"MR64LC01");unsigned views=half(poses+8);
    if(!views || views>16 || pose_size!=16+36*(int)views)harness_done("fail room camera inputs");
    for(int i=10;i<16;++i)if(poses[i])harness_done("fail room camera header");
#ifdef MR64_SCENE_LIT
    int scene_size;uint8_t *scene_data=asset_load("rom:/lights.bin",&scene_size);scene_lights_t scene={0};
    if(!scene_data || scene_size<0 || !scene_lights_init(&scene,scene_data,(unsigned)scene_size,0,1))harness_done("fail room scene light table");
    int room_size;uint8_t *room_data=asset_load("rom:/scene-room.bin",&room_size);
    if(!room_data || room_size!=2 || half(room_data)>=scene.rooms)harness_done("fail scene room binding");
    const int light_room=(int)half(room_data);light_frame_fixture_t light_frames;
    if(!light_frame_fixture(&scene,&light_frames))harness_done("fail room body light binding");
#endif
    T3DMat4 matrix;for(int r=0;r<4;++r)for(int c=0;c<4;++c)matrix.m[c][r]=r==3 ? (c==3 ? 1:0) : RENDER_UNITS_PER_WORLD_UNIT*(c==3 ? world.t[r]:world.r[3*r+c]);
    T3DMat4FP *model=malloc_uncached(sizeof *model);t3d_mat4_to_fixed(model,&matrix);
    T3DViewport viewport=t3d_viewport_create_buffered(3);
    for(unsigned frame=0;frame<views;++frame){
        float values[9];for(int i=0;i<9;++i){values[i]=real(poses+16+36*frame+4*i);if(!isfinite(values[i]))harness_done("fail room nonfinite camera");}
        const camera_t camera={values[0],values[1],values[2],values[3],values[4]};
        unsigned light_count;const light_point_t *sources;
#ifdef MR64_SCENE_LIT
        light_point_t selected[LIGHT_MAX_RENDER];
        if(!scene_light_frames_visible(&light_frames.frames,frame==1 ? NULL : &light_room,frame==1 ? 0 : 1))harness_done("fail room light visibility");
        if(frame==3)for(unsigned i=0;i<scene.count;++i)
            if(scene.defs[i].home==light_room && !(scene.defs[i].flags&SCENE_LIGHT_TEMPLATE))
                if(!scene_lights_fraction(&scene,scene.defs[i].event,0,.016f))harness_done("fail scene fraction event");
        if(!scene_lights_tick(&scene,.016f) || !scene_lights_select(&scene,light_room,NULL,NULL,selected,&light_count))harness_done("fail scene room light update");
        sources=selected;debugf("MR64 scene room frame=%u selected=%u active=%u\n",frame,light_count,scene.order.count);
#else
        light_point_t point={.position={values[5],values[6],values[7]},.intensity=values[8]};sources=&point;light_count=1;
#endif
        camera_apply(&viewport,&camera,NULL);level_lighting_begin(&level);
        surface_t *fb=display_get();rdpq_attach(fb,display_get_zbuf());t3d_frame_start();t3d_viewport_attach(&viewport);rdpq_set_mode_standard();
        t3d_screen_clear_color(RGBA32(16,16,48,255));t3d_screen_clear_depth();t3d_matrix_push(model);
        if(!level_draw_lit_batches(&level,raw+32,count,&world,sources,light_count))harness_done("fail room lit draw");
        t3d_matrix_pop(1);rdpq_detach_wait();
        const uint16_t *pixels=CachedAddr(fb->buffer);data_cache_hit_invalidate((void *)pixels,fb->stride*fb->height);unsigned visible=0;
        const uint16_t background=(16>>3)<<11|(16>>3)<<6|(48>>3)<<1|1;
        for(int y=0;y<fb->height;++y)for(int x=0;x<fb->width;++x)visible+=pixels[y*(fb->stride/2)+x]!=background;
        debugf("MR64 room lit frame=%u visible=%u pairs=%u materials=%u textures=%u\n",frame,visible,level.light_used,level.light_material_count,textures);
        if(visible<1000)harness_done("fail room blank coverage");
        harness_dump_at(frame);harness_frame(fb);display_show(fb);
    }
    rspq_wait();harness_done("ok lit private room");
}
