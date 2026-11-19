// Synthetic finite ledge, slope and transformed/streamed body navigation.
#include "actors.h"
#include "bodies.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
static int failures;
#define CHECK(x) do { if (!(x)) { fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);++failures; } } while (0)
static const level_tri_t floor_tris[2]={
    {.v={{-10,0,-2},{10,0,-2},{10,0,2}},.n={0,1,0}},
    {.v={{-10,0,-2},{10,0,2},{-10,0,2}},.n={0,1,0}}
};
static int streams;
static const level_tri_t *stream(void *ctx,int model) { (void)ctx;(void)model;++streams;return floor_tris; }
static void ticks(actors_t *actors,world_t *world,player_t *player,int count) {
    for (int i=0;i<count;++i) actors_tick(actors,world,player,NULL,.016f);
}
int main(void) {
    level_room_t room={.min={-100,-100,-100},.max={100,100,100},.collision_count=2};
    for (int k=0;k<6;++k) room.links[k]=-1;
    world_t world={.rooms=&room,.room_count=1,.data=(uint8_t *)floor_tris};
    float foot[3]={0,0,0};
    CHECK(scene_support(&world,0,foot,.2f,.2f,true,false));
    foot[2]=2.01f;CHECK(!scene_support(&world,0,foot,.2f,.2f,true,false));
    foot[2]=0;foot[1]=.3f;CHECK(!scene_support(&world,0,foot,.2f,.2f,true,false));
    // Grid broadphase must include the segment's vertical extent, even when
    // the foot is slightly embedded or the floor lies a step below it.
    world_build_grids(&world);
    foot[1]=-.006f;CHECK(scene_support(&world,0,foot,.2f,.2f,true,false));
    foot[1]=.15f;CHECK(scene_support(&world,0,foot,.2f,.2f,true,false));
    level_tri_t slope={.v={{-4,-2,-4},{4,2,-4},{0,0,4}},.n={-.4472136f,.8944272f,0}};
    float from[3]={0,1,0},to[3]={0,-1,0},up[3]={0,1,0};
    CHECK(world_tri_support(&slope,from,to,up));
    for (int k=0;k<3;++k) slope.n[k]=-slope.n[k];
    CHECK(world_tri_support(&slope,from,to,up));
    slope.n[0]=1;slope.n[1]=slope.n[2]=0;
    CHECK(!world_tri_support(&slope,from,to,up));
    actor_def_t def={.event=-1,.room=0,.kind=ACTOR_WALKER,.health=12,.mass=65,.force=15000,
        .radius=.45f,.pos={0,.45f,0},.speed=4,.walk_speed=2.25f,.turn_rate=4,.attack_dist=100,
        .physics=ACTOR_ENV_COLLIDE|ACTOR_GRAVITY_ON};
    actor_t actor={.def=&def};actors_t actors={.list=&actor,.count=1};
    player_t player={.p={6,.45f,7},.seen={0},.seen_count=1,.health=1};
    actors_reset(&actors,&world);ticks(&actors,&world,&player,500);
    CHECK(actor.grounded && actor.p[1]>.44f && actor.p[2]<1.7f && actor.p[0]>4);
    player.p[0]=-5;player.p[2]=0;ticks(&actors,&world,&player,300);
    CHECK(actor.p[0]<-3 && actor.grounded);
    // A physical recoil is allowed to carry a stunned walker off the ledge.
    actor.p[2]=1.8f;actor.v[2]=7;actor.stun=2;ticks(&actors,&world,&player,80);
    CHECK(actor.p[1]<-1);
    // The same segment follows model scale, rotation, offset and live pose.
    object_instance_t inst={.body_basis={1,0,0,0,1,0,0,0,1},.body_offset={0,1,0}};
    body_t body={.inst=&inst,.scale=2,.radius=30,.enabled=true,.tri_count=2,
        .now={.r={0,0,2,0,2,0,-2,0,0},.t={20,3,0}}};
    int first[2]={0,1},index=0;
    bodies_t bodies={.list=&body,.count=1,.by_room=&index,.room_first=first,.triangles=stream};
    world.bodies=&bodies;
    foot[0]=20;foot[1]=5;foot[2]=0;
    CHECK(scene_support(&world,0,foot,.1f,.1f,false,true) && streams==1);
    body.now.t[1]=4;CHECK(!scene_support(&world,0,foot,.1f,.1f,false,true));
    foot[1]=6;CHECK(scene_support(&world,0,foot,.1f,.1f,false,true));
    body.enabled=false;CHECK(!scene_support(&world,0,foot,.1f,.1f,false,true));
    puts(failures ? "FAIL walker support" : "ok walker support");
    return failures ? 1 : 0;
}
