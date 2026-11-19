// Synthetic swimming/zone checks. No game assets or retail coefficients.
#include "player.h"
#include "events.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
static int failed;
static void check(bool yes,const char *name) { if (!yes) { fprintf(stderr,"FAIL %s\n",name);++failed; } }
static bool medium(void *ctx,const float p[3],float band,float *surface) {
    (void)ctx;*surface=0;return p[1]<=band;
}
int main(void) {
    level_room_t room={.min={-100,-100,-100},.max={100,100,100},.links={-1,-1,-1,-1,-1,-1}};
    world_t w={.rooms=&room,.room_count=1,.water_at=medium,
        .swim={.25f,2,100,200,2,.5f,300,3,1.5f,10,.2f}};
    uint8_t config[8+4*SWIM_PARAMS];memcpy(config,"MR64SW01",8);
    for (int i=0;i<SWIM_PARAMS;++i) {
        uint32_t bits;memcpy(&bits,&w.swim[i],4);
        for (int j=0;j<4;++j) config[8+4*i+j]=(uint8_t)(bits>>(24-8*j));
    }
    world_t parsed={0};check(player_swim_config(&parsed,config,sizeof config) &&
        !memcmp(parsed.swim,w.swim,sizeof w.swim),"big-endian swimming config");
    config[8]=0x7f;config[9]=0xc0;
    check(!player_swim_config(&parsed,config,sizeof config) &&
        !memcmp(parsed.swim,w.swim,sizeof w.swim),"invalid config rejected atomically");
    check(!player_swim_config(&parsed,config,sizeof config-1),"truncated config rejected");
    player_t p;const float start[3]={0,-5,0};input_t input={.dt=.01f};
    player_spawn(&p,&w,start,0,1.5f);p.v[0]=2;
    player_tick(&p,&w,&input);
    check(p.water_mode==2 && p.v[0]>0 && p.v[0]<2 && fabsf(p.v[1])<1e-6f,"neutral water and drag");
    check(p.air<1,"underwater oxygen consumption");
    player_spawn(&p,&w,start,0,1.5f);input.held=ACT_JUMP;player_tick(&p,&w,&input);
    float weak=p.v[1];check(weak>.9f,"ordinary stroke");
    player_spawn(&p,&w,start,0,1.5f);input.held=ACT_KICK;player_tick(&p,&w,&input);
    check(p.v[1]>weak*1.9f,"strong stroke");
    player_spawn(&p,&w,start,0,0);p.p[1]=0;input.held=ACT_JUMP;player_tick(&p,&w,&input);
    check(p.water_mode==3 && p.v[1]>2.8f,"surface jump");
    player_spawn(&p,&w,start,0,0);p.air=.00001f;input.held=0;player_tick(&p,&w,&input);
    check(p.health==0 && p.air==0,"oxygen exhaustion");
    p.p[1]=5;player_tick(&p,&w,&input);check(p.air>0 && !p.water_mode,"air recovery");
    body_t body={.scale=1,.now={.r={0,-1,0,1,0,0,0,0,1},.t={10,20,30}}};
    bodies_t bodies={.list=&body,.count=1};
    event_object_t objects[2]={
        {.parent=-1,.instance=0,.flags=EV_ENABLED},
        {.parent=0,.instance=-1,.kind=EV_ZONE,.flags=EV_ENABLED|EV_HAS_ZONE,.box={-3,-.2f,-.3f,-1,.2f,.3f}}};
    bool enabled[2]={true,true},inside[2]={0};int32_t counters[2]={0};
    events_t e={.objects=objects,.object_count=2,.bodies=&bodies,.enabled=enabled,.inside=inside,.counter=counters};
    const float hit[3]={10,18,30};events_tick(&e,.01f,hit);
    check(inside[1],"rotated parent action zone");enabled[0]=false;events_tick(&e,.01f,hit);
    check(!inside[1],"disabled parent excludes child zone");
    body.now=(xform_t){.r={1,0,0,0,1,0,0,0,1},.t={0,5,0}};
    objects[0].kind=EV_WATER;memcpy(objects[0].box,(float[]){-2,-10,-2,2,0,2},24);
    enabled[0]=true;int water=0;e.water_objects=&water;e.water_count=1;events_bind_world(&e,&w);
    float surface;const float point[3]={0,5.1f,0};
    check(w.water_at(w.water_ctx,point,.25f,&surface) && surface==5,"moving water frame");
    body.now.t[1]=6;check(w.water_at(w.water_ctx,point,.25f,&surface) && surface==6,"rising water surface");
    enabled[0]=false;check(!w.water_at(w.water_ctx,point,.25f,&surface),"disabled water excluded");
    enabled[0]=true;objects[0].kind=EV_SUBMERGED;
    const float near_ceiling[3]={0,5.99f,0};
    check(w.water_at(w.water_ctx,near_ceiling,.25f,&surface) && surface>1e20f,"passage remains fully submerged near ceiling");
    const float above_ceiling[3]={0,6.01f,0};
    check(!w.water_at(w.water_ctx,above_ceiling,.25f,&surface),"passage uses player point without surface band");
    printf("{\"passed\":%s,\"synthetic\":true}\n",failed ? "false":"true");return failed ? 1:0;
}
