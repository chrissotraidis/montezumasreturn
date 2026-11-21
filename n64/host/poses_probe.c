// Synthetic hierarchy: a turning actor, raised tool and two nested children.
#include "poses.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

static bool near(float a,float b) { return fabsf(a-b)<.0001f; }

static bool default_body_frame(void) {
    object_instance_t inst[2]={
        {.scale={2,2,2},.body_basis={0,-1,0,1,0,0,0,0,1},.body_offset={.5f,0,0}},
        {.scale={1,1,1},.body_basis={1,0,0,0,1,0,0,0,1}}
    };
    body_t list[2]={
        {.inst=&inst[0],.scale=2,.place={{2,0,0,0,2,0,0,0,2},{10,20,30}}},
        {.inst=&inst[1],.scale=2,.parent=&list[0],.place={{1,0,0,0,1,0,0,0,1},{1,0,0}}}
    };
    bodies_t scene={.list=list,.count=2};
    bodies_refresh(&scene);
    // Offset follows the scaled physical frame; child spacing remains unscaled.
    const xform_t *child=&list[1].now;
    bool good=near(child->t[0],11)&&near(child->t[1],21)&&near(child->t[2],30)&&
              near(child->r[1],-2)&&near(child->r[3],2);
    xform_t saved=*child;
    bodies_refresh(&scene);
    good&=!memcmp(&saved,child,sizeof saved);
    // Physical event/factory anchor stays independent of the geometry offset.
    good&=near(list[0].now.t[0],10)&&near(list[0].now.t[1],20);
    return good;
}

int main(void) {
    enum { NODE_OFFSET=16+24+3*288, SIZE=NODE_OFFSET+2*64 };
    _Alignas(8) uint8_t data[SIZE]={0};
    memcpy(data,"MR64OB06",8); data[9]=1; data[11]=3;
    object_model_t *m=(object_model_t *)(data+16);
    m->node_count=2; m->nodes=NODE_OFFSET;
    object_instance_t *inst=(object_instance_t *)(data+40);
    for (int i=0;i<3;++i) {
        inst[i].body_basis[0]=inst[i].body_basis[4]=inst[i].body_basis[8]=1;
        for (int k=0;k<3;++k) inst[i].scale[k]=i==0 ? 2 : i==1 ? .15f : 1;
    }
    inst[1].flags=(1u<<16)|(2u<<2); // root's node 1
    inst[1].position[0]=1;
    inst[2].flags=2u<<16; // child of the attachment, no further bone
    inst[2].position[1]=2;
    object_node_t *nodes=(object_node_t *)(data+NODE_OFFSET);
    for (int i=0;i<2;++i) {
        nodes[i].parent=(int16_t)(i-1); nodes[i].scale=1;
        nodes[i].rotation[0]=nodes[i].rotation[4]=nodes[i].rotation[8]=1;
    }
    nodes[1].translation[1]=3;
    bodies_t bodies={0};
    if (!bodies_init(&bodies,data,SIZE,1)) return 1;
    actor_def_t def={.event=0};
    actor_t actor={.def=&def,.p={10,0,0},.yaw=1.57079632679f,.alive=true};
    actors_t actors={.list=&actor,.count=1};
    event_object_t object={.instance=0};
    events_t events={.objects=&object,.object_count=1};
    animations_t animations={0}; poses_t poses;
    poses_bind(&poses,&bodies,&actors,&events,&animations);
    const float *a=bodies.list[1].now.t,*b=bodies.list[2].now.t;
    bool good=default_body_frame()&&near(a[0],10)&&near(a[1],6)&&near(a[2],-1)&&near(b[1],8);
    actor.p[0]=15;
    const int seen[1]={0};
    poses_step(&poses,0,seen,1);
    good&=near(a[0],15)&&near(a[1],6)&&near(a[2],-1)&&near(b[0],15)&&near(b[1],8);
    // The skin rotates/offsets geometry and its bones, while the physical
    // object origin remains at the actor's position (factory/event anchor).
    const float turn[9]={0,0,1,0,1,0,-1,0,0};
    memcpy(inst[0].body_basis,turn,sizeof turn);
    inst[0].body_offset[1]=.25f;
    poses_step(&poses,0,seen,1);
    good&=near(bodies.list[0].now.t[0],15)&&near(bodies.list[0].now.t[1],0)&&
          near(a[0],14)&&near(a[1],6.5f)&&near(a[2],0)&&near(b[1],8.5f);
    xform_t saved[3];
    for (int i=0;i<3;++i) saved[i]=bodies.list[i].now;
    poses_step(&poses,.25f,NULL,0);
    for (int i=0;i<3;++i)
        good&=!bodies.list[i].pose_active && memcmp(&saved[i],&bodies.list[i].now,sizeof(xform_t))==0;
    // Complete a root that changed while crossing the last visible portal.
    actor.p[0]=20;
    poses_step(&poses,0,NULL,0);
    good&=near(a[0],19)&&bodies.list[1].pose_active;
    for (int i=0;i<3;++i) saved[i]=bodies.list[i].now;
    bodies_refresh(&bodies);
    for (int i=0;i<3;++i) good&=memcmp(&saved[i],&bodies.list[i].now,sizeof(xform_t))==0;
    // Geometry pulses about each part origin; joint/child frames remain unchanged.
    def.depth_start=2; def.depth_target=-2; def.depth_period=1;
    actor.alive=false; actor.death_elapsed=.5f;
    nodes[0].depth=0; nodes[1].depth=1;
    xform_t original[2],draw[2]; poses_nodes(&poses,0,original); poses_draw_nodes(&poses,0,draw);
    good&=near(poses_render_scale(&actor,&nodes[0]),1) && near(poses_render_scale(&actor,&nodes[1]),1.8f);
    for (int n=0;n<2;++n) {
        const float scale=n ? 1.8f : 1;
        for (int k=0;k<3;++k) good&=near(draw[n].t[k],original[n].t[k]);
        for (int k=0;k<9;++k) good&=near(draw[n].r[k],original[n].r[k]*scale);
    }
    for (int i=0;i<3;++i) good&=memcmp(&saved[i],&bodies.list[i].now,sizeof(xform_t))==0;
    printf("{\"passed\":%s,\"moving\":%d}\n",good ? "true" : "false",bodies.moving_count);
    return good ? 0 : 1;
}
