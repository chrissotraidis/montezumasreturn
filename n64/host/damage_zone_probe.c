// Synthetic oriented volumes, parent scale, activators and physics substeps.
#include "events.h"
#include "player.h"
#include "actors.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    _Alignas(8) uint8_t data[16+4*sizeof(event_object_t)]={0};
    memcpy(data,"MR64EV03",8); data[9]=4;
    event_object_t *o=(event_object_t *)(data+16);
    o[0]=(event_object_t){.parent=-1,.instance=-1,.flags=EV_ENABLED};
    for (int i=1;i<4;++i) {
        o[i]=(event_object_t){.parent=0,.instance=1,.kind=EV_DAMAGE,
            .flags=EV_ENABLED|EV_HAS_ZONE|EV_DAMAGE_PLAYER,.damage=i==1 ? .15f : i==2 ? .05f : .9f};
        for (int k=0;k<3;++k) { o[i].box[k]=-.4f; o[i].box[k+3]=.4f; }
    }
    o[3].flags&=~EV_DAMAGE_PLAYER;
    body_t body[2]={0};
    body[0].scale=.15f; body[1].parent=&body[0];
    const float c=.70710678118f;
    const float r[9]={c*.15f,0,c*.15f,0,.15f,0,-c*.15f,0,c*.15f};
    memcpy(body[1].now.r,r,sizeof r);
    bodies_t bodies={.list=body,.count=2};
    events_t events;
    if (!events_init(&events,data,sizeof data,&bodies)) return 1;
    const float inside[3]={.5f,0,0},outside[3]={.39f,0,.39f};
    bool good=events.damage_count==2 && fabsf(events_damage_rate(&events,inside,0)-.2f)<1e-6f &&
              events_damage_rate(&events,outside,0)==0;
    events.enabled[0]=false;
    good&=events_damage_rate(&events,inside,0)==0;
    events.enabled[0]=true;
    // A zone's own nonuniform scale survives stripping the parent's scale.
    body[1].now.r[0]*=2; body[1].now.r[3]*=2; body[1].now.r[6]*=2;
    const float own_scale[3]={.5f,0,-.5f};
    good&=fabsf(events_damage_rate(&events,own_scale,0)-.2f)<1e-6f;
    // Moving frames and parent scale must invalidate cached containment.
    body[1].now.t[0]=10;
    const float translated[3]={10.5f,0,-.5f};
    good&=events_damage_rate(&events,own_scale,0)==0 &&
          fabsf(events_damage_rate(&events,translated,0)-.2f)<1e-6f;
    body[0].scale=.3f;
    good&=events_damage_rate(&events,translated,0)==0;
    body[0].scale=.15f;body[1].now.t[0]=0;
    events_reset(&events); events.enabled[2]=false;
    for (int k=0;k<3;++k) { o[1].box[k]=-10; o[1].box[k+3]=10; }
    uint8_t room_data[16]={0};
    level_room_t room={.min={-100,-100,-100},.max={100,100,100},.links={-1,-1,-1,-1,-1,-1}};
    world_t world={.data=room_data,.rooms=&room,.room_count=1};
    events_bind_world(&events,&world);
    player_t player;
    const float origin[3]={0,0,0};
    player_spawn(&player,&world,origin,0,0);
    input_t input={.dt=.016f};
    player_tick(&player,&world,&input);
    good&=events.damage_transforms==1 && events.damage_samples==PLAYER_SUBSTEPS && fabsf(events.damage_integral-.0024f)<1e-7f &&
          fabsf(player.health-.9976f)<2e-6f;
    // Scared navigation does not remove a controller's close-range attack.
    actor_def_t definition={.flags=ACTOR_SCARED|ACTOR_NOT_ENEMY,.kind=ACTOR_WALKER,
        .health=4,.mass=1,.radius=.4f,.reach=1.2f,.damage=.125f,.attack_dist=10,.scared_retreat=2};
    actor_t actor={.def=&definition,.health=4,.alive=true,.awake=true};
    actors_t actors={.list=&actor,.count=1};
    player.health=1; player.p[0]=player.p[1]=0; player.p[2]=-1;
    player.seen[0]=0; player.seen_count=1;
    actors_tick(&actors,&world,&player,NULL,.016f);
    good&=fabsf(player.health-.875f)<1e-6f;
    actors_tick(&actors,&world,&player,NULL,.016f);
    good&=fabsf(player.health-.875f)<1e-6f;
    printf("{\"passed\":%s,\"substeps\":%u,\"health_loss\":%.7f}\n",
           good ? "true" : "false",events.damage_samples,events.damage_integral);
    return good ? 0 : 1;
}
