// Replay independent original actor getters and child frame samples. This
// component feeds observed actor movement rather than simulating the boss AI.
#include "../engine/scene_light_frames.h"
#include "../engine/factories.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK_LIGHT(test) do {if(!(test)){printf("Halls light check failed at line %d\n",__LINE__);return false;}} while(0)
static uint32_t word32(const uint8_t *p) {
    return (uint32_t)p[0]<<24|(uint32_t)p[1]<<16|(uint32_t)p[2]<<8|p[3];
}
static float float32(const uint8_t *p) {
    uint32_t bits=word32(p);
    float value;
    memcpy(&value,&bits,4);
    return value;
}
static bool check_halls_light(const uint8_t *data,unsigned size,const uint8_t *trace,unsigned bytes) {
    scene_lights_t scene={0};
    CHECK_LIGHT(scene_lights_init(&scene,data,size,0,716));
    CHECK_LIGHT(bytes>=12);
    const bool normal=!memcmp(trace,"MR64HP03",8);
    const bool observed=normal || !memcmp(trace,"MR64HP02",8);
    CHECK_LIGHT(observed || !memcmp(trace,"MR64HP01",8));
    const unsigned stride=observed ? 48 : 28, row_size=4+2*stride;
    CHECK_LIGHT(scene.count==2 && scene.events==(observed ? 6u : 4u) && scene.rooms==1);
    unsigned ticks=word32(trace+8);
    const unsigned header=observed ? 76 : 12;
    CHECK_LIGHT(ticks && bytes>=header && (bytes-header)%row_size==0 && ticks==(bytes-header)/row_size);
    event_object_t object[6]={0};
    object_instance_t inst[4]={0};
    body_t body[4]={0};
    bool enabled[6]={0},inside[6]={0};
    int32_t counter[6]={0};
    for(int i=0;i<4;++i){
        const bool child=(i%2)!=0;
        object[i]=(event_object_t){.instance=i,.parent=child ? i-1 : -1,.flags=EV_TEMPLATE|EV_ENABLED};
        body[i].inst=&inst[i];
        if(child)memcpy(inst[i].position,scene.defs[i/2].position,sizeof inst[i].position);
        for(int j=0;j<3;++j){
            inst[i].scale[j]=1;
            inst[i].body_basis[j*4]=1;
            body[i].place.r[j*4]=body[i].now.r[j*4]=1;
            body[i].now.t[j]=999;
        }
    }
    bodies_t bodies={.list=body,.count=4,.room_count=1};
    uint16_t targets[]={1,3};
    event_action_t fade={.kind=1,.message_count=1,.target_count=2,.messages={{5,13}}};
    event_light_message_t parameter={.action=0,.slot=0,.fraction=.5f,.period=.5f};
    events_t events={.objects=object,.object_count=(int)scene.events,.bodies=&bodies,.enabled=enabled,.inside=inside,.counter=counter,
                     .actions=&fade,.action_count=1,.targets=targets,.target_count=2,.light_messages=&parameter,.light_message_count=1};
    factories_t factories={0};
    actor_t actor[2]={0};
    actor_def_t definition[2]={0};
    actors_t actors={.list=actor,.count=2};
    animations_t animations={0};
    level_room_t bounds={.min={-500,-500,-500},.max={500,500,500}};
    world_t world={.bodies=&bodies,.rooms=&bounds,.room_count=1};
    if(observed){
        uint8_t encoded[120]="MR64FC02";encoded[9]=2;
        for(unsigned i=0;i<2;++i){
            // A distinct, enabled producer event reserves each dormant actor.
            object[4+i]=(event_object_t){.instance=2*i,.parent=-1,.flags=EV_ENABLED};
            enabled[4+i]=true;counter[4+i]=1;
            definition[i]=(actor_def_t){.event=2*i,.room=0,.flags=ACTOR_TEMPLATE,.kind=ACTOR_FLYER};
            actor[i].def=&definition[i];encoded[17+52*i]=4+i;encoded[19+52*i]=i;
        }
        CHECK_LIGHT(factories_init(&factories,encoded,sizeof encoded,&world,&events,&actors,&animations));
    }
    scene_light_frames_t frames={0};
    CHECK_LIGHT(scene_lights_bind_bodies(&scene,&frames,&events) && scene_lights_bind_messages(&scene,&events));
    int room=0;CHECK_LIGHT(scene_light_frames_visible(&frames,&room,1));
    scene_light_state_t initial[2];
    memcpy(initial,scene.states,sizeof initial);
    // A common target broadcast cannot start a fade in either dormant slot.
    CHECK_LIGHT(events_queue_action(&events,0) && !events.light_failed && !memcmp(initial,scene.states,sizeof initial));
    unsigned births[2]={0},samples[2]={0},active_samples[2]={0},previous[2]={0};
    unsigned commands[2]={0};float max_error=0;
    for(unsigned tick=0;tick<ticks;++tick){
        const uint8_t *row=trace+header+row_size*tick;
        const float dt=float32(row);
        for(unsigned i=0;i<2;++i){
            const uint8_t *sample=row+4+stride*i;
            unsigned state=word32(sample);
            CHECK_LIGHT(state<=2);
            if(previous[i] && !state){
                actor[i].alive=false;
                events_tree(&events,2*i,false);
                CHECK_LIGHT(!events.light_failed && !memcmp(&initial[i],&scene.states[i],sizeof initial[i]));
            }
            if(state)for(unsigned k=0;k<3;++k)body[2*i].now.t[k]=float32(sample+4+4*k);
            if(observed){
                const unsigned command=word32(sample+28);
                CHECK_LIGHT(command<=4);
                if(!previous[i] && state)events.factory_message(events.factory_ctx,4+i,8);
                if(command){
                    // Real dispatch on the measured command tick. No observed
                    // fraction or rate enters the running scene state.
                    const uint8_t *authored=trace+12+32*i+8*(command-1);
                    fade.first_target=i;fade.target_count=1;
                    parameter.fraction=float32(authored);parameter.period=float32(authored+4);
                    CHECK_LIGHT(events_queue_action(&events,0) && !events.light_failed);
                    ++commands[i];
                }
            }
        }
        CHECK_LIGHT(scene_lights_tick(&scene,dt));
        if(observed)CHECK_LIGHT(factories_tick(&factories));
        unsigned active=0;
        for(unsigned i=0;i<2;++i){
            const uint8_t *sample=row+4+stride*i;
            unsigned state=word32(sample);
            if(state && !previous[i]){
                CHECK_LIGHT(state==1);
                ++births[i];
                if(observed){
                    CHECK_LIGHT(actor[i].alive && actor[i].generation==births[i]);
                } else {
                    events_tree(&events,2*i,true);
                    CHECK_LIGHT(!events.light_failed && !memcmp(&initial[i],&scene.states[i],sizeof initial[i]));
                    // Synthetic fraction challenge across every reuse of the
                    // original color/flicker definitions. Both will be retired
                    // with a nondefault controller state.
                    CHECK_LIGHT(events_queue_action(&events,0) && scene.states[i].fading);
                }
            }
            CHECK_LIGHT(scene.states[i].candidate.active==(state==2));
            if(state)++samples[i];
            if(state==2){
                ++active;++active_samples[i];
                for(unsigned k=0;k<3;++k)
                    CHECK_LIGHT(scene.states[i].candidate.light.position[k]==float32(sample+16+4*k));
                if(!observed && previous[i]==1){
                    const float expected=initial[i].fraction+(.5f-initial[i].fraction)*2*dt;
                    CHECK_LIGHT(fabsf(scene.states[i].fraction-expected)<1e-6f);
                }
            }
            if(observed && state){
                const scene_light_state_t *s=&scene.states[i];
                CHECK_LIGHT(s->fading==(bool)word32(sample+32));
                CHECK_LIGHT(s->target==float32(sample+40));
                const float error=fmaxf(fabsf(s->fraction-float32(sample+36)),fabsf(s->rate-float32(sample+44)));
                CHECK_LIGHT(error<1e-6f);
                max_error=fmaxf(max_error,error);
            }
            previous[i]=state;
        }
        CHECK_LIGHT(scene.order.count==active && !events.light_failed);
    }
    CHECK_LIGHT(births[0]==(normal ? 3u : 4u) && births[1]==births[0]);
    CHECK_LIGHT(samples[0]==(normal ? 1029u : 2451u) && samples[1]==(normal ? 1355u : 1820u));
    printf("Halls lights generations=%u/%u positions=%u/%u active_and_births=%u/%u ticks=%u\n",
           births[0],births[1],active_samples[0],active_samples[1],samples[0],samples[1],ticks);
    if(observed){
        CHECK_LIGHT(commands[0]==(normal ? 12u : 16u) && commands[1]==(normal ? 10u : 15u) && factories.produced==births[0]+births[1] && !factories.rejected);
        printf("Halls measured fades commands=%u/%u samples=%u peak_error=%.9g produced=%u\n",
               commands[0],commands[1],samples[0]+samples[1],max_error,(unsigned)factories.produced);
        free(factories.list);
    }
    scene_lights_free(&scene);return true;
}
#ifndef MR64_HALLS_LIGHT_EMBEDDED
static uint8_t *read_blob(const char *path,unsigned *size){
    FILE *file=fopen(path,"rb");
    if(!file || fseek(file,0,SEEK_END))return NULL;
    long length=ftell(file);rewind(file);
    uint8_t *data=length>0 ? malloc((size_t)length) : NULL;
    if(!data || fread(data,1,(size_t)length,file)!=(size_t)length)return NULL;
    fclose(file);*size=(unsigned)length;return data;
}
int main(int argc,char **argv){
    if(argc!=3)return 2;
    unsigned size=0,bytes=0;
    uint8_t *data=read_blob(argv[1],&size),*trace=read_blob(argv[2],&bytes);
    return data && trace && check_halls_light(data,size,trace,bytes) ? 0 : 1;
}
#endif
