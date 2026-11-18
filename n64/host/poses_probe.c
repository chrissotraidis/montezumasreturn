// Synthetic hierarchy: a turning actor, raised tool and two nested children.
#include "poses.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

static bool near(float a,float b) { return fabsf(a-b)<.0001f; }

int main(void) {
    enum { NODE_OFFSET=16+24+3*240, SIZE=NODE_OFFSET+2*64 };
    _Alignas(8) uint8_t data[SIZE]={0};
    memcpy(data,"MR64OB04",8); data[9]=1; data[11]=3;
    object_model_t *m=(object_model_t *)(data+16);
    m->node_count=2; m->nodes=NODE_OFFSET;
    object_instance_t *inst=(object_instance_t *)(data+40);
    for (int i=0;i<3;++i)
        for (int k=0;k<3;++k) inst[i].scale[k]=i==0 ? 2 : i==1 ? .15f : 1;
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
    bool good=near(a[0],10)&&near(a[1],6)&&near(a[2],-1)&&near(b[1],8);
    actor.p[0]=15;
    poses_step(&poses,0,NULL,0);
    good&=near(a[0],15)&&near(a[1],6)&&near(a[2],-1)&&near(b[0],15)&&near(b[1],8);
    xform_t saved[3];
    for (int i=0;i<3;++i) saved[i]=bodies.list[i].now;
    bodies_refresh(&bodies);
    for (int i=0;i<3;++i) good&=memcmp(&saved[i],&bodies.list[i].now,sizeof(xform_t))==0;
    printf("{\"passed\":%s,\"moving\":%d}\n",good ? "true" : "false",bodies.moving_count);
    return good ? 0 : 1;
}
