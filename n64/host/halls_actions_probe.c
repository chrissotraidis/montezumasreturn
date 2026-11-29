// Exercise the converted room trigger, delayed requests and the three release lists.
#include "events_host_order.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    const events_t *events;
    uint32_t factory;
    unsigned products, lights;
} observations_t;

static uint32_t name_id(const char *name) {
    uint32_t id=2166136261u;
    while (*name) id=(id^(uint8_t)*name++)*16777619u;
    return id;
}

static void produced(void *ctx,int object,int message) {
    observations_t *obs=ctx;
    if (message!=8) return;
    obs->factory=obs->events->objects[object].id;
    ++obs->products;
}

static bool light(void *ctx,unsigned object,float fraction,float period) {
    observations_t *obs=ctx;
    (void)object; (void)fraction; (void)period;
    ++obs->lights;
    return true;
}

static bool check_actions(uint8_t *ev,int ev_size,uint8_t *table,int table_size,uint8_t *messages,int message_size) {
    events_host_order(ev);
    events_t e={0};
    if (!events_init(&e,ev,ev_size,NULL) || !events_throw_actions(&e,table,table_size,UINT16_MAX) ||
        !events_light_messages(&e,messages,message_size) || e.throw_controller_count!=1) return false;
    event_throw_controller_t *c=e.throw_controllers;
    if (e.objects[c->object].id!=name_id("MBOSS")) return false;
    observations_t obs={.events=&e};
    e.factory_ctx=&obs; e.factory_message=produced;
    e.light_ctx=&obs; e.light_message=light;
    int start=-1;
    for (int i=0;i<e.object_count;++i)
        if (e.objects[i].id==name_id("START") && e.objects[i].room==e.objects[c->object].room) start=i;
    if (start<0) return false;
    events_fire(&e,start,EV_ENTER,false);
    const char *names[]={"MFACT","MEXFACT","MGFACT"};
    const float far_away[3]={99999,99999,99999};
    for (unsigned command=0;command<3;++command) {
        if (command) for (int step=0;step<320;++step) events_tick(&e,.015625f,far_away);
        if (throw_queue_front(&c->queue)!=(int)command || c->actions[command].frame!=(command==2 ? 15 : 24) ||
            c->actions[command].fps!=30 || !events_throw_release(&e,c) ||
            obs.factory!=name_id(names[command]) || obs.products!=command+1 || e.light_failed) return false;
    }
    if (throw_queue_front(&c->queue)!=-1 || c->actions[0].clip!=c->actions[1].clip ||
        c->actions[1].clip==c->actions[2].clip || !obs.lights) return false;
    for (int step=0;step<704;++step) events_tick(&e,.015625f,far_away);
    if (throw_queue_release(&c->queue)!=0 || throw_queue_release(&c->queue)!=1 || throw_queue_front(&c->queue)!=-1) return false;
    events_reset(&e);
    printf("ok Halls release actions owner=%u products=%u lights=%u\n",c->object,obs.products,obs.lights);
    free(e.throw_controllers);free(e.light_messages);free(e.enabled);free(e.inside);free(e.counter);
    free(e.damage_objects);free(e.water_objects);
    return true;
}

#ifndef MR64_HALLS_ACTIONS_EMBEDDED
static uint8_t *read_blob(const char *path,int *size) {
    FILE *f=fopen(path,"rb");
    if (!f) return NULL;
    fseek(f,0,SEEK_END); *size=(int)ftell(f); rewind(f);
    uint8_t *data=malloc(*size);
    if (!data || fread(data,1,*size,f)!=(size_t)*size) {free(data);data=NULL;}
    fclose(f);return data;
}
int main(int argc,char **argv) {
    if (argc!=4) return 2;
    int sizes[3]; uint8_t *blobs[3];
    for (int i=0;i<3;++i) if (!(blobs[i]=read_blob(argv[i+1],&sizes[i]))) return 2;
    return check_actions(blobs[0],sizes[0],blobs[1],sizes[1],blobs[2],sizes[2]) ? 0 : 1;
}
#endif
