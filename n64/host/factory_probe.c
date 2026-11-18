// Synthetic lifecycle ordering, capacity rejection and restart protocol.
#include "factories.h"
#include <stdio.h>
#include <string.h>

static int failures;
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
    actor_def_t definition={.event=0,.room=0,.kind=ACTOR_WALKER,.health=.8f,.radius=.5f,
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
    puts(failures ? "FAIL synthetic factories" : "ok synthetic factories");
    return failures ? 1 : 0;
}
