// Synthetic path initialization, message and reset checks; no retail data.
#include "../engine/events.h"
#include <stdio.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#ifdef MR64_PATH_DIRECTION_ROM
#include "../engine/harness.h"
#endif
static unsigned failures;
#define CHECK(x) do { if (!(x)) { ++failures;printf("FAIL path direction line=%d\n",__LINE__); } } while (0)
static int checks(void) {
    _Alignas(8) uint8_t data[16+sizeof(object_model_t)+sizeof(object_instance_t)]={0};
    memcpy(data,"MR64OB06",8);data[9]=1;data[11]=1;
    object_instance_t *instance=(object_instance_t *)(data+16+sizeof(object_model_t));
    const float pi=3.14159265358979323846f;
    *instance=(object_instance_t){.room=0,.scale={1,1,1},.path_count=3,
        .path={{.kind=PATH_LINEAR,.flags=PATH_ON|PATH_BACKWARD,.axis={1,0,0},.velocity=2},
               {.kind=PATH_LINEAR,.flags=PATH_ON,.axis={0,1,0},.velocity=3},
               {.kind=PATH_BOUNCE,.flags=PATH_ON|PATH_END_STOP|PATH_BACKWARD,.axis={0,0,1},
                .amplitude=1,.omega=2,.theta0=pi,.range_low=pi,.range_high=3*pi}}};
    bodies_t bodies={0};CHECK(bodies_init(&bodies,data,sizeof data,1));
    body_t *body=&bodies.list[0];const int room=0;
    CHECK(body->dir[0]==-1 && body->dir[1]==1 && body->dir[2]==-1);
    bodies_step(&bodies,.25f,&room,1);
    CHECK(body->linear[0]==-.5f && body->linear[1]==.75f);
    CHECK(body->theta[2]==pi); // Backward motion is clamped at the starting limit.
    CHECK(fabsf(body->now.t[0]+.5f)<.000001f && fabsf(body->now.t[1]-.75f)<.000001f);
    event_object_t objects[2]={{.parent=-1,.instance=-1,.flags=EV_ENABLED,.lists={[EV_TRIGGER]={0,1}}},
                               {.parent=-1,.instance=0,.kind=EV_BODY,.flags=EV_ENABLED}};
    event_action_t action={.condition=-1,.kind=1,.message_count=1,.target_count=1,.messages={{1,14}}};
    uint16_t target=1;bool enabled[2]={true,true},inside[2]={0};int32_t counter[2]={0};
    events_t events={.objects=objects,.object_count=2,.actions=&action,.action_count=1,
        .targets=&target,.target_count=1,.enabled=enabled,.inside=inside,.counter=counter,.bodies=&bodies};
    events_fire(&events,0,EV_TRIGGER,false);
    CHECK(body->dir[0]==1 && body->dir[1]==-1 && body->dir[2]==1);
    bodies_step(&bodies,.25f,&room,1);
    CHECK(body->now.t[0]==0 && body->now.t[1]==0);
    CHECK(body->theta[2]==pi+.5f); // Reverse must move away from that limit.
    events_fire(&events,0,EV_TRIGGER,false);
    CHECK(body->dir[0]==-1 && body->dir[1]==1 && body->dir[2]==-1);
    action.messages[0][1]=3;events_fire(&events,0,EV_TRIGGER,false);
    CHECK(body->dir[0]==1 && body->dir[1]==1);
    action.messages[0][1]=4;events_fire(&events,0,EV_TRIGGER,false);
    CHECK(body->dir[0]==-1 && body->dir[1]==-1);
    action.messages[0][1]=14;events_fire(&events,0,EV_TRIGGER,false);
    CHECK(body->dir[0]==1 && body->dir[1]==1);
    bodies_reset(&bodies);
    CHECK(body->dir[0]==-1 && body->dir[1]==1 && body->dir[2]==-1 &&
          body->linear[0]==0 && body->linear[1]==0 && body->theta[2]==pi);
    events_fire(&events,0,EV_TRIGGER,false);
    events_tree(&events,1,true);
    CHECK(body->dir[0]==-1 && body->dir[1]==1 && body->dir[2]==-1 && body->theta[2]==pi);
    instance->path[0].flags&=~PATH_BACKWARD;bodies_reset(&bodies);
    CHECK(body->dir[0]==1 && body->dir[1]==1);
    // The two angular clocks in each paired slot retain independent initial
    // phases and rates, travel backward together, and reset on a tree restart.
    instance->path_count=2;
    instance->path[0]=(path_level_t){.kind=PATH_SINE_SINE,.flags=PATH_ON,
        .paired={.amplitude=2,.omega=1,.theta0=.25f,.axis={1,0,0},
                 .child_amplitude=3,.child_omega=2,.child_theta0=.75f,.child_axis={0,1,0}}};
    instance->path[1]=(path_level_t){.kind=PATH_SINE_ROTATION,.flags=PATH_ON,
        .paired={.amplitude=4,.omega=3,.theta0=.5f,.axis={0,0,1},
                 .child_omega=4,.child_theta0=.125f,.child_axis={0,1,0}}};
    bodies_reset(&bodies);
    bodies_step(&bodies,.25f,&room,1);
    CHECK(fabsf(body->now.t[0]-2*sinf(.5f))<1e-5f);
    CHECK(fabsf(body->now.t[1]-3*sinf(1.25f))<1e-5f);
    CHECK(fabsf(body->now.t[2]-4*sinf(1.25f))<1e-5f);
    CHECK(fabsf(body->now.r[0]-cosf(1.125f))<1e-5f);
    events_fire(&events,0,EV_TRIGGER,false);
    bodies_step(&bodies,.25f,&room,1);
    CHECK(body->linear[0]==.75f && body->linear[1]==.125f);
    bodies_step(&bodies,.25f,&room,1);
    events_tree(&events,1,true);
    CHECK(body->theta[0]==.25f && body->linear[0]==.75f &&
          body->theta[1]==.5f && body->linear[1]==.125f);
    free(bodies.list);free(bodies.model_boxes);free(bodies.moving);free(bodies.by_room);free(bodies.room_first);
    printf("path direction failures=%u\n",failures);return failures?1:0;
}
#ifndef MR64_PATH_DIRECTION_ROM
int main(void) { int result=checks();printf("{\"passed\":%s}\n",result?"false":"true");return result; }
#else
int main(void) { harness_init("path direction semantics");int result=checks();harness_done(result?"fail path direction semantics":"ok path direction semantics"); }
#endif
