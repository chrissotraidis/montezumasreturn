// Synthetic shared-model draw test: direct reference versus resident and warm-texture commands.
#include <libdragon.h>
#include <t3d/t3d.h>
#include <math.h>
#include <stddef.h>
#include "../objects.h"
#include "../camera.h"
#include "../harness.h"

enum { NODES=3, CASES=6, PIXELS=320*240 };
typedef struct {
    level_batch_t header;
    T3DVertPacked vertices[2];
    uint8_t triangles[6],pad[2];
} quad_t;
typedef struct { object_node_t nodes[NODES]; quad_t quads[NODES]; } blob_t;
static blob_t blob;
static bool read_blob(void *ctx,uint32_t offset,void *data,uint32_t size) {
    (void)ctx;
    if (offset>sizeof blob || size>sizeof blob-offset) return false;
    memcpy(data,(uint8_t *)&blob+offset,size);
    data_cache_hit_writeback(data,(size+15)&~15u);return true;
}
static void identity(float r[9]) {
    memset(r,0,9*sizeof(float));r[0]=r[4]=r[8]=1;
}
static void root_pose(body_t *body,int instance,int sample) {
    identity(body->now.r);
    if (instance) {
        const float angle=.17f*sample,c=cosf(angle),s=sinf(angle);
        body->now.r[0]=body->now.r[8]=c;
        body->now.r[2]=s;body->now.r[6]=-s;
    }
    body->now.t[0]=instance ? 3.f : -3.f;
    body->now.t[1]=instance ? .2f*sample : 0;
    body->now.t[2]=-12;
}
static void check_room_draw_order(void) {
    object_instance_t instances[4]={{.room=0},{.room=1},{.room=0},{.room=0,.model=1}};
    body_t list[4]={0};
    for (int i=0;i<4;++i) list[i].inst=&instances[i];
    bodies_t bodies={.count=4,.list=list};
    actor_t actor={.room=0};
    actors_t actors={.list=&actor,.count=1};
    int next[4];
    int16_t owners[]={-1,0,-1,-1},actor_rooms[]={-1};
    bool drawable[]={true,false};
    objects_t objects={.bodies=&bodies,.actors=&actors,.actor_of=owners,
                       .draw_next=next,.draw_actor_rooms=actor_rooms,.drawable_models=drawable};
    objects_begin_frame(&objects);
    assertf(objects.draw_first[0]==0 && next[0]==1 && next[1]==2 && next[2]==-1 &&
            objects.draw_first[1]==-1,"initial order with actor and empty model");
    actor.room=1;
    objects_begin_frame(&objects);
    assertf(objects.draw_first[0]==0 && next[0]==2 && next[2]==-1 &&
            objects.draw_first[1]==1 && next[1]==-1,"actor moved between rooms");
    actor.room=-1;
    objects_begin_frame(&objects);
    assertf(objects.draw_first[1]==-1 && next[0]==2,"actor left both rooms");
}

