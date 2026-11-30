// Asset-free camera-facing geometry: same production pose/camera functions.
#include "../particles.h"
#include "../camera.h"
#include "../harness.h"
#include <math.h>
void actors_passive_step_cached(actor_t *a,const world_t *w,float dt,scene_empty_region_t *cache){(void)a;(void)w;(void)dt;(void)cache;}
void actors_strike_movable(actor_t *a,const player_t *p){(void)a;(void)p;}
int world_locate(const world_t *w,int room,const float p[3]){(void)w;(void)p;return room;}
int main(void) {
    harness_init("sprite camera view");
    display_init(RESOLUTION_320x240,DEPTH_16_BPP,3,GAMMA_NONE,FILTERS_RESAMPLE);
    rdpq_init();t3d_init((T3DInitParams){});
    T3DViewport viewport=t3d_viewport_create();
    T3DVertPacked *verts=malloc_uncached(2*sizeof *verts);
    verts[0]=(T3DVertPacked){.posA={-2,-2,0},.rgbaA=0xff2020ff,.posB={2,-2,0},.rgbaB=0x20ff20ff};
    verts[1]=(T3DVertPacked){.posA={2,2,0},.rgbaA=0x2020ffff,.posB={-2,2,0},.rgbaB=0xffff20ff};
    T3DMat4FP *model=malloc_uncached(sizeof *model);
    const float poses[3][2]={{0,0},{1.1f,.7f},{-2,-1}};
    particle_t p={.body={.p={3,4,5},.yaw=2,.pitch=1},.scale={1,1,1}};
    for(int shot=0;shot<3;++shot) {
        camera_t camera={.yaw=poses[shot][0],.pitch=poses[shot][1]};
        camera.x=p.body.p[0]-10*sinf(camera.yaw)*cosf(camera.pitch);
        camera.y=p.body.p[1]-10*sinf(camera.pitch);
        camera.z=p.body.p[2]+10*cosf(camera.yaw)*cosf(camera.pitch);
        float forward[3];camera_apply(&viewport,&camera,forward);xform_t frame;
        sprite_axes_t axes; sprite_set_axes(&axes,forward);
        if(!particles_sprite_frame_with_axes(&p,&axes,&frame))harness_done("fail sprite frame");
        T3DMat4 matrix;
        for(int row=0;row<4;++row)for(int col=0;col<4;++col)
            matrix.m[col][row]=row==3 ? (col==3 ? 1 : 0) :
                RENDER_UNITS_PER_WORLD_UNIT*(col==3 ? frame.t[row] : frame.r[3*row+col]);
        t3d_mat4_to_fixed(model,&matrix);
        surface_t *fb=display_get();rdpq_attach(fb,display_get_zbuf());
        t3d_frame_start();t3d_viewport_attach(&viewport);
        rdpq_set_mode_standard();rdpq_mode_combiner(RDPQ_COMBINER_SHADE);
        t3d_screen_clear_color(RGBA32(16,16,48,255));t3d_screen_clear_depth();
        t3d_state_set_drawflags(T3D_FLAG_SHADED|T3D_FLAG_DEPTH|T3D_FLAG_CULL_BACK);
        t3d_matrix_push(model);t3d_vert_load(verts,0,4);t3d_matrix_pop(1);
        t3d_tri_draw(0,1,2);t3d_tri_draw(0,2,3);t3d_tri_sync();
        rdpq_detach_wait();harness_dump_at((uint32_t)shot);harness_frame(fb);display_show(fb);
    }
    harness_done("ok sprite camera view");
}
