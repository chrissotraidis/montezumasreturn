// Synthetic movable force, ownership and activity checks; no retail geometry.
#include "../engine/actors.h"
#include "../engine/bodies.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
#ifdef MR64_MOVABLE_FORCE_ROM
#include "../engine/harness.h"
#endif

static int failures,hits;
#define CHECK(x) do { if (!(x)) { ++failures;printf("FAIL movable line=%d\n",__LINE__); } } while (0)
static bool gate(void *ctx,int room,unsigned zone) {
    (void)room;(void)zone;return *(const bool *)ctx;
}
static void field(void *ctx,const float p[3],float out[3]) {
    (void)p;memcpy(out,ctx,3*sizeof(float));
}
static void touch(void *ctx,const float n[3],float distance,const float velocity[3]) {
    (void)ctx;(void)n;(void)distance;(void)velocity;++hits;
}
static int checks(void) {
    level_zone_t zone={.min={-10,-10,-10},.max={10,10,10},
                       .direction={0,3,0},.effect=ZONE_ACCELERATION};
    level_room_t rooms[2]={
        {.min={-10,-10,-10},.max={10,10,10},.links={-1,-1,-1,-1,-1,-1},.zone_count=1},
        {.min={20,20,20},.max={30,30,30},.links={-1,-1,-1,-1,-1,-1}}};
    world_t world={.data=(uint8_t *)&zone,.rooms=rooms,.room_count=2};
    actor_def_t def={.event=0,.kind=ACTOR_MOVABLE,.mass=10,.radius=1.25};
    actor_t actor={.def=&def,.alive=true,.health=1};
    for (int i=0;i<10;++i) actors_passive_step(&actor,&world,.01f);
    CHECK(fabsf(actor.v[1]-.3f)<1e-6f && fabsf(actor.p[1]-.0165f)<1e-6f);
    bool enabled=false;world.zone_enabled=gate;world.zone_enabled_ctx=&enabled;
    memset(actor.p,0,sizeof actor.p);memset(actor.v,0,sizeof actor.v);
    actors_passive_step(&actor,&world,.1f);CHECK(actor.v[1]==0);
    enabled=true;actor.p[0]=11;actors_passive_step(&actor,&world,.1f);CHECK(actor.v[1]==0);
    memset(actor.p,0,sizeof actor.p);zone.effect=ZONE_VELOCITY;zone.drag=10;
    zone.direction[0]=4;zone.direction[1]=0;
    actor.v[2]=2;
    for (int i=0;i<10;++i) actors_passive_step(&actor,&world,.001f);
    CHECK(fabsf(actor.v[0]-4*(1-powf(.99f,10)))<1e-6f);
    CHECK(fabsf(actor.v[2]-2*powf(.9975f,10))<1e-6f);
    rooms[0].zone_count=0;float acceleration[3]={4,-2.5f,0};
    world.zone_acceleration=field;world.zone_acceleration_ctx=acceleration;
    memset(actor.v,0,sizeof actor.v);
    actors_passive_step(&actor,&world,.1f);
    CHECK(fabsf(actor.v[0]-.4f)<1e-6f && fabsf(actor.v[1]+.25f)<1e-6f);
    world.zone_acceleration=NULL;rooms[0].zone_count=1;
    zone.effect=ZONE_ACCELERATION;zone.direction[0]=0;zone.direction[1]=3;

    object_instance_t instances[4]={{0}};body_t body[4]={{0}};
    int indices[4]={0,1,2,3},first[3]={0,4,4};
    bodies_t bodies={.list=body,.count=4,.by_room=indices,.room_first=first};
    for (int i=0;i<4;++i) {
        body[i].inst=&instances[i];body[i].enabled=true;body[i].sphere=.5f;body[i].radius=.5f;
        body[i].now.t[1]=1;body[i].before=body[i].now;
    }
    body[1].parent=&body[0];body[2].parent=&body[1];
    body[3].now.t[0]=1.75f;body[3].now.t[1]=0;body[3].before=body[3].now;
    const int room=0;const float origin[3]={0};
    hits=0;bodies_query(&bodies,&room,1,origin,1.25f,touch,NULL);CHECK(hits==4);
    hits=0;bodies_query_excluding(&bodies,&room,1,origin,1.25f,0,touch,NULL);CHECK(hits==1);
    hits=0;bodies_query_excluding(&bodies,&room,1,origin,1.25f,1,touch,NULL);CHECK(hits==2);
    hits=0;bodies_query_excluding(&bodies,&room,1,origin,1.25f,99,touch,NULL);CHECK(hits==4);
    world.bodies=&bodies;body[0].also=UINT64_C(1)<<1;
    event_object_t object={.instance=0};bool event_enabled=true;
    events_t events={.objects=&object,.object_count=1,.enabled=&event_enabled};
    def.physics=ACTOR_BODY_COLLIDE;
    actor=(actor_t){.def=&def,.alive=true,.health=1};
    actors_t actors={.list=&actor,.count=1};
    player_t player={.p={5,5,5},.seen={1},.seen_count=1};
    actors_tick(&actors,&world,&player,&events,.1f);
    CHECK(fabsf(actor.v[1]-.3f)<1e-6f && actor.p[1]>0);
    const float raised=actor.p[1];body[0].also=0;
    actors_tick(&actors,&world,&player,&events,.1f);CHECK(actor.p[1]==raised);
    body[0].also=UINT64_C(1)<<1;event_enabled=false;
    actors_tick(&actors,&world,&player,&events,.1f);CHECK(actor.p[1]==raised);
    event_enabled=true;body[3].now.t[0]=0;body[3].now.t[1]=1;body[3].before=body[3].now;
    actor=(actor_t){.def=&def,.alive=true,.health=1};
    actors_tick(&actors,&world,&player,&events,.1f);CHECK(actor.v[1]<=0 && actor.p[1]<=0);
    rooms[0].zone_count=0;
    def.mass=PLAYER_MASS;
    def.radius=.8f;
    def.physics=ACTOR_OTHER_COLLIDE;
    actor=(actor_t){.def=&def,.alive=true};
    player=(player_t){.p={-1.29f,0,0},.v={4,0,0},.seen={0},.seen_count=1};
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(fabsf(actor.v[0]-2)<1e-6f && fabsf(player.v[0]-2)<1e-6f);
    player.v[0]=-4;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.v[0]==2 && player.v[0]==-4);
    def.physics=0;
    player.p[0]=actor.p[0]-1.29f;player.v[0]=4;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.v[0]==2 && player.v[0]==4);
    printf("{\"passed\":%s,\"failures\":%d}\n",failures?"false":"true",failures);
    return failures?1:0;
}
#ifndef MR64_MOVABLE_FORCE_ROM
int main(void) { return checks(); }
#else
int main(void) {
    harness_init("movable force ownership");
    const int result=checks();
    harness_done(result?"fail movable force ownership":"ok movable force ownership");
}
#endif
