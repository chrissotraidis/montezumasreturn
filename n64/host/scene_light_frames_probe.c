#include "scene_light_frames.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define REQUIRE(x) do{if(!(x)){printf("failed line %d\n",__LINE__);return 1;}}while(0)
int main(int argc,char **argv){
    REQUIRE(argc==2);FILE *f=fopen(argv[1],"rb");REQUIRE(f);
    REQUIRE(!fseek(f,0,SEEK_END));long size=ftell(f);REQUIRE(size>0);rewind(f);
    uint8_t *data=malloc((size_t)size);REQUIRE(data && fread(data,1,(size_t)size,f)==(size_t)size);fclose(f);
    scene_lights_t scene={0};REQUIRE(scene_lights_init(&scene,data,(unsigned)size,0,1));free(data);
    REQUIRE(scene.count==3 && scene.events==3 && scene.rooms==2);
    object_instance_t inst[3]={0};body_t body[3]={0};event_object_t object[3]={0};bool enabled[3]={true,true,true};
    for(unsigned i=0;i<3;++i){
        const scene_light_def_t *d=&scene.defs[i];
        inst[i].room=(int16_t)d->home;
        memcpy(inst[i].position,d->position,12);memcpy(inst[i].scale,d->scale,12);
        inst[i].body_basis[0]=inst[i].body_basis[4]=inst[i].body_basis[8]=1;
        body[i].inst=&inst[i];body[i].enabled=true;
        body[i].now.r[0]=body[i].now.r[4]=body[i].now.r[8]=1;
        body[i].place.r[0]=inst[i].scale[0];body[i].place.r[4]=inst[i].scale[1];body[i].place.r[8]=inst[i].scale[2];
        memcpy(body[i].now.t,d->position,12);body[i].before=body[i].now;
        object[i]=(event_object_t){.parent=i==1 ? 0 : -1,.instance=(int16_t)i,.room=(int16_t)d->home};
    }
    bodies_t bodies={.list=body,.count=3,.room_count=2};events_t events={.objects=object,.object_count=3,.bodies=&bodies,.enabled=enabled};
    scene_light_frames_t frames={0};REQUIRE(scene_lights_bind_bodies(&scene,&frames,&events));
    REQUIRE(scene_lights_tick(&scene,.016f) && scene.order.count==0);
    const int room=0;REQUIRE(scene_light_frames_visible(&frames,&room,1));
    REQUIRE(scene_lights_tick(&scene,.016f) && scene.order.count==2);
    // A completed pose advances now while before retains the old position.
    body[1].now.t[0]=60;body[1].now.t[1]=2;body[1].now.t[2]=70;
    const float basis[9]={0,-3,0,2,0,0,0,0,4};memcpy(body[1].now.r,basis,sizeof basis);
    REQUIRE(scene_lights_tick(&scene,.016f));
    REQUIRE(scene.states[1].candidate.light.position[0]==60 && body[1].before.t[0]!=60);
    REQUIRE(fabsf(scene.states[1].candidate.light.direction[0]+1)<1e-6 && scene.states[1].candidate.light.direction[1]==0);
    // Parent disable hides the child and preserves its controller state.
    enabled[0]=false;scene_light_state_t saved=scene.states[1];
    REQUIRE(scene_lights_tick(&scene,.016f) && scene.order.count==0);
    saved.candidate.active=false;REQUIRE(!memcmp(&saved,&scene.states[1],sizeof saved));
    enabled[0]=true;REQUIRE(scene_lights_tick(&scene,.016f) && scene.order.count==2);
    // A zero point-light direction must still reject an invalid current basis.
    scene_light_state_t guarded[3];memcpy(guarded,scene.states,sizeof guarded);uint32_t guarded_random=scene.random;
    body[0].now.r[0]=NAN;
    REQUIRE(!scene_lights_tick(&scene,.016f) && !memcmp(guarded,scene.states,sizeof guarded) && scene.random==guarded_random);
    body[0].now.r[0]=1;
    const int bad=2;uint64_t visible=frames.seen;
    REQUIRE(!scene_light_frames_visible(&frames,&bad,1) && frames.seen==visible);
    REQUIRE(!scene_light_frames_visible(&frames,NULL,1) && frames.seen==visible);
    // Inherited additional room masks activate a body outside its home room.
    body[1].also=2;const int other=1;REQUIRE(scene_light_frames_visible(&frames,&other,1));
    REQUIRE(scene_lights_tick(&scene,.016f) && scene.order.count==2);
    REQUIRE(!scene.states[0].candidate.active && scene.states[1].candidate.active && scene.states[2].candidate.active);
    scene_light_frames_t original=frames;scene_light_frame_t callback=scene.frame;void *ctx=scene.frame_ctx;
    inst[1].path_count=1;
    REQUIRE(!scene_lights_bind_bodies(&scene,&frames,&events) && !memcmp(&original,&frames,sizeof frames) && scene.frame==callback && scene.frame_ctx==ctx);
    inst[1].path_count=0;memcpy(inst[1].scale,scene.defs[1].scale,12);
    body[1].place.r[0]=0;
    REQUIRE(!scene_lights_bind_bodies(&scene,&frames,&events) && !memcmp(&original,&frames,sizeof frames));
    body[1].place.r[0]=inst[1].scale[0];
    // Own local rotation must not rotate LIGHT_DIR a second time. With an
    // identity parent, removing a rotated/scaled placement yields identity.
    inst[1].rotation[2]=1.57079632679f;
    memcpy(body[1].place.r,basis,sizeof basis);memcpy(body[1].now.r,basis,sizeof basis);
    REQUIRE(scene_lights_bind_bodies(&scene,&frames,&events));
    REQUIRE(scene_light_frames_visible(&frames,&room,1) && scene_lights_tick(&scene,.016f));
    REQUIRE(fabsf(scene.states[1].candidate.light.direction[0])<1e-6 && fabsf(scene.states[1].candidate.light.direction[1]-1)<1e-6);
    const float parent_turn[9]={-2,0,0,0,-3,0,0,0,4};memcpy(body[1].now.r,parent_turn,sizeof parent_turn);
    REQUIRE(scene_lights_tick(&scene,.016f) && fabsf(scene.states[1].candidate.light.direction[0]+1)<1e-6);
    // Native HDKEE point lights carry a geometry-only BODY_ROTATION. It must
    // not rotate or displace their point, while invalid bases still reject.
    const float geometry_turn[9]={0,0,-1,0,1,0,1,0,0};
    memcpy(inst[0].body_basis,geometry_turn,sizeof geometry_turn);
    REQUIRE(scene.defs[0].kind==LIGHT_POINT && scene_lights_bind_bodies(&scene,&frames,&events));
    REQUIRE(scene_light_frames_visible(&frames,&room,1) && scene_lights_tick(&scene,.016f));
    REQUIRE(!memcmp(scene.states[0].candidate.light.position,body[0].now.t,12));
    original=frames;inst[0].body_basis[0]=NAN;
    REQUIRE(!scene_lights_bind_bodies(&scene,&frames,&events) && !memcmp(&original,&frames,sizeof frames));
    inst[0].body_basis[0]=0;
    memcpy(inst[1].body_basis,geometry_turn,sizeof geometry_turn);
    REQUIRE(scene.defs[1].kind!=LIGHT_POINT && !scene_lights_bind_bodies(&scene,&frames,&events) && !memcmp(&original,&frames,sizeof frames));
    memset(inst[1].body_basis,0,sizeof inst[1].body_basis);
    inst[1].body_basis[0]=inst[1].body_basis[4]=inst[1].body_basis[8]=1;
    object[0].parent=1;
    REQUIRE(!scene_lights_bind_bodies(&scene,&frames,&events));
    scene_light_state_t state[3];memcpy(state,scene.states,sizeof state);uint32_t random=scene.random;
    REQUIRE(!scene_lights_tick(&scene,.016f) && !memcmp(state,scene.states,sizeof state) && scene.random==random);
    scene_lights_free(&scene);puts("ok normal scene light body binding");return 0;
}
