// Synthetic periodic path checks; no retail assets or original code.
#include "../engine/bodies.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef MR64_PATH_BOUNCE_ROM
#include "../engine/harness.h"
#endif
static unsigned failures;
#define CHECK(x) do { if (!(x)) { ++failures;printf("FAIL path bounce line=%d\n",__LINE__); } } while (0)
static void dispose(bodies_t *b) {
    free(b->list);free(b->model_boxes);free(b->moving);free(b->by_room);free(b->room_first);
    memset(b,0,sizeof *b);
}
static int checks(void) {
    _Alignas(8) uint8_t data[16+sizeof(object_model_t)+sizeof(object_instance_t)]={0};
    memcpy(data,"MR64OB06",8);data[9]=1;data[11]=1;
    object_instance_t *instance=(object_instance_t *)(data+16+sizeof(object_model_t));
    *instance=(object_instance_t){.room=0,.position={10,20,30},.scale={.75f,.75f,.75f},.path_count=1,
        .path={{.kind=PATH_BOUNCE,.flags=PATH_ON,.axis={0,0,2},.amplitude=4}}};
    bodies_t bodies={0};CHECK(bodies_init(&bodies,data,sizeof data,1));
    body_t *body=&bodies.list[0];path_level_t *path=&instance->path[0];
    const float pi=3.14159265358979323846f;
    const float turns[]={0,.25f,.5f,1,1.5f,1.75f,2,-.5f,-1,-2,2.5f,6.5f};
    const float heights[]={0,1.75f,3,4,3,1.75f,0,3,4,0,3,3};
    for (unsigned i=0;i<sizeof turns/sizeof *turns;++i) {
        path->theta0=turns[i]*pi;bodies_reset(&bodies);
        CHECK(fabsf(body->now.t[0]-10)<.00002f && fabsf(body->now.t[1]-20)<.00002f);
        CHECK(fabsf(body->now.t[2]-(30+heights[i]))<.00002f);
    }
    // World-space amplitude is independent of the body's rendering scale.
    dispose(&bodies);
    instance->scale[0]=instance->scale[1]=instance->scale[2]=2;
    path->theta0=pi;CHECK(bodies_init(&bodies,data,sizeof data,1));body=&bodies.list[0];
    CHECK(fabsf(body->now.t[2]-34)<.00002f);
    path->theta0=0;path->omega=pi;bodies_reset(&bodies);
    const int room=0;bodies_step(&bodies,.5f,&room,1);
    CHECK(fabsf(body->now.t[2]-33)<.00002f);
    path->flags|=PATH_BACKWARD;bodies_reset(&bodies);
    bodies_step(&bodies,.5f,&room,1);
    CHECK(fabsf(body->now.t[2]-33)<.00002f);
    path->amplitude=-4;path->theta0=pi;path->omega=0;bodies_reset(&bodies);
    CHECK(fabsf(body->now.t[2]-26)<.00002f);
    dispose(&bodies);
    printf("path bounce failures=%u\n",failures);return failures?1:0;
}
#ifndef MR64_PATH_BOUNCE_ROM
int main(void) { int result=checks();printf("{\"passed\":%s}\n",result?"false":"true");return result; }
#else
int main(void) { harness_init("parabolic bounce paths");int result=checks();harness_done(result?"fail parabolic bounce paths":"ok parabolic bounce paths"); }
#endif
