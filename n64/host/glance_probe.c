// Synthetic controller-view cases; native gameplay comparisons are separate.
#include "player.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
static int failures;
static void check(bool yes,const char *name) { if (!yes) { fprintf(stderr,"FAIL %s\n",name);++failures; } }
static void step(player_t *p,const world_t *w,uint16_t held,int count) {
    const input_t input={.held=held,.dt=.016f};
    for (int i=0;i<count;++i) player_tick(p,w,&input);
}
static bool horizontal(void *ctx,int rope,float fraction,float dt,rope_sample_t *sample) {
    (void)ctx;(void)rope;(void)fraction;(void)dt;
    *sample=(rope_sample_t){.line={.room=0,.a={0,20,-10},.b={0,20,10},.orbit=.7f},.flags=ROPE_NO_GRAVITY};
    return true;
}
int main(void) {
    level_room_t room={.min={-100,-100,-100},.max={100,100,100},.links={-1,-1,-1,-1,-1,-1},.collision_count=2};
    level_tri_t floor[2]={
        {.v={{-100,0,-100},{100,0,100},{100,0,-100}},.n={0,1,0}},
        {.v={{-100,0,-100},{-100,0,100},{100,0,100}},.n={0,1,0}}};
    world_t w={.data=(uint8_t *)floor,.rooms=&room,.room_count=1};
    player_t p;player_spawn(&p,&w,(float[3]){0,.5f,0},0,0);
    step(&p,&w,0,60);check(p.grounded && p.pitch==0,"settled floor");
    player_t neutral=p;step(&neutral,&w,0,1);step(&p,&w,ACT_GLANCE_UP,1);
    check(fabsf(p.pitch-(float)M_PI*.016f)<1e-6f,"look up rate");
    check(!memcmp(p.p,neutral.p,sizeof p.p) && !memcmp(p.v,neutral.v,sizeof p.v),"look leaves physical motion unchanged");
    step(&p,&w,ACT_GLANCE_UP,40);check(p.pitch==(float)M_PI/2,"look up saturates");
    step(&p,&w,ACT_GLANCE_DOWN,1);check(fabsf(p.pitch-((float)M_PI/2-(float)M_PI*.016f))<1e-6f,"opposite glance reverses");
    step(&p,&w,ACT_GLANCE_UP|ACT_GLANCE_DOWN,1);check(p.pitch==(float)M_PI/2,"up wins simultaneous directions");
    step(&p,&w,0,40);check(p.pitch==0,"released ground glance recenters");
    step(&p,&w,ACT_GLANCE_DOWN,40);check(p.pitch==-(float)M_PI/2,"look down saturates");
    step(&p,&w,0,40);check(p.pitch==0,"released downward glance recenters");
    // Jump reach extends above collision contact: accepting a jump there
    // must reset the target even without a grounded substep to clear it.
    player_t approaching;
    player_spawn(&approaching,&w,(float[3]){0,.55f,0},0,-(float)M_PI/2);
    approaching.v[1]=-6;
    step(&approaching,&w,ACT_JUMP,1);
    check(approaching.jump_spent && !approaching.grounded && approaching.v[1]>0 &&
          !approaching.fall_view && approaching.pitch>-(float)M_PI/2,
          "accepted near-surface jump clears falling target");
    // A short jump inherits the level target even after its apex.
    step(&p,&w,ACT_JUMP,1);
    bool descending=false;
    for (int i=0;i<40;++i) {
        step(&p,&w,0,1);
        if (!p.grounded && p.v[1]<0) {
            descending=true;check(!p.fall_view && p.pitch==0,"short jump stays level while descending");
        }
    }
    check(descending,"short jump exercised descent");
    room.collision_count=0;
    player_spawn(&p,&w,(float[3]){0,50,0},0,-(float)M_PI/2);
    step(&p,&w,ACT_GLANCE_UP,10);
    const float glanced=p.pitch;
    step(&p,&w,0,1);
    check(p.v[1]>-5 && p.fall_view && p.pitch<glanced,"slow opening fall returns down after glance");
    player_spawn(&p,&w,(float[3]){0,50,0},0,-(float)M_PI/2);p.v[1]=-10;
    neutral=p;step(&neutral,&w,0,70);step(&p,&w,ACT_GLANCE_UP,70);
    check(p.pitch==(float)M_PI/2 && neutral.pitch==-(float)M_PI/2,"manual glance overrides fast-fall view");
    check(!memcmp(p.p,neutral.p,sizeof p.p) && !memcmp(p.v,neutral.v,sizeof p.v),"fall motion independent of glance");
    step(&p,&w,0,70);check(p.pitch==-(float)M_PI/2,"released falling glance returns downward");
    p.v[1]=15;
    step(&p,&w,0,1);
    check(p.fall_view && p.pitch==-(float)M_PI/2,"airborne upward impulse retains falling target");
    player_spawn(&p,&w,(float[3]){0,50,0},0,0);
    step(&p,&w,0,1);
    check(!p.fall_view && p.pitch==0,"level spawn keeps its initial target");
    level_rope_t rope={.room=0,.a={0,-100,0},.b={0,100,0},.capture=1,.orbit=.7f};
    w.ropes=&rope;w.rope_count=1;
    player_spawn(&p,&w,(float[3]){-.7f,20,0},(float)M_PI/2,0);p.rope=0;
    step(&p,&w,ACT_GLANCE_DOWN,40);check(p.rope==0 && p.pitch==-(float)M_PI/2,"vertical rope glance");
    step(&p,&w,0,40);check(p.rope==0 && p.pitch==0,"vertical rope release recenters");
    w.rope_sample=horizontal;
    player_spawn(&p,&w,(float[3]){-.7f,20,0},0,0);p.rope=0;
    step(&p,&w,ACT_GLANCE_UP,40);check(p.rope==0 && p.pitch==(float)M_PI/2,"horizontal rope glance");
    step(&p,&w,0,40);check(p.rope==0 && p.pitch==0,"horizontal rope release recenters");
    if (!failures) puts("ok synthetic glance rate, limits, release, precedence, fall and ropes");
    return failures!=0;
}
