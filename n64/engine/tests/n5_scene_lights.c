#include "../harness.h"
#include "../bodies.h"
#include <stdio.h>
#define MR64_SCENE_EMBEDDED 1
#define printf debugf
#include "../../host/scene_lights_probe.c"
#undef printf
#define MR64_SCENE_SNAPSHOT_EMBEDDED 1
#define printf debugf
#define puts(s) debugf("%s\n",s)
#include "../../host/scene_snapshot_probe.c"
#undef puts
#undef printf
#include "scene_light_frames_fixture.h"
// Exercise the normal object loader with the converter's retained frames.
// This checks initialization/binding, not normal light update phase/activity.
static bool retained_frames(const uint8_t *lights,unsigned light_size){
    scene_lights_t scene={0};
    if(!scene_lights_init(&scene,lights,light_size,0,1))return false;
    int frame_size;
    uint8_t *frames=asset_load("rom:/frames.bin",&frame_size);
    if(!frames || frame_size<16 || memcmp(frames,"MR64LF01",8))return false;
    unsigned count=(unsigned)frames[8]<<8|frames[9],events=(unsigned)frames[10]<<8|frames[11];
    if(count!=scene.count || events!=scene.events || frame_size!=16+4*(int)count ||
       frames[12] || frames[13] || frames[14] || frames[15])return false;
    light_frame_fixture_t fixture;
    if(!light_frame_fixture(&scene,&fixture))return false;
    const bodies_t bodies=fixture.bodies;
    for(unsigned i=0;i<count;++i){
        const uint8_t *p=frames+16+4*i;
        unsigned event=(unsigned)p[0]<<8|p[1],instance=(unsigned)p[2]<<8|p[3];
        if(event!=scene.defs[i].event || instance>=(unsigned)bodies.count)return false;
        const body_t *b=&bodies.list[instance];
        if(b->inst->room!=scene.defs[i].home || b->tri_count || b->sphere)return false;
        for(unsigned k=0;k<3;++k){
            if(!isfinite(b->now.t[k]) || b->inst->position[k]!=scene.defs[i].position[k])return false;
            if(!b->parent && b->now.t[k]!=scene.defs[i].position[k])return false;
        }
        for(unsigned k=0;k<9;++k)if(!isfinite(b->now.r[k]))return false;
    }
    for(unsigned room=0;room<scene.rooms;++room){
        const int seen=(int)room;
        if(!scene_light_frames_visible(&fixture.frames,&seen,1) || !scene_lights_tick(&scene,.016f))return false;
    }
    if(!scene_light_frames_visible(&fixture.frames,NULL,0) || !scene_lights_tick(&scene,.016f) || scene.order.count)return false;
    // Budget the real body/event registry component, without inventing actors
    // or claiming a complete retail/Pak checkpoint budget.
    fixture.events.inside=calloc(scene.events,sizeof(bool));fixture.events.counter=calloc(scene.events,sizeof(int32_t));
    if(!fixture.events.inside || !fixture.events.counter)return false;
    world_t world={.bodies=&fixture.bodies,.room_count=(int)scene.rooms,.scene_lights=&scene};
    actors_t actors={0};animations_t animations={0};campaign_t campaign={.lives=3};player_t player={.health=1,.rope=-1};
    snapshot_state_t state={&world,&fixture.events,&actors,&animations,&campaign,&player,0x31415926};
    static uint8_t saved[SNAPSHOT_MAX];const size_t size=snapshot_write(&state,1,saved,sizeof saved);
    if(!size || !snapshot_validate(&state,saved,size,NULL))return false;
    debugf("MR64 real light/body/event snapshot bytes=%u\n",(unsigned)size);
    debugf("MR64 retained light frames=%u bodies=%d\n",count,bodies.count);
    scene_lights_free(&scene);
    return true;
}
int main(void){
    harness_init("scene light lifecycle");dfs_init(DFS_DEFAULT_LOCATION);
    int size;uint8_t *data=asset_load("rom:/lights.bin",&size);
    if(!data || size<0)harness_done("fail scene light asset");
    if(!retained_frames(data,(unsigned)size))harness_done("fail retained light frames");
    if(scene_snapshot_run(data,(unsigned)size))harness_done("fail scene light snapshot");
    harness_done(scene_lights_run(data,(unsigned)size) ? "fail scene light lifecycle":"ok scene light lifecycle");
}
