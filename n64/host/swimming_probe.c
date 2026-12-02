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
static bool surface_medium(void *ctx,const float p[3],float band,float *surface) {
    (void)ctx;(void)band;*surface=p[1];return true;
}
int main(void) {
    level_room_t room={.min={-100,-100,-100},.max={100,100,100},.links={-1,-1,-1,-1,-1,-1}};
    world_t w={.rooms=&room,.room_count=1,.water_at=medium,
        .swim={.25f,2,100,200,2,.5f,300,3,1.5f,10,.2f,2,.1f}};
    uint8_t config[8+4*13];memcpy(config,"MR64SW02",8);
    for (int i=0;i<13;++i) {
        uint32_t bits;memcpy(&bits,&w.swim[i],4);
        for (int j=0;j<4;++j) config[8+4*i+j]=(uint8_t)(bits>>(24-8*j));
    }
    world_t parsed={0};check(player_swim_config(&parsed,config,sizeof config) &&
        !memcmp(parsed.swim,w.swim,sizeof w.swim),"big-endian swimming config");
    config[8]=0x7f;config[9]=0xc0;
    check(!player_swim_config(&parsed,config,sizeof config) &&
        !memcmp(parsed.swim,w.swim,sizeof w.swim),"invalid config rejected atomically");
    check(!player_swim_config(&parsed,config,sizeof config-1),"truncated config rejected");
    memcpy(config,"MR64SW01",8);
    uint32_t band_bits;memcpy(&band_bits,&w.swim[0],4);
    for (int j=0;j<4;++j) config[8+j]=(uint8_t)(band_bits>>(24-8*j));
    check(player_swim_config(&parsed,config,8+4*11) && parsed.swim[SWIM_BUOYANCY]==0 &&
        !memcmp(parsed.swim,w.swim,11*sizeof(float)),"legacy swimming config retained");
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
    player_spawn(&p,&w,start,0,0);p.p[1]=0;p.v[1]=-.5f;
    player_tick(&p,&w,&input);
    check(p.v[1]>2.3f && p.v[1]<2.7f,"surface jump preserves downward velocity");
    w.water_at=surface_medium;
    player_spawn(&p,&w,start,0,0);input.held=ACT_JUMP;
    for (int i=0;i<100;++i) player_tick(&p,&w,&input);
    check(p.v[1]<.6f,"held surface jump does not repeat");
    input.held=0;player_tick(&p,&w,&input);input.held=ACT_JUMP;player_tick(&p,&w,&input);
    check(p.v[1]>3,"released surface jump rearms");
    player_spawn(&p,&w,start,0,0);input.held=ACT_KICK;
    for (int i=0;i<100;++i) player_tick(&p,&w,&input);
    check(p.v[1]<.6f,"held strong surface jump does not repeat");
    w.water_at=medium;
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
    objects[0].kind=EV_WATER;
    objects[0].flags=EV_ENABLED|EV_HAS_ZONE|EV_WATER_PLAYER|EV_WATER_UNDER|EV_WATER_SURFACE|EV_WATER_BUOYANCY;
    water_sample_t sample;
    w.water_sample(w.water_ctx,0,(float[]){0,5,0},w.swim,&sample);
    check(sample.mode==2 && sample.gravity==0 && sample.drag==2,"deep water cancels gravity");
    w.water_sample(w.water_ctx,0,(float[]){0,5.9f,0},w.swim,&sample);
    check(sample.mode==3 && sample.gravity<-.39f && sample.gravity>-.41f && sample.drag==2,"lower surface band restores upward");
    w.water_sample(w.water_ctx,0,(float[]){0,6.2f,0},w.swim,&sample);
    check(sample.mode==3 && sample.gravity==1 && sample.drag==2,"upper surface band retains gravity");
    w.water_sample(w.water_ctx,0,(float[]){0,6.4f,0},w.swim,&sample);
    check(sample.mode==0 && sample.gravity==1 && sample.drag==0,"above water bands is dry");
    objects[0].flags&=~EV_WATER_BUOYANCY;
    w.water_sample(w.water_ctx,0,(float[]){0,5.9f,0},w.swim,&sample);
    check(sample.mode==3 && sample.gravity==1,"authored buoyancy disable respected");
    objects[0].flags&=~EV_WATER_PLAYER;
    w.water_sample(w.water_ctx,0,(float[]){0,5,0},w.swim,&sample);
    check(sample.mode==0 && sample.gravity==1 && sample.drag==0,"water activators respected");
    objects[0].flags|=EV_WATER_PLAYER;
    w.water_sample(w.water_ctx,1,(float[]){0,5,0},w.swim,&sample);
    check(sample.mode==0 && sample.gravity==1 && sample.drag==0,"other room water cannot affect player");

    // A room can have disjoint entries in an older converted object table.
    event_object_t mixed_zones[3]={objects[0],objects[0],objects[0]};
    bool mixed_enabled[3]={true,true,true};
    int indices[3]={0,1,2};
    mixed_zones[1].room=1;
    events_t mixed=e;
    mixed.objects=mixed_zones;mixed.object_count=3;mixed.enabled=mixed_enabled;
    mixed.water_objects=indices;mixed.water_count=3;
    events_bind_world(&mixed,&w);
    w.water_sample(w.water_ctx,0,(float[]){0,5,0},w.swim,&sample);
    check(sample.gravity==-1 && sample.drag==4,"both nonadjacent room volumes contribute");
    mixed_enabled[2]=false;
    w.water_sample(w.water_ctx,0,(float[]){0,5,0},w.swim,&sample);
    check(sample.gravity==0 && sample.drag==2,"water enable changes within the same room");
    w.water_sample(w.water_ctx,2,(float[]){0,5,0},w.swim,&sample);
    check(sample.gravity==1 && !sample.mode,"empty room after overlapping water");
    w.water_sample(w.water_ctx,1,(float[]){0,5,0},w.swim,&sample);
    check(sample.gravity==0 && sample.drag==2,"entering a different wet room");

    w.water_sample=NULL;w.water_at=medium;
    w.swim[SWIM_TURN_MAX]=.9f;w.swim[SWIM_SURFACE_TILT]=.2f;
    w.swim[SWIM_DROWN_RATE]=.07f;
    uint8_t oriented[8+4*SWIM_PARAMS];memcpy(oriented,"MR64SW03",8);
    for (int i=0;i<SWIM_PARAMS;++i) {
        uint32_t bits;memcpy(&bits,&w.swim[i],4);
        for (int j=0;j<4;++j) oriented[8+4*i+j]=(uint8_t)(bits>>(24-8*j));
    }
    check(player_swim_config(&parsed,oriented,sizeof oriented) &&
          !memcmp(parsed.swim,w.swim,sizeof w.swim),"separate swimming orientation config");
    oriented[sizeof oriented-4]=0x7f;oriented[sizeof oriented-3]=0xc0;
    check(!player_swim_config(&parsed,oriented,sizeof oriented) &&
          !memcmp(parsed.swim,w.swim,sizeof w.swim),"invalid orientation config rejected atomically");
    input=(input_t){.dt=.01f};player_spawn(&p,&w,start,0,0);p.v[1]=-1;
    player_tick(&p,&w,&input);
    check(fabsf(p.swim_pitch+1.5f)<1e-6f && p.pitch<0 && p.pitch>-.04f,
          "entry direction is physical while camera eases");
    player_spawn(&p,&w,start,0,0);p.water_mode=2;p.swim_pitch=-.8f;
    input.held=ACT_JUMP;player_tick(&p,&w,&input);
    check(p.v[1]<-.6f && p.v[2]<-.6f && p.pitch>p.swim_pitch,
          "stroke follows body before camera catches up");
    player_spawn(&p,&w,start,0,0);p.water_mode=2;
    input=(input_t){.dt=.01f,.move=1,.turn=1};
    for (int i=0;i<100;++i) player_tick(&p,&w,&input);
    check(p.pitch_rate<-.8f && p.pitch_rate>=-.9f && p.yaw_rate>.8f && p.yaw_rate<=.9f,
          "underwater angular speed uses its own limit");
    input.move=input.turn=0;player_tick(&p,&w,&input);
    check(p.pitch_rate>-.89f && p.yaw_rate<.89f,"underwater release brakes angular motion");
    player_spawn(&p,&w,start,0,0);p.water_mode=2;p.yaw_rate=.895f;
    input=(input_t){.dt=.01f,.turn=1};player_tick(&p,&w,&input);
    check(p.yaw>.0089f && p.yaw_rate==.895f,"angular deadzone stops acceleration but retains rotation");
    player_spawn(&p,&w,start,0,0);p.water_mode=2;p.air=.000001f;
    input=(input_t){.dt=.01f};player_tick(&p,&w,&input);
    check(p.air==0 && p.health==1-.01f*.07f,"first exhausted tick charges full health loss without instant death");
    const float hurt=p.health;player_tick(&p,&w,&input);
    check(p.health==hurt-.01f*.07f,"continued drowning charges once per tick");
    w.water_at=surface_medium;player_spawn(&p,&w,start,0,0);p.air=.2f;
    input=(input_t){.dt=.001f,.move=1};player_tick(&p,&w,&input);
    check(p.water_mode==3 && p.v[1]<0 && p.v[2]<0 &&
          fabsf(p.v[1]/p.v[2]-tanf(.2f))<1e-5f,"surface forward force tilts down");
    check(p.air==1,"surface immediately replenishes air");
    printf("{\"passed\":%s,\"synthetic\":true}\n",failed ? "false":"true");return failed ? 1:0;
}
