#include "scene_lights.h"
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <float.h>
static unsigned half(const uint8_t *p){return (unsigned)p[0]<<8|p[1];}
static uint32_t word(const uint8_t *p){return (uint32_t)p[0]<<24|(uint32_t)p[1]<<16|p[2]<<8|p[3];}
static bool real(const uint8_t *p,float *out){
    const uint32_t bits=word(p);if((bits&0x7f800000u)==0x7f800000u)return false;memcpy(out,&bits,4);return true;
}
void scene_lights_free(scene_lights_t *scene){
    if(!scene)return;
    for(unsigned i=0;scene->defs && i<scene->count;++i)free(scene->defs[i].program);
    free(scene->defs);free(scene->births);free(scene->states);free(scene->next);free(scene->candidates);free(scene->order.ids);free(scene->next_ids);
    *scene=(scene_lights_t){0};
}
static void reset_light(scene_lights_t *scene,unsigned i){
    const scene_light_def_t *d=&scene->defs[i];scene_light_state_t *s=&scene->states[i];memset(s,0,sizeof *s);
    s->fraction=s->target=d->fraction;s->flicker.value=1;
    s->candidate=(light_candidate_t){.light={.intensity=d->fraction*d->intensity,.kind=d->kind},
        .affected=d->affected,.home=d->home,.override_rooms=(d->flags&SCENE_LIGHT_AFFECTED)!=0};
    memcpy(s->candidate.light.position,d->position,12);memcpy(s->candidate.light.direction,d->direction,12);memcpy(s->color,d->color,12);
    lights_color_reset(&s->program);
    if(d->program) for(unsigned n=0;n<d->program->count;++n)
        s->program.nodes[n].clock=d->program->nodes[n].initial_clock;
}
bool scene_lights_reserve_lineage(scene_lights_t *scene,int owner){
    for(unsigned i=0;i<scene->count;++i){
        const scene_light_def_t *d=&scene->defs[i];
        if(!(d->flags&SCENE_LIGHT_PROJECTILE) || d->owner!=owner)continue;
        if(scene->births[i].reserved)return false;
        scene->births[i]=(scene_light_birth_t){.reserved=true,.fade={.fraction=d->fraction,.target=d->fraction}};
    }
    return true;
}
bool scene_lights_reset_lineage(scene_lights_t *scene,int owner,bool birth){
    for(unsigned i=0;i<scene->count;++i){
        const scene_light_def_t *d=&scene->defs[i];
        if(!(d->flags&SCENE_LIGHT_PROJECTILE) || d->owner!=owner)continue;
        if(!lights_order_set(&scene->order,i,false))return false;
        reset_light(scene,i);
        if(birth && scene->births[i].reserved){
            scene->states[i].fade=scene->births[i].fade;
            scene->births[i]=(scene_light_birth_t){0};
        }
    }
    return true;
}
void scene_lights_reset(scene_lights_t *scene){
    if(!scene || !scene->states)return;
    if(scene->births)memset(scene->births,0,scene->count*sizeof *scene->births);
    for(unsigned i=0;i<scene->count;++i){
        reset_light(scene,i);
    }
    if(lights_order_valid(&scene->order)){
        unsigned kept=0;for(unsigned i=0;i<scene->order.count;++i)if(scene->order.ids[i]>=scene->count)scene->order.ids[kept++]=scene->order.ids[i];
        scene->order.count=kept;
    }
    scene->random=scene->initial_random;
    scene->default_light=(light_point_t){0};
}
bool scene_lights_init(scene_lights_t *scene,const uint8_t *data,unsigned size,unsigned pooled_slots,uint32_t seed){
    if(!scene || !data || size<16 || memcmp(data,"MR64LS01",8) || half(data+14) || pooled_slots>1024)return false;
    scene_lights_t result={.count=half(data+8),.rooms=half(data+10),.events=half(data+12),.random=seed,.initial_random=seed};
    result.asset_id=2166136261u;
    for(unsigned i=0;i<size;++i)result.asset_id=(result.asset_id^data[i])*16777619u;
    const unsigned capacity=result.count+pooled_slots;
    if(!result.count || result.count>SCENE_LIGHT_MAX || !result.rooms || result.rooms>64 || !result.events || capacity>LIGHT_MAX_ORDER)return false;
    result.defs=calloc(result.count,sizeof *result.defs);result.states=calloc(result.count,sizeof *result.states);result.next=calloc(result.count,sizeof *result.next);
    result.candidates=calloc(capacity,sizeof *result.candidates);result.order.ids=malloc(capacity*sizeof *result.order.ids);result.next_ids=malloc(capacity*sizeof *result.next_ids);
    if(!result.defs || !result.states || !result.next || !result.candidates || !result.order.ids || !result.next_ids)goto fail;
    result.order.capacity=capacity;
    const uint64_t mask=result.rooms==64 ? UINT64_MAX : (1ull<<result.rooms)-1;
    unsigned offset=16;
    for(unsigned i=0;i<result.count;++i){
        if(size-offset<112)goto fail;
        const uint8_t *raw=data+offset;scene_light_def_t *d=&result.defs[i];
        d->event=(uint16_t)half(raw);d->home=(uint16_t)half(raw+2);d->kind=(uint16_t)half(raw+4);d->flags=(uint16_t)half(raw+6);
        d->affected=(uint64_t)word(raw+8)<<32|word(raw+12);d->also=(uint64_t)word(raw+16)<<32|word(raw+20);
        if(d->event>=result.events || d->home>=result.rooms || (d->flags&~63u) || ((d->flags&SCENE_LIGHT_PROJECTILE) &&
           ((d->flags&(SCENE_LIGHT_TEMPLATE|SCENE_LIGHT_CARRIER)) || d->kind!=LIGHT_POINT)) || ((d->flags&SCENE_LIGHT_CARRIER) && (d->flags&SCENE_LIGHT_TEMPLATE)) ||
           d->kind>LIGHT_INFINITE_DIRECTIONAL ||
           ((d->affected|d->also)&~mask) || (!(d->flags&SCENE_LIGHT_AFFECTED) && d->affected!=(1ull<<d->home)))goto fail;
        for(unsigned j=0;j<i;++j)if(d->event==result.defs[j].event)goto fail;
        if(!real(raw+24,&d->intensity) || !real(raw+28,&d->fraction) || d->fraction<0 || fabs((double)d->intensity*d->fraction)>FLT_MAX)goto fail;
        for(unsigned k=0;k<3;++k)if(!real(raw+32+4*k,&d->position[k]) || !real(raw+44+4*k,&d->direction[k]) || !real(raw+56+4*k,&d->color[k]) || d->color[k]<0)goto fail;
        if(d->kind!=LIGHT_POINT){
            const double length=(double)d->direction[0]*d->direction[0]+(double)d->direction[1]*d->direction[1]+(double)d->direction[2]*d->direction[2];
            if(!isfinite(length) || fabs(length-1)>.001)goto fail;
        }
        if(d->flags&SCENE_LIGHT_FLICKER){if(!lights_flicker_decode(raw+68,&d->flicker))goto fail;}
        else for(unsigned j=68;j<92;++j)if(raw[j])goto fail;
        const unsigned program_size=word(raw+92);
        for(unsigned k=0;k<3;++k)if(!real(raw+96+4*k,&d->scale[k]) || d->scale[k]<=0)goto fail;
        for(unsigned j=108;j<112;++j)if(raw[j])goto fail;
        if(program_size>size-offset-112 || program_size>16+116*LIGHT_MAX_COLOR_NODES || ((program_size!=0)!=((d->flags&SCENE_LIGHT_COLOR)!=0)))goto fail;
        if(program_size){d->program=malloc(sizeof *d->program);if(!d->program || !lights_color_decode(raw+112,program_size,d->program))goto fail;}
        offset+=112+program_size;
    }
    if(offset!=size)goto fail;
    for(unsigned i=0;i<result.count;++i)if(result.defs[i].flags&SCENE_LIGHT_PROJECTILE){
        result.births=calloc(result.count,sizeof *result.births);
        if(!result.births)goto fail;
        break;
    }
    scene_lights_reset(&result);*scene=result;return true;
fail:
    scene_lights_free(&result);return false;
}
void scene_lights_bind_frames(scene_lights_t *scene,scene_light_frame_t frame,void *ctx){scene->frame=frame;scene->frame_ctx=ctx;}
static bool scene_lights_update(scene_lights_t *scene,float dt,bool advance){
    if(!scene || !scene->frame || !scene->states || !isfinite(dt) || dt<0 || !lights_order_valid(&scene->order))return false;
    bool queued[SCENE_LIGHT_MAX]={0};
    for(unsigned i=0;i<scene->order.count;++i)if(scene->order.ids[i]<scene->count)queued[scene->order.ids[i]]=true;
    for(unsigned i=0;i<scene->count;++i)if(scene->states[i].candidate.active!=queued[i] ||
        ((scene->defs[i].flags&SCENE_LIGHT_TEMPLATE) && queued[i]))return false;
    bool staged[SCENE_LIGHT_MAX]={0};
    memcpy(scene->next_ids,scene->order.ids,scene->order.count*sizeof *scene->next_ids);
    light_order_t order={scene->next_ids,scene->order.capacity,scene->order.count};uint32_t random=scene->random;
    for(unsigned i=0;i<scene->count;++i){
        const scene_light_def_t *d=&scene->defs[i];scene_light_state_t *s=&scene->next[i];
        if(d->flags&SCENE_LIGHT_TEMPLATE)continue;
        float position[3]={0},direction[3]={0};bool active=false;
        if(!scene->frame(scene->frame_ctx,d,position,direction,&active))return false;
        // Already inactive controllers freeze all state. Still resolve every
        // frame in definition order so invalid callbacks reject transactionally.
        if(!active && !scene->states[i].candidate.active)continue;
        *s=scene->states[i];staged[i]=true;
        if(active){
            for(unsigned k=0;k<3;++k)if(!isfinite(position[k]) || !isfinite(direction[k]))return false;
            if(d->kind!=LIGHT_POINT){
                const double length=sqrt((double)direction[0]*direction[0]+(double)direction[1]*direction[1]+(double)direction[2]*direction[2]);
                if(!isfinite(length) || length<=0)return false;
                for(unsigned k=0;k<3;++k)direction[k]=(float)(direction[k]/length);
            }
            memcpy(s->candidate.light.position,position,12);memcpy(s->candidate.light.direction,direction,12);
            if(advance){
            if(s->fading){
                const double proposed=s->fraction+(double)s->rate*dt;
                if(!isfinite(proposed) || fabs(proposed)>FLT_MAX)return false;
                const float next=(float)proposed;
                if((s->fraction<s->target && next>=s->target) || (s->fraction>s->target && next<=s->target)){s->fraction=s->target;s->fading=false;}
                else s->fraction=next;
            }
            float factor=1;
            if((d->flags&SCENE_LIGHT_FLICKER) && !lights_flicker_step(&d->flicker,&s->flicker,&random,dt,&factor))return false;
            factor=fmaxf(.1f,factor);const double intensity=(double)factor*s->fraction*d->intensity;
            if(!isfinite(intensity) || fabs(intensity)>FLT_MAX)return false;
            s->candidate.light.intensity=(float)intensity;
            float color[3]={1,1,1};if(d->program && !lights_color_step(d->program,&s->program,&random,dt,color))return false;
            for(unsigned k=0;k<3;++k){s->color[k]=d->color[k]*color[k];if(!isfinite(s->color[k]))return false;}
            }
        }
        if(s->candidate.active!=active && !lights_order_set(&order,i,active))return false;
        s->candidate.active=active;
    }
    for(unsigned i=0;i<scene->count;++i)if(staged[i])scene->states[i]=scene->next[i];
    memcpy(scene->order.ids,order.ids,order.count*sizeof *order.ids);
    scene->order.count=order.count;scene->random=random;return true;
}
bool scene_lights_tick(scene_lights_t *scene,float dt){return scene_lights_update(scene,dt,true);}
bool scene_lights_prime(scene_lights_t *scene){return scene_lights_update(scene,0,false);}
static bool set_fade(scene_light_fade_t *fade,float target,float period){
    if(period==0)fade->fraction=target;
    else{
        const float rate=(target-fade->fraction)/period;
        if(!isfinite(rate))return false;
        fade->target=target;fade->rate=rate;fade->fading=true;
    }
    return true;
}
bool scene_lights_message(scene_lights_t *scene,unsigned event,float target,float period,bool placed){
    if(!scene || !isfinite(target) || target<0 || !isfinite(period) || period<0)return false;
    for(unsigned i=0;i<scene->count;++i)if(scene->defs[i].event==event){
        if(scene->defs[i].flags&SCENE_LIGHT_TEMPLATE)return false;
        if(fabs((double)target*scene->defs[i].intensity)>FLT_MAX)return false;
        scene_light_birth_t *birth=scene->births ? &scene->births[i] : NULL;
        scene_light_fade_t pending;
        if(birth && birth->reserved){
            pending=birth->fade;
            if(!set_fade(&pending,target,period))return false;
        }
        if(placed && !set_fade(&scene->states[i].fade,target,period))return false;
        if(birth && birth->reserved)birth->fade=pending;
        return true;
    }
    return false;
}
bool scene_lights_fraction(scene_lights_t *scene,unsigned event,float target,float period){
    return scene_lights_message(scene,event,target,period,true);
}
bool scene_lights_select(scene_lights_t *scene,int room,scene_light_external_t external,void *ctx,light_point_t output[LIGHT_MAX_RENDER],unsigned *count){
    if(!scene || !lights_order_valid(&scene->order))return false;
    for(unsigned i=0;i<scene->order.count;++i){
        const unsigned id=scene->order.ids[i];light_candidate_t *candidate=&scene->candidates[i];
        if(id<scene->count)*candidate=scene->states[id].candidate;
        else if(!external || !external(ctx,id,candidate))return false;
        if(!candidate->active)return false;
    }
    return lights_select(&scene->default_light,scene->candidates,scene->order.count,room,output,count);
}
