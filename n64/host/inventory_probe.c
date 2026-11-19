// Synthetic named inventory conditions, consumption and reset.
#include "events.h"
#include <stdio.h>
#include <string.h>
static int failures;
static void check(bool ok,const char *name) { if (!ok) { fprintf(stderr,"FAIL %s\n",name);++failures; } }
static void put16(uint8_t *p,unsigned v) { p[0]=(uint8_t)(v>>8);p[1]=(uint8_t)v; }
int main(void) {
    _Alignas(8) uint8_t raw[16+2*sizeof(event_object_t)+sizeof(event_action_t)]={0};
    memcpy(raw,"MR64EV03",8);raw[9]=2;raw[11]=1;
    event_object_t *objects=(event_object_t *)(raw+16);
    objects[0]=(event_object_t){.parent=-1,.instance=-1,.kind=EV_ZONE,
        .flags=EV_ENABLED|EV_HAS_ZONE|EV_INVENTORY,.box={-1,-1,-1,1,1,1}};
    objects[0].lists[EV_ENTER][1]=1;
    objects[1]=(event_object_t){.parent=-1,.instance=-1,.kind=EV_BODY,.flags=EV_ENABLED};
    event_action_t *action=(event_action_t *)(raw+16+2*sizeof(event_object_t));
    *action=(event_action_t){.kind=17,.value=7};events_t e;
    check(events_init(&e,raw,sizeof raw,NULL),"event fixture");
    uint8_t config[32]={0};memcpy(config,"MR64IV01",8);
    put16(config+8,1);put16(config+10,1);put16(config+12,1);config[19]=42;
    put16(config+20,1);put16(config+24,0);put16(config+28,2);put16(config+30,1);
    check(!events_inventory(&e,NULL,0),"missing gate data rejected");
    check(events_inventory(&e,config,sizeof config),"inventory fixture");
    const float in[3]={0},out[3]={3,0,0};
    events_tick(&e,.01f,in);check(!e.points && e.inside[0],"entry without stock blocked");
    events_inventory_collect(&e,1);events_tick(&e,.01f,out);events_tick(&e,.01f,in);
    check(e.inventory_counts[0]==1 && !e.points,"quantity threshold respected");
    events_inventory_collect(&e,1);events_tick(&e,.01f,in);
    check(e.inventory_counts[0]==2 && !e.points,"new stock while inside does not enter again");
    events_tick(&e,.01f,out);events_tick(&e,.01f,in);
    check(e.inventory_counts[0]==1 && e.points==7,"qualifying entry consumes one item");
    events_tick(&e,.01f,in);check(e.points==7 && e.inventory_counts[0]==1,"held occupancy does not retrigger");
    events_tick(&e,.01f,out);events_tick(&e,.01f,in);check(e.points==7,"insufficient remaining stock blocks reentry");
    uint32_t *saved=e.inventory_counts;config[31]=2;
    check(!events_inventory(&e,config,sizeof config) && e.inventory_counts==saved && *saved==1,"malformed load atomic");
    config[31]=0;check(events_inventory(&e,config,sizeof config),"nonconsuming gate fixture");
    events_inventory_collect(&e,1);events_inventory_collect(&e,1);
    events_tick(&e,.01f,out);events_tick(&e,.01f,in);
    check(e.points==14 && e.inventory_counts[0]==2,"nonconsuming threshold preserves stock");
    events_reset(&e);check(!e.inventory_counts[0] && !e.points,"restart clears stock");
    printf("{\"passed\":%s,\"synthetic\":true}\n",failures ? "false":"true");return failures ? 1:0;
}
