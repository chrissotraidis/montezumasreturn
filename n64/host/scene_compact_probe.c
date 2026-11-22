// Lossless zero-masked light records at the two-generation Pak size boundary.
#include "../engine/snapshot.h"
#include "../engine/scene_lights.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifndef MR64_SCENE_COMPACT_EMBEDDED
void bodies_refresh(bodies_t *b){(void)b;}
#endif
static bool compact_frame(void *ctx,const scene_light_def_t *d,float p[3],float n[3],bool *active){
    (void)ctx;memcpy(p,d->position,12);memcpy(n,d->direction,12);*active=true;return true;
}
static void compact_word(uint8_t *p,uint32_t v,unsigned n){for(unsigned k=0;k<n;++k)p[k]=(uint8_t)(v>>(8*(n-k-1)));}
static void compact_crc(uint8_t *p,size_t n){memset(p+12,0,4);compact_word(p+12,snapshot_crc(p,n),4);}
#define CS_CHECK(x) do{if(!(x)){printf("FAIL compact scene line=%d\n",__LINE__);return 1;}}while(0)
static int scene_compact_run(const uint8_t *data,unsigned bytes){
    scene_lights_t scene={0};CS_CHECK(scene_lights_init(&scene,data,bytes,0,7));
    CS_CHECK(scene.count==256 && scene.events==256 && scene.rooms==2);
    bodies_t bodies={0};world_t world={.bodies=&bodies,.room_count=2,.scene_lights=&scene};
    events_t events={.object_count=256};events.enabled=calloc(256,sizeof(bool));events.inside=calloc(256,sizeof(bool));events.counter=calloc(256,sizeof(int32_t));
    CS_CHECK(events.enabled && events.inside && events.counter);
    actors_t actors={0};animations_t animations={0};campaign_t campaign={.lives=3};player_t player={.health=1,.rope=-1};
    snapshot_state_t state={&world,&events,&actors,&animations,&campaign,&player,0x13579bdf};
    static uint8_t saved[SNAPSHOT_MAX],actual[SNAPSHOT_MAX];
    world.scene_lights=NULL;const size_t legacy=snapshot_write(&state,31,actual,sizeof actual);world.scene_lights=&scene;
    CS_CHECK(legacy>SNAPSHOT_HEADER);
    scene_lights_bind_frames(&scene,compact_frame,NULL);CS_CHECK(scene_lights_tick(&scene,.016f) && scene.order.count==256);
    scene.states[0].fraction=-0.0f;scene.states[0].candidate.light.direction[0]=-0.0f;
    const size_t size=snapshot_write(&state,31,saved,sizeof saved);
    CS_CHECK(size>legacy && size<=SNAPSHOT_DENSE_LIMIT && saved[38]==3 && saved[39]==16);
    scene_light_state_t *before=malloc(scene.count*sizeof *before);CS_CHECK(before);memcpy(before,scene.states,scene.count*sizeof *before);
    scene_lights_reset(&scene);CS_CHECK(snapshot_read(&state,saved,size,NULL));
    CS_CHECK(!memcmp(before,scene.states,scene.count*sizeof *before));
    CS_CHECK(snapshot_write(&state,31,actual,sizeof actual)==size && !memcmp(saved,actual,size));
    // Prefix: dimensions/hash/random, zero default source plus kind, order/IDs.
    const size_t record=legacy+16+2+2+2*scene.count;
    CS_CHECK(saved[record+4]==3); // fraction(-0), target(1), omitted rate(+0)
    for(unsigned fault=0;fault<7;++fault){
        memcpy(actual,saved,size);
        switch(fault){
        case 0:actual[record+4]|=128;break; // unused bits in three-value mask
        case 1:compact_word(actual+record+5,0,4);break; // raw +0 is not canonical
        case 2:compact_word(actual+record+5,0x7f800001u,4);break; // signaling NaN
        case 3:actual[record+13]|=128;break; // unused source-mask bit
        case 4:actual[38]=2;break; // compact flag without scene fields
        case 5:actual[38]|=4;break; // unknown extension
        case 6:compact_word(actual+record,256,2);break; // mismatched source event
        }
        compact_crc(actual,size);CS_CHECK(!snapshot_read(&state,actual,size,NULL));
        CS_CHECK(!memcmp(before,scene.states,scene.count*sizeof *before));
        CS_CHECK(snapshot_write(&state,31,actual,sizeof actual)==size && !memcmp(saved,actual,size));
    }
    CS_CHECK(!snapshot_read(&state,saved,size-1,NULL));
    for(unsigned k=0;k<20;++k)CS_CHECK(scene_lights_tick(&scene,.016f));
    const size_t later=snapshot_write(&state,31,actual,sizeof actual);CS_CHECK(later>legacy && later<=SNAPSHOT_DENSE_LIMIT);
    uint8_t *continued=malloc(later);CS_CHECK(continued);memcpy(continued,actual,later);
    CS_CHECK(snapshot_read(&state,saved,size,NULL));for(unsigned k=0;k<20;++k)CS_CHECK(scene_lights_tick(&scene,.016f));
    CS_CHECK(snapshot_write(&state,31,actual,sizeof actual)==later && !memcmp(continued,actual,later));
    // A valid, nonzero-heavy scene must retain its legacy layout if masks
    // would grow it, even when it is too large for the two-generation Pak.
    for(unsigned i=0;i<scene.count;++i){
        scene_light_state_t *v=&scene.states[i];v->fraction=v->target=v->rate=1;
        for(unsigned k=0;k<3;++k){v->candidate.light.position[k]=v->candidate.light.direction[k]=v->color[k]=1;}
        v->candidate.light.intensity=1;
    }
    for(unsigned k=0;k<3;++k)scene.default_light.position[k]=scene.default_light.direction[k]=1;
    scene.default_light.intensity=1;
    const size_t dense=snapshot_write(&state,31,actual,sizeof actual);
    CS_CHECK(dense>SNAPSHOT_DENSE_LIMIT && actual[38]==1 && snapshot_validate(&state,actual,dense,NULL));
    printf("MR64 compact scene lights=%u bytes=%u faults=7 signed_zero=preserved\n",scene.count,(unsigned)size);
    free(continued);free(before);free(events.enabled);free(events.inside);free(events.counter);scene_lights_free(&scene);
    puts("ok compact scene snapshot");return 0;
}
#ifndef MR64_SCENE_COMPACT_EMBEDDED
int main(int argc,char **argv){
    if(argc!=2)return 1;FILE *f=fopen(argv[1],"rb");if(!f)return 1;
    if(fseek(f,0,SEEK_END)){fclose(f);return 1;}long size=ftell(f);rewind(f);if(size<0 || size>262144){fclose(f);return 1;}
    uint8_t *data=malloc((size_t)size);if(!data){fclose(f);return 1;}
    if(fread(data,1,(size_t)size,f)!=(size_t)size){free(data);fclose(f);return 1;}fclose(f);
    int result=scene_compact_run(data,(unsigned)size);free(data);return result;
}
#endif