int main(void) {
    harness_init("shared model node matrices");
    check_room_draw_order();
    display_init(RESOLUTION_320x240,DEPTH_16_BPP,3,GAMMA_NONE,FILTERS_RESAMPLE);
    rdpq_init();t3d_init((T3DInitParams){});
    const uint32_t colors[NODES]={0xe05030ff,0x50d060ff,0x5080e0ff};
    for (int n=0;n<NODES;++n) {
        object_node_t *node=&blob.nodes[n];identity(node->rotation);
        node->parent=n-1;node->depth=255;node->scale=32;node->batch_count=1;
        node->translation[0]=n==1 ? .6f : n==2 ? -.8f : 0;
        node->translation[1]=n ? 1.6f : -1.6f;
        node->batches=offsetof(blob_t,quads)+n*sizeof(quad_t);
        quad_t *q=&blob.quads[n];
        q->header=(level_batch_t){LEVEL_NO_TEXTURE,4,2,0};
        const int16_t vertices[4][3]={{-32,-24,0},{32,-24,0},{32,24,0},{-32,24,0}};
        for (int v=0;v<4;++v) {
            int16_t *pos=v&1 ? q->vertices[v/2].posB : q->vertices[v/2].posA;
            memcpy(pos,vertices[v],sizeof vertices[v]);
            if (v&1) q->vertices[v/2].rgbaB=colors[n];
            else q->vertices[v/2].rgbaA=colors[n];
        }
        memcpy(q->triangles,(uint8_t[]){0,1,2,0,2,3},6);
    }
    object_model_t model={.node_count=NODES};
    object_instance_t instances[2]={0};body_t bodies_list[2]={0};
    bodies_t bodies={.data=(uint8_t *)&blob,.models=&model,.model_count=1,.count=2,.list=bodies_list};
    objects_t objects={.bodies=&bodies,.depth_actor=-1};
    objects.matrices=calloc(2,sizeof *objects.matrices);
    objects.blocks=calloc(2,sizeof *objects.blocks);
    objects.geometry_blocks=calloc(1,sizeof *objects.geometry_blocks);
    for (int i=0;i<2;++i) {
        identity(instances[i].body_basis);
        bodies_list[i]=(body_t){.inst=&instances[i],.moving=true,.enabled=true,.radius=4,.scale=1};
        objects.matrices[i]=malloc_uncached(2*NODES*sizeof(T3DMat4FP));
    }
    assertf(residency_init(&objects.model_stream.cache,1,4096,true,NULL,read_blob),"cache init");
    objects.model_stream.cache.entries[0].size=sizeof blob;
    level_t level={0};
    T3DViewport viewport=t3d_viewport_create_buffered(3);
    uint16_t *reference=malloc(CASES*PIXELS*sizeof(uint16_t));
    if (!reference) harness_done("fail reference allocation");
    unsigned failures=0;
    for (int cached=0;cached<3;++cached) {
        objects_invalidate(&objects);
        objects.model_stream.cache.entries[0].keep=cached==1;
        level.textures_prewarmed=cached==2;
        for (int sample=0;sample<CASES;++sample) {
            for (int i=0;i<2;++i) {
                root_pose(&bodies_list[i],i,sample);
                bodies_list[i].moving=!(cached && i==0 && sample>=2);
            }
            camera_apply(&viewport,&(camera_t){0,0,0,0,0},NULL);
            objects_begin_frame(&objects);
            objects_set_view(&objects,(float[]){0,0,0},(float[]){0,0,-1});
            surface_t *fb=display_get();rdpq_attach(fb,display_get_zbuf());
            t3d_frame_start();t3d_viewport_attach(&viewport);
            t3d_screen_clear_color(RGBA32(16,16,16,255));t3d_screen_clear_depth();
            t3d_light_set_ambient((uint8_t[]){255,255,255,255});t3d_light_set_count(0);
            // A shared block must replace this deliberately wrong instance base.
            t3d_segment_set(1,objects.matrices[0]+objects.frame*NODES);
            objects_draw_room(&objects,&level,0);
            objects_end_frame(&objects);rdpq_detach_wait();
            uint16_t *pixels=fb->buffer,*saved=reference+sample*PIXELS;
            unsigned differences=0,filled=0;
            const uint16_t clear=graphics_make_color(16,16,16,255);
            for (int p=0;p<PIXELS;++p) {
                filled+=pixels[p]!=clear;
                if (cached) differences+=pixels[p]!=saved[p];else saved[p]=pixels[p];
            }
            const bool recorded=!cached || objects.geometry_blocks[0]!=NULL;
            const bool ok=filled>500 && !differences && recorded;
            failures+=!ok;
            debugf("MR64 model_block cached=%d sample=%d filled=%u differences=%u ok=%d\n",cached,sample,filled,differences,ok);
            if (cached && (sample==0 || sample==CASES-1)) harness_dump_saved(fb,harness_frame_number());
            harness_frame(NULL);display_show(fb);
        }
    }
    harness_done(failures ? "fail shared model matrices" : "ok shared model matrices");
}
