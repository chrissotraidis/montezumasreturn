// Synthetic lifecycle ordering, capacity rejection and restart protocol.
#include "../engine/factories.h"
#include "../engine/snapshot.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

static int failures;
static void timed_pose(void *ctx,int instance,xform_t *pose) {
    const actor_t *actor=ctx;
    if (instance==0) memcpy(pose->t,actor->p,sizeof pose->t);
}
#define CHECK(test) do { if (!(test)) { fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#test); ++failures; } } while (0)
static void real_be(uint8_t *p,float value) {
    uint32_t bits; memcpy(&bits,&value,4);
    for (int k=0;k<4;++k) p[k]=(uint8_t)(bits>>(24-8*k));
}
int main(void) {
    object_instance_t instances[4]={0}; body_t body[4]={0};
    const xform_t identity={{1,0,0,0,1,0,0,0,1},{0,0,0}};
    for (int i=0;i<4;++i) {
        body[i].inst=&instances[i]; body[i].place=body[i].now=identity;
        body[i].scale=1; body[i].enabled=true;
    }
    body[3].now.t[0]=12; body[3].place.t[0]=12;
    bodies_t bodies={.list=body,.count=4};
    level_room_t room={0};
    for (int k=0;k<3;++k) { room.min[k]=-100; room.max[k]=100; }
    world_t world={.rooms=&room,.room_count=1,.bodies=&bodies};
    _Alignas(8) uint8_t event_data[16+4*sizeof(event_object_t)+28+2]={0};
    memcpy(event_data,"MR64EV03",8); event_data[9]=4; event_data[11]=1; event_data[13]=1;
    event_object_t *objects=(void *)(event_data+16);
    for (int i=0;i<4;++i) objects[i]=(event_object_t){.parent=i==1 || i==2 ? 0 : -1,.instance=i,.flags=EV_ENABLED};
    objects[3].kind=8; objects[3].counter=1; objects[0].lists[EV_DEATH][1]=1;
    event_action_t *action=(void *)(event_data+16+4*sizeof(event_object_t));
    *action=(event_action_t){.kind=1,.message_count=1,.target_count=1,.messages={{4,8}}};
    uint16_t *target=(void *)(action+1); *target=3;
    events_t events;
    CHECK(events_init(&events,event_data,sizeof event_data,&bodies));
    actor_def_t definition={.event=0,.room=0,.kind=ACTOR_WALKER,.health=.4f,.radius=.5f,
                            .mass=100,.pos={0,0,-1},.death_lifetime=.1f};
    actor_t actor={.def=&definition};
    actors_t actors={.list=&actor,.count=1}; actors_reset(&actors,&world);
    animations_t animations={0};
    uint8_t data[68]={0}; memcpy(data,"MR64FC02",8); data[9]=1; data[17]=3;
    real_be(data+16+20,5); // local upward launch velocity
    factories_t factories;
    CHECK(factories_init(&factories,data,sizeof data,&world,&events,&actors,&animations));
    player_t player={.seen={0},.seen_count=1,.health=1,.attack_phase=1,.attack_serial=7};
    actors_tick(&actors,&world,&player,&events,.016f);
    CHECK(!actor.alive && actor.death_remaining>0 && events.enabled[0] && events.enabled[1]);
    CHECK(factories.produced==0);
    player.attack_phase=0;
    for (int i=0;i<6;++i) actors_tick(&actors,&world,&player,&events,.016f);
    CHECK(!events.enabled[0] && !events.enabled[1] && !events.enabled[2]);
    CHECK(factories.list[0].pending && !actor.alive);
    CHECK(factories_tick(&factories));
    CHECK(actor.alive && actor.generation==2 && actor.health==definition.health);
    CHECK(actor.p[0]==12 && actor.v[1]==5 && events.enabled[0] && events.enabled[1]);
    CHECK(factories.produced==1);
    events.factory_message(events.factory_ctx,3,8);
    CHECK(!factories_tick(&factories) && factories.rejected==1 && actor.generation==2);
    events.factory_message(events.factory_ctx,3,2);
    events.factory_message(events.factory_ctx,3,8);
    CHECK(!factories.list[0].pending);
    free(factories.list);
    // Two authored slots share a factory. Simultaneous messages reserve
    // separate lineages; saturation never overwrites a live sibling.
    actor_def_t pool_defs[2]={definition,definition};
    actor_t pool[2]={{.def=&pool_defs[0]},{.def=&pool_defs[1]}};
    for (int i=0;i<2;++i) {
        pool_defs[i].event=i; pool_defs[i].flags=ACTOR_TEMPLATE;
        objects[i].parent=-1;
        events_tree(&events,i,false);
    }
    pool_defs[1].kind=ACTOR_FLYER;
    pool_defs[1].flags|=ACTOR_FINITE_LIFE;
    pool_defs[1].death_lifetime=15;
    actors=(actors_t){.list=pool,.count=2};
    actors_reset(&actors,&world);
    uint8_t pool_data[120]={0};
    memcpy(pool_data,"MR64FC02",8); pool_data[9]=2;
    pool_data[17]=3; pool_data[69]=3; pool_data[71]=1;
    events.counter[3]=1;
    CHECK(factories_init(&factories,pool_data,sizeof pool_data,&world,&events,&actors,&animations));
    events.factory_message(events.factory_ctx,3,8);
    events.factory_message(events.factory_ctx,3,8);
    CHECK(factories.list[0].pending && factories.list[1].pending);
    CHECK(factories_tick(&factories));
    CHECK(factories.produced==2 && pool[0].alive && pool[1].alive);
    CHECK(pool[1].death_remaining==15);
    events.factory_message(events.factory_ctx,3,8);
    CHECK(!factories_tick(&factories) && factories.rejected==1);
    CHECK(pool[0].generation==1 && pool[1].generation==1);
    events_tree(&events,0,false); pool[0].alive=false;
    events.factory_message(events.factory_ctx,3,8);
    CHECK(factories_tick(&factories));
    CHECK(pool[0].generation==2 && pool[1].generation==1 && factories.produced==3);
    actors_bind_events(&actors,&events);
    // A born flyer with an empty DIE list keeps its elapsed natural clock.
    actors_tick(&actors,&world,&player,&events,.25f);
    events.die(events.die_ctx,1);
    CHECK(pool[1].alive && pool[1].death_remaining==14.75f && pool[1].death_elapsed==.25f);
    events.die(events.die_ctx,0);
    CHECK(pool[0].alive && pool[0].health==pool_defs[0].health);
    CHECK(pool[0].death_remaining==pool_defs[0].death_lifetime);
    CHECK(pool[1].alive && events.enabled[0]);
    events.die(events.die_ctx,0); // Duplicate targets at the same action time.
    CHECK(pool[0].death_remaining==pool_defs[0].death_lifetime);
    objects[0].lists[EV_DEATH][1]=0;
    actors_tick(&actors,&world,&player,&events,pool_defs[0].death_lifetime);
    CHECK(!pool[0].alive && !events.enabled[0] && pool[1].alive);
    actors_tick(&actors,&world,&player,&events,pool[1].death_remaining);
    CHECK(!pool[1].alive && !events.enabled[1]);
    events.factory_message(events.factory_ctx,3,8);
    events.factory_message(events.factory_ctx,3,8);
    CHECK(factories_tick(&factories) && pool[1].generation==2 && pool[1].death_remaining==15);
    free(factories.list);
    // A detached body-object product enables its child force for one second.
    // Snapshotting midway must restore its remaining lifetime and live field.
    definition.kind=ACTOR_TIMED;definition.flags=ACTOR_TEMPLATE;definition.death_lifetime=1;
    actor=(actor_t){.def=&definition};actors=(actors_t){.list=&actor,.count=1};
    for (int i=0;i<3;++i) {
        objects[i].parent=i ? 0 : -1;objects[i].flags=EV_ENABLED|EV_TEMPLATE;
        instances[i].scale[0]=instances[i].scale[1]=instances[i].scale[2]=1;
        instances[i].body_basis[0]=instances[i].body_basis[4]=instances[i].body_basis[8]=1;
    }
    objects[1].kind=EV_FORCE;objects[1].flags|=EV_HAS_ZONE;
    for(int k=0;k<3;++k){objects[1].box[k]=-4;objects[1].box[k+3]=4;}
    body[1].parent=&body[0];body[2].parent=&body[0];
    bodies.root_pose=timed_pose;bodies.pose_ctx=&actor;
    events_reset(&events);actors_reset(&actors,&world);actors_bind_events(&actors,&events);
    uint8_t force_data[36]={0};memcpy(force_data,"MR64FZ01",8);
    force_data[9]=1;force_data[11]=20;force_data[17]=1;force_data[19]=1;
    real_be(force_data+24,-1);real_be(force_data+32,100);
    CHECK(events_forces(&events,force_data,sizeof force_data));events_bind_world(&events,&world);
    CHECK(factories_init(&factories,data,sizeof data,&world,&events,&actors,&animations));
    factories.list[0].velocity[1]=0;
    events.factory_message(events.factory_ctx,3,8);CHECK(factories_tick(&factories));
    CHECK(actor.alive && actor.death_remaining==1 && events.enabled[1]);
    float acceleration[3];const float point[3]={13,0,0};
    world.zone_acceleration(world.zone_acceleration_ctx,point,acceleration);
    CHECK(fabsf(acceleration[0]-50)<.001f && fabsf(acceleration[1]-50)<.001f);
    player.attack_phase=0;player.rope=-1;player.health=1;
    actors_tick(&actors,&world,&player,&events,.25f);
    CHECK(actor.alive && actor.death_remaining==.75f && actor.p[0]==12 && actor.v[1]==0);
    campaign_t campaign={0};
    snapshot_state_t state={&world,&events,&actors,&animations,&campaign,&player,1};
    uint8_t snapshot[SNAPSHOT_MAX];uint32_t generation=0;
    const size_t size=snapshot_write(&state,7,snapshot,sizeof snapshot);CHECK(size>0);
    actors_tick(&actors,&world,&player,&events,.75f);
    CHECK(!actor.alive && !events.enabled[0] && !events.enabled[1]);
    world.zone_acceleration(world.zone_acceleration_ctx,point,acceleration);CHECK(acceleration[0]==0);
    CHECK(snapshot_read(&state,snapshot,size,&generation) && generation==7);
    CHECK(actor.alive && actor.death_remaining==.75f && events.enabled[1]);
    world.zone_acceleration(world.zone_acceleration_ctx,point,acceleration);CHECK(fabsf(acceleration[0]-50)<.001f);
    actors_tick(&actors,&world,&player,&events,.749f);CHECK(actor.alive);
    actors_tick(&actors,&world,&player,&events,.002f);CHECK(!actor.alive && !events.enabled[1]);
    free(events.forces);free(factories.list);
    puts(failures ? "FAIL synthetic factories" : "ok synthetic factories");
    return failures ? 1 : 0;
}
