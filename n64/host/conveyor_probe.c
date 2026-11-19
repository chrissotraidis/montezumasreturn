// Production body-path kernel driven by external dt/room-activity samples.
// The instance is supplied in host byte order; no player state is injected.
#include "bodies.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char **argv) {
    if (argc!=2) return 2;
    FILE *f=fopen(argv[1],"rb");object_instance_t instance;
    if (!f || fread(&instance,sizeof instance,1,f)!=1) return 2;
    fclose(f);
    if (instance.path_count!=1 || instance.path[0].kind!=PATH_CONVEYOR) return 2;
    unsigned char data[16+sizeof(object_model_t)+sizeof instance]={0};
    memcpy(data,"MR64OB06",8);data[9]=data[11]=1;
    instance.model=instance.room=0;instance.flags=0;
    memcpy(data+16+sizeof(object_model_t),&instance,sizeof instance);
    bodies_t bodies={0};
    if (!bodies_init(&bodies,data,sizeof data,1)) return 2;
    unsigned tick;float dt;int active;
    puts("tick,distance,x,y,z,m00,m01,m02,m10,m11,m12,m20,m21,m22");
    while (scanf("%u%f%d",&tick,&dt,&active)==3) {
        const int room=active ? 0 : 1;
        if (active<0) bodies_reset(&bodies);
        else {
            if (active==2) bodies.list[0].dir[0]=-1;
            if (active==3) bodies.list[0].on[0]=false;
            if (active==4) { bodies.list[0].on[0]=true;bodies.list[0].dir[0]=1; }
            bodies_step(&bodies,dt,&room,1);
        }
        const body_t *body=&bodies.list[0];
        const xform_t frame=bodies_model_frame(body,&body->now);
        printf("%u,%.9g",tick,body->linear[0]);
        for (int k=0;k<3;++k) printf(",%.9g",frame.t[k]);
        for (int k=0;k<9;++k) printf(",%.9g",frame.r[k]);
        putchar('\n');
    }
    return ferror(stdin) ? 2 : 0;
}
