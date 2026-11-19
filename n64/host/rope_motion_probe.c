// Bounded dynamics probe. Initial player state and external parent samples
// are supplied once/per frame respectively; this is not controller evidence.
#include "player.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
typedef struct { rope_sample_t base;float prior[3],now[3],next[3]; } parent_t;
static bool sample(void *ctx,int rope,float fraction,float dt,rope_sample_t *out) {
    if (rope!=0 || dt<=0) return false;
    const parent_t *p=ctx;*out=p->base;
    const float tau=fraction*dt,h=dt/PLAYER_SUBSTEPS;
    for (int k=0;k<3;++k) {
        const float acceleration=(p->next[k]-2*p->now[k]+p->prior[k])/(dt*dt);
        const float average=(p->next[k]-p->now[k])/dt;
        const float position=p->now[k]+average*tau+.5f*acceleration*tau*(tau-dt);
        out->line.a[k]+=position;out->line.b[k]+=position;
        out->velocity[k]=average+acceleration*(tau-dt*.5f-h*.5f);
    }
    return true;
}
int main(void) {
    player_t player={.rope=0,.room=0,.health=1,.air=1,.jump_spent=true};
    parent_t parent={0};level_rope_t *r=&parent.base.line;
    if (scanf("%f%f%f%f%f%f%f",&player.p[0],&player.p[1],&player.p[2],
              &player.v[0],&player.v[1],&player.v[2],&player.yaw)!=7) return 2;
    if (scanf("%f%f%f%f%f%f%f%f%f%f%u",&r->a[0],&r->a[1],&r->a[2],&r->b[0],&r->b[1],&r->b[2],
              &r->capture,&r->orbit,&parent.base.across_damping,&parent.base.along_damping,&parent.base.flags)!=11) return 2;
    uint8_t data[16]={0};
    level_room_t room={.min={-1000,-1000,-1000},.max={1000,1000,1000},.links={-1,-1,-1,-1,-1,-1}};
    world_t world={.data=data,.rooms=&room,.room_count=1,.ropes=&parent.base.line,.rope_count=1,
        .rope_ctx=&parent,.rope_sample=sample};
    player_look(&player,&world);
    printf("tick,x,y,z,vx,vy,vz\n");
    for (;;) {
        unsigned tick;float dt;
        const int count=scanf("%u%f%f%f%f%f%f%f%f%f%f",&tick,&dt,
            &parent.prior[0],&parent.prior[1],&parent.prior[2],&parent.now[0],&parent.now[1],&parent.now[2],
            &parent.next[0],&parent.next[1],&parent.next[2]);
        if (count==EOF) break;
        if (count!=11 || !isfinite(dt) || dt<=0 || dt>.1f) return 2;
        const input_t input={.dt=dt};player_tick(&player,&world,&input);
        printf("%u,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g\n",tick+1,player.p[0],player.p[1],player.p[2],
               player.v[0],player.v[1],player.v[2]);
    }
    return 0;
}
