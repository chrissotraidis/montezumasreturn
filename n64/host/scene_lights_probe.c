// Decoder and scene lifecycle checks with diagnostic frame ownership.
#include "../engine/scene_lights.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef struct { unsigned room,fail;bool active;float offset; } frames_t;
static bool scene_probe_frame(void *ctx,const scene_light_def_t *d,float p[3],float direction[3],bool *active){
    const frames_t *f=ctx;if(f->fail==d->event)return false;
    for(unsigned k=0;k<3;++k){p[k]=d->position[k]+f->offset;direction[k]=d->direction[k];}
    *active=f->active && d->home==f->room;return true;
}
static bool scene_probe_external(void *ctx,unsigned id,light_candidate_t *candidate){
    (void)id;const frames_t *f=ctx;*candidate=(light_candidate_t){.light={.intensity=7},.home=(int)f->room,.active=true};return true;
}
#define SCHECK(x) do{if(!(x)){printf("FAIL scene lights line=%d\n",__LINE__);scene_lights_free(&scene);return 2;}}while(0)
static int scene_lights_run(uint8_t *data,unsigned size){
    scene_lights_t scene={0};SCHECK(scene_lights_init(&scene,data,size,2,1));
    SCHECK(scene.count>=2 && !scene_lights_tick(&scene,.016f));
    unsigned first=0,last=0;while(first<scene.count && (scene.defs[first].flags&SCENE_LIGHT_TEMPLATE))++first;
    for(unsigned i=0;i<scene.count;++i)if(!(scene.defs[i].flags&SCENE_LIGHT_TEMPLATE))last=i;
    SCHECK(first<scene.count && last>first);
    frames_t frames={.room=scene.defs[first].home,.fail=0xffff,.active=true};scene_lights_bind_frames(&scene,scene_probe_frame,&frames);
    const light_color_state_t initial_program=scene.states[first].program;
    SCHECK(scene_lights_prime(&scene) && scene.random==1 && !memcmp(&initial_program,&scene.states[first].program,sizeof initial_program));
    SCHECK(scene_lights_tick(&scene,.016f) && scene.order.count>0);
    light_point_t selected[8];unsigned count=0;SCHECK(scene_lights_select(&scene,(int)frames.room,NULL,NULL,selected,&count));
    const unsigned initial_count=count;const float start=scene.states[first].fraction;
    scene_light_state_t *saved=malloc(scene.count*sizeof *saved);SCHECK(saved);memcpy(saved,scene.states,scene.count*sizeof *saved);
    const uint32_t seed=scene.random;const unsigned order_count=scene.order.count;uint16_t saved_ids[SCENE_LIGHT_MAX+2];memcpy(saved_ids,scene.order.ids,order_count*sizeof *saved_ids);
    frames.fail=scene.defs[last].event;frames.offset=3;
    SCHECK(!scene_lights_tick(&scene,.016f) && scene.random==seed && scene.order.count==order_count && !memcmp(saved,scene.states,scene.count*sizeof *saved) && !memcmp(saved_ids,scene.order.ids,order_count*sizeof *saved_ids));
    frames.fail=0xffff;frames.offset=0;
    SCHECK(scene_lights_fraction(&scene,scene.defs[first].event,0,.5f));frames.active=false;
    const float fraction=scene.states[first].fraction;const light_color_state_t program=scene.states[first].program;
    SCHECK(scene_lights_tick(&scene,.1f) && !scene.order.count && scene.random==seed && scene.states[first].fraction==fraction && !memcmp(&program,&scene.states[first].program,sizeof program));
    memcpy(saved,scene.states,scene.count*sizeof *saved);
    SCHECK(scene_lights_tick(&scene,.016f) && !memcmp(saved,scene.states,scene.count*sizeof *saved) && scene.random==seed);
    frames.fail=scene.defs[last].event;
    SCHECK(!scene_lights_tick(&scene,.016f) && !memcmp(saved,scene.states,scene.count*sizeof *saved) && scene.random==seed);
    frames.fail=0xffff;
    frames.active=true;SCHECK(scene_lights_tick(&scene,.25f));
    SCHECK(fabsf(scene.states[first].fraction-start*.5f)<.00001f);
    SCHECK(scene_lights_fraction(&scene,scene.defs[first].event,0,0) && scene.states[first].fading);
    SCHECK(scene_lights_tick(&scene,.25f) && scene.states[first].fraction<0 && scene.states[first].candidate.light.intensity<=0);
    SCHECK(scene_lights_fraction(&scene,scene.defs[first].event,start,0) && scene.states[first].fading);
    SCHECK(scene_lights_tick(&scene,.25f) && fabsf(scene.states[first].fraction-start*.5f)<.00001f);
    SCHECK(scene_lights_tick(&scene,.25f) && scene.states[first].fraction==0 && !scene.states[first].fading);
    SCHECK(!scene_lights_fraction(&scene,scene.defs[first].event,-1,0));
    SCHECK(lights_order_set(&scene.order,scene.count,true));
    count=99;SCHECK(!scene_lights_select(&scene,(int)frames.room,NULL,NULL,selected,&count) && count==99);
    SCHECK(scene_lights_select(&scene,(int)frames.room,scene_probe_external,&frames,selected,&count));
    scene.default_light.intensity=9;
    scene_lights_reset(&scene);SCHECK(scene.order.count==1 && scene.order.ids[0]==scene.count && scene.random==1 && scene.default_light.intensity==0);
    for(unsigned i=0;i<scene.count;++i)SCHECK(!scene.states[i].candidate.active && scene.states[i].fraction==scene.defs[i].fraction);
    for(unsigned fault=0;fault<4;++fault){
        const unsigned offset=fault==0 ? 14 : fault==1 ? 40 : fault==2 ? 112 : 22;uint8_t previous[4];memcpy(previous,data+offset,4);
        if(fault==0)data[offset]=1;
        if(fault==1){data[offset]=0x7f;data[offset+1]=0x80;data[offset+2]=0;data[offset+3]=1;}
        if(fault==2)memset(data+offset,0,4);
        if(fault==3)data[offset]=0xff;
        scene_lights_t invalid={.count=77};SCHECK(!scene_lights_init(&invalid,data,size,2,1) && invalid.count==77 && !invalid.defs);
        memcpy(data+offset,previous,4);
    }
    printf("MR64SCENE count=%u rooms=%u events=%u selected=%u\n",scene.count,scene.rooms,scene.events,initial_count);
    free(saved);scene_lights_free(&scene);printf("ok scene lights\n");return 0;
}
#ifndef MR64_SCENE_EMBEDDED
int main(int argc,char **argv){
    if(argc!=2)return 1;FILE *f=fopen(argv[1],"rb");if(!f)return 1;
    if(fseek(f,0,SEEK_END)){fclose(f);return 1;}long length=ftell(f);rewind(f);if(length<0 || length>262144){fclose(f);return 1;}
    uint8_t *data=malloc((size_t)length);if(!data){fclose(f);return 1;}
    const size_t size=fread(data,1,(size_t)length,f);fclose(f);int result=size==(size_t)length ? scene_lights_run(data,(unsigned)size):1;free(data);return result;
}
#endif
