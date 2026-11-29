// Synthetic one-sided triangle responses, event actions and moving surfaces.
#include "events.h"
#include "bumper_audio.h"
#include <stdio.h>
#include <math.h>
#include <limits.h>
#include <string.h>
static int failures;
static unsigned sounds;
static int sound_bumper;
static uint32_t sound_serial;
static float sound_position[3];
static void record_sound(int bumper,uint32_t serial,const float position[3]) {
    ++sounds;
    sound_bumper=bumper;
    sound_serial=serial;
    memcpy(sound_position,position,sizeof sound_position);
}
static void check(bool yes,const char *name) { if (!yes) { fprintf(stderr,"FAIL %s\n",name);++failures; } }
static void put16(uint8_t *p,uint16_t v) { p[0]=(uint8_t)(v>>8);p[1]=(uint8_t)v; }
static void putf(uint8_t *p,float v) { uint32_t bits;memcpy(&bits,&v,4);for(int i=0;i<4;++i)p[i]=(uint8_t)(bits>>(24-8*i)); }
int main(void) {
    bumper_audio_t history={0};
    uint32_t serial=UINT32_MAX-5;
    for (int i=0;i<PLAYER_SUBSTEPS+1;++i)
        bumper_audio_hit(&history,serial+i,(float[]){i,1,2});
    check(!bumper_audio_origin(&history,serial),"oldest audio contact expired");
    for (int i=1;i<=PLAYER_SUBSTEPS;++i) {
        const float *origin=bumper_audio_origin(&history,serial+i);
        check(origin && origin[0]==i,"contact origins survive unsigned wrap");
    }
    bumper_audio_hit(&history,200,(float[]){3,2,1});
    check(!bumper_audio_origin(&history,199),"discontinuous serial discards stale origins");
    _Alignas(8) uint8_t raw[16+2*sizeof(event_object_t)+sizeof(event_action_t)]={0};
    memcpy(raw,"MR64EV03",8);raw[9]=2;raw[11]=1;
    event_object_t *objects=(event_object_t *)(raw+16);
    objects[0]=(event_object_t){.parent=-1,.instance=-1,.kind=EV_BODY,.flags=EV_ENABLED};
    objects[1]=(event_object_t){.parent=0,.instance=0,.kind=EV_BUMPER,.flags=EV_ENABLED};
    objects[1].lists[EV_ENTER][1]=1;
    event_action_t *action=(event_action_t *)(raw+16+2*sizeof(event_object_t));
    *action=(event_action_t){.kind=17,.value=7};
    object_instance_t instance={0};body_t body={.inst=&instance,.scale=1,
        .now={.r={1,0,0,0,1,0,0,0,1}},.before={.r={1,0,0,0,1,0,0,0,1}}};
    bodies_t bodies={.list=&body,.count=1};events_t e;
    check(events_init(&e,raw,sizeof raw,&bodies),"event fixture");
    uint8_t config[60]={0};memcpy(config,"MR64BP01",8);put16(config+8,1);putf(config+12,.05f);
    put16(config+16,1);put16(config+18,1);putf(config+20,-6);
    const float vertices[9]={-2,0,-2,0,0,2,2,0,-2};
    for (int i=0;i<9;++i) putf(config+24+4*i,vertices[i]);
    check(!events_bumpers(&e,NULL,0),"missing required geometry rejected");
    check(events_bumpers(&e,config,sizeof config),"big-endian bumper fixture");
    e.bumper_sound=record_sound;
    world_t world={0};events_bind_world(&e,&world);
    const float point[3]={0,.49f,0};float v[3]={2,-3,4};
    world.bumper_at(world.bumper_ctx,point,v,.5f,.1f);
    check(v[0]==2 && v[1]==6 && v[2]==4 && e.counter[1]==1 && e.points==7,"target speed preserves tangent and fires enter actions");
    check(sounds==1 && sound_bumper==0 && sound_serial==1 && !memcmp(sound_position,point,sizeof point),"first substep sound position");
    world.bumper_at(world.bumper_ctx,point,v,.5f,.1f);
    check(e.counter[1]==1 && e.points==7,"outgoing motion does not retrigger");
    v[1]=2;world.bumper_at(world.bumper_ctx,(float[]){0,-.1f,0},v,.5f,.1f);
    check(v[1]==2 && e.counter[1]==1,"back face excluded");
    v[1]=-3;world.bumper_at(world.bumper_ctx,(float[]){1.9f,.1f,1.9f},v,.5f,.1f);
    check(v[1]==-3 && e.counter[1]==1,"triangle exterior excluded");
    v[0]=1;v[1]=-3;v[2]=2;world.bumper_at(world.bumper_ctx,(float[]){.4f,.2f,2},v,.5f,.1f);
    check(v[0]==1 && v[1]==6 && v[2]==2 && e.counter[1]==2,"edge uses face normal");
    check(sounds==2 && sound_serial==2 && !memcmp(sound_position,(float[]){.4f,.2f,2},sizeof sound_position),
          "rejected contacts are silent and second sound retains its distinct origin");
    e.enabled[0]=false;v[1]=-3;world.bumper_at(world.bumper_ctx,point,v,.5f,.1f);
    check(v[1]==-3 && e.counter[1]==2,"disabled ancestor excludes bumper");e.enabled[0]=true;
    body.moving=true;body.now.t[1]=1;++bodies.pose_epoch;v[1]=-3;
    world.bumper_at(world.bumper_ctx,(float[]){0,1.49f,0},v,.5f,.5f);
    check(v[1]==8 && e.counter[1]==3,"moving surface normal velocity included");
    event_bumper_t *saved=e.bumpers;put16(config+18,2);
    check(!events_bumpers(&e,config,sizeof config) && e.bumpers==saved && e.counter[1]==3,"invalid config rejected atomically");
    put16(config+18,0);putf(config+20,-2);body.moving=false;body.now.t[1]=0;body.before=body.now;++bodies.pose_epoch;
    check(events_bumpers(&e,config,sizeof config),"factor response fixture");
    v[0]=2;v[1]=-3;v[2]=4;world.bumper_at(world.bumper_ctx,point,v,.5f,.1f);
    check(v[0]==2 && v[1]==6 && v[2]==4 && e.counter[1]==4,"factor response");
    events_reset(&e);v[1]=-3;world.bumper_at(world.bumper_ctx,point,v,.5f,.1f);
    check(e.counter[1]==1 && e.points==7,"restart retains static definition");
    e.counter[1]=INT32_MAX;v[1]=-3;world.bumper_at(world.bumper_ctx,point,v,.5f,.1f);
    check(e.counter[1]==INT32_MIN && sound_serial==(uint32_t)INT32_MIN,"activation serial wraps without overflow");
    // An empty nearby selection must not hide motion into a stationary query.
    events_reset(&e);body.moving=true;body.before=body.now;body.now.t[0]=10;++bodies.pose_epoch;
    v[1]=-3;world.bumper_at(world.bumper_ctx,point,v,.5f,.1f);
    check(v[1]==-3 && e.counter[1]==0,"far moving bumper excluded");
    body.before=body.now;body.now.t[0]=0;++bodies.pose_epoch;
    v[1]=-3;world.bumper_at(world.bumper_ctx,point,v,.5f,.1f);
    check(v[1]==6 && e.counter[1]==1,"new pose enters stationary query");
    body.before=body.now;body.now.t[0]=10;++bodies.pose_epoch;
    v[1]=-3;world.bumper_at(world.bumper_ctx,point,v,.5f,.1f);
    check(v[1]==-3 && e.counter[1]==1,"new pose leaves stationary query");
    body.now.t[0]=0;body.before=body.now;++bodies.pose_epoch;
    const float high[3]={0,1,0};
    v[1]=-3;world.bumper_at(world.bumper_ctx,high,v,.25f,.1f);
    check(v[1]==-3 && e.counter[1]==1,"small radius excludes surface");
    v[1]=-3;world.bumper_at(world.bumper_ctx,high,v,1.05f,.1f);
    check(v[1]==6 && e.counter[1]==2,"larger query radius rebuilds selection");
    v[1]=-3;world.bumper_at(world.bumper_ctx,(float[]){20,.49f,0},v,.5f,.1f);
    check(v[1]==-3 && e.counter[1]==2,"far player query excluded");
    v[1]=-3;world.bumper_at(world.bumper_ctx,point,v,.5f,.1f);
    check(v[1]==6 && e.counter[1]==3,"player motion rebuilds selection in same pose");
    printf("{\"passed\":%s,\"synthetic\":true}\n",failures ? "false":"true");return failures ? 1:0;
}
