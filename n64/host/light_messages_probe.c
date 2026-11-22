// Compiled message parameters through the ordinary immediate/delayed dispatcher.
#include "../engine/scene_light_frames.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static void message_swap2(void *p){uint8_t *b=p,t=b[0];b[0]=b[1];b[1]=t;}
static void message_swap4(void *p){uint8_t *b=p,t=b[0];b[0]=b[3];b[3]=t;t=b[1];b[1]=b[2];b[2]=t;}
static void message_host_order(uint8_t *data){
#if __BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__
    unsigned objects=(unsigned)data[8]<<8|data[9],actions=(unsigned)data[10]<<8|data[11],targets=(unsigned)data[12]<<8|data[13];
    event_object_t *o=(event_object_t *)(data+16);
    for(unsigned i=0;i<objects;++i){
        message_swap4(&o[i].id);message_swap2(&o[i].room);message_swap2(&o[i].parent);message_swap2(&o[i].instance);
        for(unsigned k=0;k<3;++k)message_swap4(&o[i].pos[k]);
        for(unsigned k=0;k<6;++k)message_swap4(&o[i].box[k]);
        message_swap4(&o[i].counter);message_swap4(&o[i].damage);
        for(unsigned k=0;k<EV_LISTS;++k){message_swap2(&o[i].lists[k][0]);message_swap2(&o[i].lists[k][1]);}
    }
    event_action_t *a=(event_action_t *)(o+objects);
    for(unsigned i=0;i<actions;++i){
        message_swap4(&a[i].delay);message_swap4(&a[i].condition);message_swap4(&a[i].value);
        message_swap2(&a[i].first_target);message_swap2(&a[i].target_count);
    }
    uint16_t *t=(uint16_t *)(a+actions);for(unsigned i=0;i<targets;++i)message_swap2(&t[i]);
#else
    (void)data;(void)message_swap2;(void)message_swap4;
#endif
}
static bool message_frame(void *ctx,const scene_light_def_t *d,float p[3],float direction[3],bool *active){
    memcpy(p,d->position,12);memcpy(direction,d->direction,12);*active=*(bool *)ctx;return true;
}
#define MCHECK(x) do{if(!(x)){printf("FAIL light messages line=%d\n",__LINE__);return 1;}}while(0)
static int light_messages_run(uint8_t *events_data,unsigned events_size,uint8_t *parameters,unsigned parameter_size,uint8_t *light_data,unsigned light_size,bool validate_only){
    MCHECK(events_size>=16 && !memcmp(events_data,"MR64EV03",8));
    unsigned objects=(unsigned)events_data[8]<<8|events_data[9],actions=(unsigned)events_data[10]<<8|events_data[11],targets=(unsigned)events_data[12]<<8|events_data[13];
    MCHECK(events_size==16+80*objects+28*actions+2*targets);message_host_order(events_data);
    events_t events={0};MCHECK(events_init(&events,events_data,(int)events_size,NULL));
    scene_lights_t scene={0};MCHECK(scene_lights_init(&scene,light_data,light_size,0,1));
    MCHECK(!events_light_messages(&events,NULL,0));
    MCHECK(events_light_messages(&events,parameters,(int)parameter_size));
    MCHECK(scene_lights_bind_messages(&scene,&events));
    if(!validate_only){
        MCHECK(objects==2 && actions==3 && scene.count==1 && events.light_message_count==3);
        bool active=true;scene_lights_bind_frames(&scene,message_frame,&active);
        const float inside[3]={0,0,0};events_tick(&events,0,inside);
        MCHECK(!events.light_failed && events.pending_count==2 && scene.states[0].fraction==.25f);
        const float outside[3]={100,100,100};events_tick(&events,.1f,outside);
        MCHECK(!events.light_failed && events.pending_count==1 && scene.states[0].fading && scene.states[0].target==1);
        MCHECK(scene_lights_tick(&scene,.1f) && fabsf(scene.states[0].fraction-.4f)<1e-6);
        events_tick(&events,.1f,outside);
        MCHECK(!events.light_failed && events.pending_count==0 && scene.states[0].fraction==.5f && scene.states[0].fading);
        active=false;MCHECK(scene_lights_tick(&scene,.25f) && scene.states[0].fraction==.5f);
        active=true;MCHECK(scene_lights_tick(&scene,.1f) && fabsf(scene.states[0].fraction-.65f)<1e-6);
        MCHECK(scene_lights_tick(&scene,.5f) && scene.states[0].fraction==1 && !scene.states[0].fading);
        event_light_message_t *saved=events.light_messages;
        for(unsigned fault=0;fault<5;++fault){
            unsigned offset=fault==0 ? 14 : fault==1 ? 28 : fault==2 ? 20 : fault==3 ? 36 : 18;
            uint8_t before[4];memcpy(before,parameters+offset,4);
            if(fault==0)parameters[offset]=1;
            if(fault==1)memset(parameters+offset,0,4);
            if(fault==2){parameters[offset]=0x7f;parameters[offset+1]=0x80;parameters[offset+2]=0;parameters[offset+3]=1;}
            if(fault==3){parameters[offset]=0xbf;parameters[offset+1]=0x80;parameters[offset+2]=parameters[offset+3]=0;}
            if(fault==4){parameters[offset]=0;parameters[offset+1]=4;}
            MCHECK(!events_light_messages(&events,parameters,(int)parameter_size) && events.light_messages==saved && events.light_message_count==3);
            memcpy(parameters+offset,before,4);
        }
        MCHECK(!events_light_messages(&events,parameters,(int)parameter_size-1) && events.light_messages==saved);
        void *old_ctx=events.light_ctx;unsigned old_count=events.light_message_count;
        events.light_message_count=0;
        MCHECK(!scene_lights_bind_messages(&scene,&events) && events.light_ctx==old_ctx && events.light_message);
        events.light_message_count=old_count;
        const uint16_t *old_targets=events.targets;uint16_t invalid_targets[3]={0,0,0};events.targets=invalid_targets;
        MCHECK(!scene_lights_bind_messages(&scene,&events) && events.light_ctx==old_ctx && events.light_message);
        events.targets=old_targets;
        events.light_message=NULL;events_fire(&events,0,EV_ENTER,false);MCHECK(events.light_failed);
        events_reset(&events);MCHECK(!events.light_failed && !events.pending_count);
        MCHECK(scene_lights_bind_messages(&scene,&events));
    }
    printf("MR64 light messages=%u events=%u actions=%u validation=%d\n",events.light_message_count,objects,actions,validate_only);
    scene_lights_free(&scene);free(events.light_messages);free(events.enabled);free(events.inside);free(events.counter);free(events.damage_objects);free(events.water_objects);
    puts("ok compiled light messages");return 0;
}
#ifndef MR64_LIGHT_MESSAGES_EMBEDDED
static uint8_t *message_file(const char *path,unsigned *size){
    FILE *f=fopen(path,"rb");if(!f)return NULL;if(fseek(f,0,SEEK_END)){fclose(f);return NULL;}
    long n=ftell(f);rewind(f);if(n<0 || n>1048576){fclose(f);return NULL;}uint8_t *p=malloc((size_t)n);
    if(!p || fread(p,1,(size_t)n,f)!=(size_t)n){free(p);fclose(f);return NULL;}fclose(f);*size=(unsigned)n;return p;
}
int main(int argc,char **argv){
    if(argc!=4 && argc!=5)return 2;unsigned size[3];uint8_t *data[3];
    for(unsigned i=0;i<3;++i){data[i]=message_file(argv[i+1],&size[i]);if(!data[i])return 2;}
    int result=light_messages_run(data[0],size[0],data[1],size[1],data[2],size[2],argc==5);
    for(unsigned i=0;i<3;++i)free(data[i]);return result;
}
#endif
