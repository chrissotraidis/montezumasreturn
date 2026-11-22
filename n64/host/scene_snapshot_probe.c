// Scene controller persistence; private retail descriptors can use this probe.
#include "../engine/snapshot.h"
#include "../engine/scene_lights.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { uint64_t visible;float offset; } save_frames_t;
static bool save_frame(void *ctx,const scene_light_def_t *d,float p[3],float direction[3],bool *active){
    const save_frames_t *f=ctx;for(unsigned k=0;k<3;++k){p[k]=d->position[k]+f->offset;direction[k]=d->direction[k];}
    *active=(f->visible>>d->home&1)!=0;return true;
}
#ifndef MR64_SCENE_SNAPSHOT_EMBEDDED
void bodies_refresh(bodies_t *b){(void)b;}
#endif
static void save_word(uint8_t *p,uint32_t value,unsigned bytes){for(unsigned i=0;i<bytes;++i)p[i]=(uint8_t)(value>>(8*(bytes-1-i)));}
static void save_checksum(uint8_t *data,size_t size){memset(data+12,0,4);save_word(data+12,snapshot_crc(data,size),4);}
#define SS_CHECK(x) do{if(!(x)){printf("FAIL scene snapshot line=%d\n",__LINE__);return 1;}}while(0)
static int scene_snapshot_run(const uint8_t *data,unsigned bytes){
    scene_lights_t scene={0};SS_CHECK(scene_lights_init(&scene,data,bytes,0,7));
    SS_CHECK(scene.rooms>1 && scene.count>1);
    bodies_t bodies={0};world_t world={.bodies=&bodies,.room_count=(int)scene.rooms,.scene_lights=&scene};
    events_t events={.object_count=(int)scene.events};
    events.enabled=calloc(scene.events,sizeof(bool));events.inside=calloc(scene.events,sizeof(bool));events.counter=calloc(scene.events,sizeof(int32_t));
    SS_CHECK(events.enabled && events.inside && events.counter);
    actors_t actors={0};animations_t animations={0};campaign_t campaign={.lives=3};player_t player={.health=1,.rope=-1};
    snapshot_state_t state={&world,&events,&actors,&animations,&campaign,&player,0x13579bdf};
    static uint8_t saved[SNAPSHOT_MAX],later[SNAPSHOT_MAX],actual[SNAPSHOT_MAX];
    world.scene_lights=NULL;const size_t legacy=snapshot_write(&state,31,actual,sizeof actual);world.scene_lights=&scene;
    SS_CHECK(legacy>SNAPSHOT_HEADER);
    save_frames_t frames={.visible=scene.rooms==64 ? UINT64_MAX : (1ull<<scene.rooms)-1,.offset=3};
    scene_lights_bind_frames(&scene,save_frame,&frames);
    SS_CHECK(scene_lights_tick(&scene,.016f));
    unsigned first=0;while(first<scene.count && (scene.defs[first].flags&SCENE_LIGHT_TEMPLATE))++first;
    SS_CHECK(first<scene.count && scene_lights_fraction(&scene,scene.defs[first].event,0,.5f));
    for(unsigned i=0;i<13;++i)SS_CHECK(scene_lights_tick(&scene,.016f));
    // A SET at the fade target can make the following fraction negative; this
    // valid finite state must survive a save just as it survives the native step.
    SS_CHECK(scene_lights_fraction(&scene,scene.defs[first].event,0,0) && scene_lights_tick(&scene,.016f));
    SS_CHECK(scene.states[first].fraction<0);
    frames.visible&=~(1ull<<scene.defs[first].home);frames.offset=7;
    SS_CHECK(scene_lights_tick(&scene,.016f) && !scene.states[first].candidate.active && scene.order.count>0);
    scene.default_light=(light_point_t){.kind=LIGHT_INFINITE_DIRECTIONAL,.intensity=5,.direction={0,-1,0}};
    const size_t size=snapshot_write(&state,31,saved,sizeof saved);SS_CHECK(size>legacy && saved[38]==1);
    scene_light_state_t *saved_states=malloc(scene.count*sizeof *saved_states);SS_CHECK(saved_states);
    memcpy(saved_states,scene.states,scene.count*sizeof *saved_states);uint32_t random=scene.random;
    frames.visible=scene.rooms==64 ? UINT64_MAX : (1ull<<scene.rooms)-1;
    for(unsigned i=0;i<20;++i)SS_CHECK(scene_lights_tick(&scene,.016f));
    const size_t next=snapshot_write(&state,31,later,sizeof later);SS_CHECK(next>legacy);
    scene_lights_reset(&scene);scene.default_light=(light_point_t){0};
    uint32_t generation=0;SS_CHECK(snapshot_read(&state,saved,size,&generation) && generation==31 && scene.random==random);
    SS_CHECK(!memcmp(scene.states,saved_states,scene.count*sizeof *saved_states));
    SS_CHECK(scene.default_light.intensity==5 && scene.default_light.kind==LIGHT_INFINITE_DIRECTIONAL);
    SS_CHECK(snapshot_write(&state,31,actual,sizeof actual)==size && !memcmp(actual,saved,size));
    for(unsigned i=0;i<20;++i)SS_CHECK(scene_lights_tick(&scene,.016f));
    SS_CHECK(snapshot_write(&state,31,actual,sizeof actual)==next && !memcmp(actual,later,next));
    const unsigned saved_count=(unsigned)saved[legacy+45]<<8|saved[legacy+46];
    const size_t record=legacy+47+2*saved_count;
    size_t cursor=record,key_clock=0,key_color=0;float key_period=0;
    for(unsigned i=0;i<scene.count;++i){
        const scene_light_def_t *d=&scene.defs[i];cursor+=56;
        if(d->flags&SCENE_LIGHT_FLICKER)cursor+=8;
        if(d->program)for(unsigned n=0;n<d->program->count;++n){
            const light_color_node_t *node=&d->program->nodes[n];
            if(node->kind==LIGHT_COLOR_KEY){if(!key_clock){key_clock=cursor;key_period=node->data.keys.period;key_color=cursor+4;}cursor+=4;}
            cursor+=12;
            if(node->kind==LIGHT_COLOR_CHANNEL)for(unsigned k=0;k<3;++k)if(node->a>>k&1)cursor+=8;
        }
    }
    SS_CHECK(cursor==size && key_clock);
    for(unsigned fault=0;fault<13;++fault){
        memcpy(actual,saved,size);
        switch(fault){
        case 0:actual[38]=0;break;
        case 1:save_word(actual+legacy,0,2);break;
        case 2:actual[legacy+4]^=1;break;
        case 3:actual[legacy+8]^=1;break;
        case 4:actual[legacy+44]=5;break;
        case 5:save_word(actual+legacy+45,scene.count+1,2);break;
        case 6:save_word(actual+legacy+47,scene.count,2);break;
        case 7:actual[record+2]=2;break;
        case 8:actual[record+2]^=1;break;
        case 9:actual[record+3]=2;break;
        case 10:save_word(actual+record+4,0x7f800001u,4);break;
        case 11:save_word(actual+record+8,0xbf800000u,4);break;
        case 12:save_word(actual+record+28,0x7fc00000u,4);break;
        }
        save_checksum(actual,size);SS_CHECK(!snapshot_read(&state,actual,size,NULL));
        SS_CHECK(snapshot_write(&state,31,actual,sizeof actual)==next && !memcmp(actual,later,next));
    }
    for(unsigned fault=0;fault<4;++fault){
        memcpy(actual,saved,size);
        if(fault==0){uint32_t bits;memcpy(&bits,&key_period,4);save_word(actual+key_clock,bits,4);}
        if(fault==1)save_word(actual+key_clock,0xbf800000u,4);
        if(fault==2)save_word(actual+key_clock,0x7f800001u,4);
        if(fault==3)save_word(actual+key_color,0x7f800000u,4);
        save_checksum(actual,size);SS_CHECK(!snapshot_read(&state,actual,size,NULL));
        SS_CHECK(snapshot_write(&state,31,actual,sizeof actual)==next && !memcmp(actual,later,next));
    }
    world.scene_lights=NULL;SS_CHECK(!snapshot_validate(&state,saved,size,NULL));world.scene_lights=&scene;
    SS_CHECK(!snapshot_read(&state,saved,size-1,NULL));
    printf("MR64 scene snapshot lights=%u bytes=%u extra=%u faults=17\n",scene.count,(unsigned)size,(unsigned)(size-legacy));
    free(saved_states);free(events.enabled);free(events.inside);free(events.counter);scene_lights_free(&scene);
    puts("ok scene snapshot");return 0;
}
#ifndef MR64_SCENE_SNAPSHOT_EMBEDDED
int main(int argc,char **argv){
    if(argc!=2)return 1;FILE *f=fopen(argv[1],"rb");if(!f)return 1;
    if(fseek(f,0,SEEK_END)){fclose(f);return 1;}long size=ftell(f);rewind(f);if(size<0 || size>262144){fclose(f);return 1;}
    uint8_t *data=malloc((size_t)size);if(!data){fclose(f);return 1;}if(fread(data,1,(size_t)size,f)!=(size_t)size){free(data);fclose(f);return 1;}fclose(f);
    int result=scene_snapshot_run(data,(unsigned)size);free(data);return result;
}
#endif
