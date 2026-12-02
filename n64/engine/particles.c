#include "particles.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

static unsigned u16(const uint8_t *p) { return (unsigned)p[0]<<8 | p[1]; }
static uint32_t u32(const uint8_t *p) { return (uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3]; }
static float f32(const uint8_t *p) { uint32_t b=u32(p); float f; memcpy(&f,&b,4); return f; }
static void child_position(const particle_t *x,const float local[3],float position[3]);
static uint32_t random_next(particle_emitter_t *e) {
    uint32_t x=e->random; x^=x<<13; x^=x>>17; x^=x<<5; return e->random=x;
}
void particles_clear(particles_t *p) {
    if (!p) return;
    if (p->sound_hook) for (int i=0;i<p->extent;++i) {
        const particle_t *x=&p->list[i];
        if (x->remaining>0 && p->defs[x->emitter].sound_event!=0xffff)
            p->sound_hook(p->sound_ctx,PARTICLE_SOUND_STOP,i,p->defs[x->emitter].sound_event,NULL,NULL);
    }
    if (p->light_order && lights_order_valid(p->light_order)) {
        light_order_t *order=p->light_order;unsigned kept=0;
        for (unsigned i=0;i<order->count;++i)
            if (order->ids[i]<p->light_base || order->ids[i]>=p->light_base+(unsigned)p->capacity)
                order->ids[kept++]=order->ids[i];
        order->count=kept;
    }
    memset(p->list,0,(size_t)p->capacity*sizeof *p->list); p->active=0; p->extent=0;
    if (p->query_cache) memset(p->query_cache,0,(size_t)p->query_capacity*sizeof *p->query_cache);
}
void particles_reset(particles_t *p) {
    if (!p) return;
    particles_clear(p); p->births=p->expired=p->rejected=0; p->peak=0;
    for (int i=0;i<p->count;++i)
        p->emitters[i]=(particle_emitter_t){.timer=p->defs[i].delay,.random=0x9e3779b9u^(uint32_t)(i+1)};
}
bool particles_init(particles_t *p,const uint8_t *data,int size,world_t *world,events_t *events) {
    if (!data || size<16) return false;
    const bool continuous=!memcmp(data,"MR64PT02",8);
    if (!continuous && memcmp(data,"MR64PT01",8)) return false;
    const int stride=continuous ? 260 : 220;
    *p=(particles_t){.count=(int)u16(data+8),.capacity=(int)u16(data+10),.max_tick=f32(data+12),.world=world,.events=events,.continuous=continuous};
    if (p->capacity<1 || p->capacity>1024 || p->count>32 || size!=16+stride*p->count ||
        !isfinite(p->max_tick) || p->max_tick<=0 || p->max_tick>.1f) return false;
    p->defs=calloc((size_t)(p->count ? p->count : 1),sizeof *p->defs);
    p->emitters=calloc((size_t)(p->count ? p->count : 1),sizeof *p->emitters);
    p->list=calloc((size_t)p->capacity,sizeof *p->list);
    if (!p->defs || !p->emitters || !p->list) return false;
    // Only cache the first 32 slots; higher slots always use the complete query.
    // Allocation failure affects performance only, never physics or capacity.
    p->query_capacity=p->capacity<32 ? p->capacity : 32;
    p->query_cache=calloc((size_t)p->query_capacity,sizeof *p->query_cache);
    if (!p->query_cache) p->query_capacity=0;
    unsigned total=0;
    for (int i=0;i<p->count;++i) {
        const uint8_t *r=data+16+stride*i; particle_emitter_def_t *d=&p->defs[i];
        d->event=(uint16_t)u16(r); d->prototype=(uint16_t)u16(r+2); d->room=(uint16_t)u16(r+4); d->maximum=(uint16_t)u16(r+6);
        d->period=f32(r+8); d->delay=f32(r+12); d->chance=u32(r+16); d->lifetime=f32(r+20);
        float *v[]={d->position,d->velocity,d->rotation,d->angular,d->low,d->high};
        for (int j=0;j<6;++j) for (int k=0;k<3;++k) { v[j][k]=f32(r+24+12*j+4*k); if (!isfinite(v[j][k])) return false; }
        actor_def_t *a=&d->physical; const uint8_t *raw=r+96;
        memcpy(a,raw,24); a->event=(int16_t)u16(raw+16); a->room=(int16_t)u16(raw+18); a->physics=(uint16_t)u16(raw+22);
        for (int k=24;k<(int)sizeof *a;k+=4) { const float value=f32(raw+k); if (!isfinite(value)) return false; memcpy((uint8_t *)a+k,&value,4); }
        if (d->event>=events->object_count || d->prototype>=world->bodies->count || d->room>=world->room_count ||
            !isfinite(d->period) || d->period<=0 || !isfinite(d->delay) || d->delay<0 ||
            !isfinite(d->lifetime) || d->lifetime<=0 || a->kind!=ACTOR_MOVABLE || a->mass<=0 || a->radius<=0) return false;
        for (int k=0;k<3;++k) if (d->low[k]<=0 || d->high[k]<d->low[k]) return false;
        const int instance=events->objects[d->event].instance;
        if (instance<0 || instance>=world->bodies->count) return false;
        d->sound_event=d->light_event=0xffff;
        if (continuous) {
            d->flags=u32(r+220);d->sound_event=(uint16_t)u16(r+224);d->light_event=(uint16_t)u16(r+226);
            d->sound_delay=f32(r+228);d->light_intensity=f32(r+232);
            for (int k=0;k<3;++k) { d->sound_position[k]=f32(r+236+4*k);d->light_position[k]=f32(r+248+4*k); }
            if ((d->flags!=PARTICLE_CONTINUOUS && d->flags!=(PARTICLE_CONTINUOUS|PARTICLE_SPRITE) && d->flags!=(PARTICLE_CONTINUOUS|PARTICLE_SPRITE|PARTICLE_BUBBLE)) || !d->maximum || d->chance>1) return false;
            if (d->flags&PARTICLE_SPRITE) {
                const object_instance_t *prototype=world->bodies->list[d->prototype].inst;
                for (int k=1;k<3;++k)
                    if (d->low[k]!=d->low[0] || d->high[k]!=d->high[0] || prototype->scale[k]!=prototype->scale[0]) return false;
            }
            // Child templates must belong to this product, independently of
            // the factory's room mask. Runtime controllers bind separately.
            const unsigned children[2]={d->sound_event,d->light_event};
            if (d->light_event!=0xffff && d->light_event==d->sound_event) return false;
            for (int k=0;k<2;++k) if (children[k]!=0xffff) {
                if (children[k]>=(unsigned)events->object_count || children[k]==(unsigned)d->physical.event) return false;
                bool child=false;int event=(int)children[k];
                for (int n=0;n<events->object_count && event>=0 && event<events->object_count;++n,event=events->objects[event].parent)
                    if (event==d->physical.event) { child=true;break; }
                if (!child) return false;
            }
            p->lighting|=d->light_event!=0xffff;
            if (!isfinite(d->sound_delay) || d->sound_delay<0 || !isfinite(d->light_intensity) || d->light_intensity<0) return false;
            for (int k=0;k<3;++k) if (!isfinite(d->sound_position[k]) || !isfinite(d->light_position[k])) return false;
        }
        if(continuous){
            // Continuous emitters share live storage. An idle factory must not
            // strand slots that another visible factory can allocate.
            if(d->maximum>(unsigned)p->capacity)return false;
        }else total+=d->maximum;
    }
    if (total>(unsigned)p->capacity) return false;
    particles_reset(p); world->particles=p; return true;
}
static bool produce(particles_t *p,int index) {
    particle_emitter_t *e=&p->emitters[index]; const particle_emitter_def_t *d=&p->defs[index];
    unsigned used=e->produced;
    if (d->flags&PARTICLE_CONTINUOUS) {
        used=0;
        for (int i=0;i<p->extent;++i) used+=p->list[i].remaining>0 && p->list[i].emitter==index;
    }
    if (used>=d->maximum || p->active>=p->capacity) { ++p->rejected; return false; }
    int slot=0; while (slot<p->capacity && p->list[slot].remaining>0) ++slot;
    if (slot==p->capacity) { ++p->rejected; return false; }
    particle_t *x=&p->list[slot]; memset(x,0,sizeof *x); x->emitter=(uint16_t)index; x->remaining=d->lifetime;
    actor_t *a=&x->body; a->def=&d->physical; a->alive=true; a->room=d->room;
    a->yaw=d->rotation[1]; a->pitch=d->rotation[0]; a->pitch_rate=d->angular[0]; a->yaw_rate=d->angular[1];
    const int instance=p->events->objects[d->event].instance;
    const body_t *b=&p->world->bodies->list[instance]; const xform_t *frame=&b->before;
    const float scale=b->scale>1e-6f ? b->scale : 1;
    for (int k=0;k<3;++k) {
        a->p[k]=frame->t[k];
        for (int j=0;j<3;++j) { a->p[k]+=frame->r[3*k+j]/scale*d->position[j]; a->v[k]+=frame->r[3*k+j]/scale*d->velocity[j]; }
    }
    a->room=world_locate(p->world,a->room,a->p);
    const float f=(float)(random_next(e)>>8)*(1.0f/16777216.0f);
    const object_instance_t *prototype=p->world->bodies->list[d->prototype].inst;
    for (int k=0;k<3;++k) x->scale[k]=prototype->scale[k]*(d->low[k]+f*(d->high[k]-d->low[k]));
    if (d->light_event!=0xffff) {
        for (int k=0;k<3;++k) x->light.color[k]=1;
        child_position(x,d->light_position,x->light.position);
    }
    if (slot>=p->extent) p->extent=slot+1;
    ++e->produced; ++p->births; ++p->active; if (p->active>p->peak) p->peak=p->active;
    return true;
}
void sprite_set_axes(sprite_axes_t *axes,const float forward[3]) {
    axes->valid=false;
    for (int k=0;k<3;++k) if (!isfinite(forward[k])) return;
    const float horizontal=sqrtf(forward[0]*forward[0]+forward[2]*forward[2]);
    const float length=sqrtf(horizontal*horizontal+forward[1]*forward[1]);
    if (horizontal<=1e-6f || !isfinite(length)) return;
    const float right[3]={-forward[2]/horizontal,0,forward[0]/horizontal};
    const float back[3]={-forward[0]/length,-forward[1]/length,-forward[2]/length};
    const float up[3]={back[1]*right[2],back[2]*right[0]-back[0]*right[2],-back[1]*right[0]};
    for (int k=0;k<3;++k) {
        axes->rotation[3*k]=right[k];
        axes->rotation[3*k+1]=up[k];
        axes->rotation[3*k+2]=back[k];
    }
    axes->valid=true;
}

bool sprite_frame_with_axes(const float position[3],float scale,const sprite_axes_t *axes,xform_t *frame) {
    if (!axes->valid) return false;
    for (int k=0;k<3;++k) if (!isfinite(position[k])) return false;
    for (int k=0;k<9;++k) frame->r[k]=scale*axes->rotation[k];
    memcpy(frame->t,position,sizeof frame->t);
    return true;
}

bool particles_sprite_frame_with_axes(const particle_t *particle,const sprite_axes_t *axes,xform_t *frame) {
    const float scale=particle->scale[0];
    if (!isfinite(scale) || scale<=0 || particle->scale[1]!=scale || particle->scale[2]!=scale) return false;
    return sprite_frame_with_axes(particle->body.p,scale,axes,frame);
}
bool sprite_frame(const float position[3],float scale,const float forward[3],xform_t *frame) {
    sprite_axes_t axes;
    sprite_set_axes(&axes,forward);
    return sprite_frame_with_axes(position,scale,&axes,frame);
}

bool particles_sprite_frame(const particle_t *particle,const float forward[3],xform_t *frame) {
    sprite_axes_t axes;
    sprite_set_axes(&axes,forward);
    return particles_sprite_frame_with_axes(particle,&axes,frame);
}
void particles_bind_sound(particles_t *p,particle_sound_hook_t hook,void *ctx) {
    p->sound_hook=hook;p->sound_ctx=ctx;
}
bool particles_sound_clock(particle_sound_t *sound,float delay,float dt,bool active) {
    if (!active) { *sound=(particle_sound_t){0};return false; }
    if (!sound->active) *sound=(particle_sound_t){.active=true,.pending=delay>0};
    if (sound->pending) {
        sound->elapsed+=dt;
        if (sound->elapsed>=delay) { sound->elapsed=delay;sound->pending=false; }
    }
    return !sound->pending;
}
static void child_position(const particle_t *x,const float local[3],float position[3]) {
    const float c=cosf(x->body.yaw),s=sinf(x->body.yaw),cp=cosf(x->body.pitch),sp=sinf(x->body.pitch);
    const float r[9]={c,s*sp,s*cp,0,cp,-sp,-s,c*sp,c*cp};
    for (int k=0;k<3;++k) {
        position[k]=x->body.p[k];
        for (int j=0;j<3;++j) position[k]+=r[3*k+j]*x->scale[j]*local[j];
    }
}
bool particles_bind_light(particles_t *p,int emitter,const light_keys_t *keys) {
    if (!p || !p->continuous || p->active || emitter<0 || emitter>=p->count ||
        p->defs[emitter].light_event==0xffff) return false;
    float clock=0,color[3];
    if (!lights_key_step(keys,&clock,0,color)) return false;
    p->defs[emitter].light_keys=*keys;return true;
}
bool particles_bind_light_table(particles_t *p,const uint8_t *data,int size) {
    if (!p || !p->continuous || p->active || p->count<0 || p->count>32 || !p->events || !data || size<16 || memcmp(data,"MR64PL01",8)) return false;
    const unsigned count=u16(data+8);
    if (count>32 || size!=16+108*(int)count) return false;
    for (int i=10;i<16;++i) if (data[i]) return false;
    light_keys_t keys[32];bool used[32]={0};int match[32];
    for (unsigned i=0;i<count;++i) {
        const uint8_t *record=data+16+108*i;
        if (u16(record)>=(unsigned)p->events->object_count || u16(record+2) || !lights_keys_decode(record+4,&keys[i])) return false;
        for (unsigned j=0;j<i;++j) if (u16(record)==u16(data+16+108*j)) return false;
    }
    for (int i=0;i<p->count;++i) {
        match[i]=-1;if (p->defs[i].light_event==0xffff) continue;
        for (unsigned j=0;j<count;++j) if (p->defs[i].light_event==u16(data+16+108*j)) { match[i]=(int)j;used[j]=true;break; }
        if (match[i]<0) return false;
    }
    for (unsigned i=0;i<count;++i) if (!used[i]) return false;
    for (int i=0;i<p->count;++i) if (match[i]>=0) p->defs[i].light_keys=keys[match[i]];
    return true;
}
bool particles_bind_light_order(particles_t *p,light_order_t *order,unsigned base) {
    if (!p || !p->lighting || p->active || p->light_order || !lights_order_valid(order) ||
        base>order->capacity || (unsigned)p->capacity>order->capacity-base) return false;
    for (unsigned i=0;i<order->count;++i)
        if (order->ids[i]>=base && order->ids[i]<base+(unsigned)p->capacity) return false;
    p->light_order=order;p->light_base=base;return true;
}
bool particles_light_step(particle_t *particle,const particle_emitter_def_t *definition,float dt,bool active) {
    if (!particle || !definition || definition->light_event==0xffff || !isfinite(dt) || dt<=0) return false;
    particle_light_t next=particle->light;next.active=active;
    if (active) {
        if (!lights_key_step(&definition->light_keys,&next.clock,dt,next.color)) return false;
        child_position(particle,definition->light_position,next.position);
        for (int k=0;k<3;++k) if (!isfinite(next.position[k])) return false;
    }
    particle->light=next;return true;
}
bool particles_light_candidate(const particles_t *p,int slot,light_candidate_t *candidate) {
    if (!p || !candidate || slot<0 || slot>=p->extent) return false;
    const particle_t *x=&p->list[slot];if (x->remaining<=0 || x->emitter>=p->count || !x->light.active) return false;
    const particle_emitter_def_t *d=&p->defs[x->emitter];
    if (d->light_event==0xffff || d->room>=64 || !isfinite(d->light_intensity) || d->light_intensity<0) return false;
    light_candidate_t result={.light={.intensity=d->light_intensity},.home=d->room,.affected=1ull<<d->room,.active=true};
    for (unsigned k=0;k<3;++k) if (!isfinite(x->light.position[k])) return false;
    memcpy(result.light.position,x->light.position,sizeof result.light.position);*candidate=result;return true;
}
bool particles_light_point(const particles_t *p,int slot,int room,light_point_t *point) {
    light_candidate_t candidate;
    if (!point || !particles_light_candidate(p,slot,&candidate) || candidate.home!=room || candidate.light.intensity<=0) return false;
    *point=candidate.light;return true;
}
static void sound_tick(particles_t *p,int slot,const player_t *player,float dt,bool active) {
    particle_t *x=&p->list[slot];const particle_emitter_def_t *d=&p->defs[x->emitter];
    if (d->sound_event==0xffff) return;
    if (!active && x->sound.active)
        p->sound_hook(p->sound_ctx,PARTICLE_SOUND_STOP,slot,d->sound_event,NULL,NULL);
    const bool ready=particles_sound_clock(&x->sound,d->sound_delay,dt,active);
    if (!active) return;
    float position[3];child_position(x,d->sound_position,position);
    const bool playing=p->sound_hook(p->sound_ctx,PARTICLE_SOUND_UPDATE,slot,d->sound_event,position,player);
    if (ready && !playing) p->sound_hook(p->sound_ctx,PARTICLE_SOUND_PLAY,slot,d->sound_event,position,player);
}
/* The retail bubble controller uses the upper 15 bits of this generator.
   Each emitter keeps its stream with its existing saved clock state. */
static unsigned bubble_random(particle_emitter_t *emitter) {
    emitter->random = emitter->random * 1103515245u + 12345u;
    return (emitter->random >> 16) & 32767u;
}

void particles_bubble_step(actor_t *body, particle_emitter_t *emitter, const world_t *world,
                        float dt, scene_empty_region_t *cache) {
    float impulse[3] = {0};
    if (bubble_random(emitter) < 3277u) {
        for (int axis = 0; axis < 3; ++axis) {
            const float random = (float)bubble_random(emitter) * (2.0f / 32767.0f) - 1.0f;
            if (axis != 1) impulse[axis] = random;
        }
    }
    const float lift = body->v[1] < 1.0f ? 5.0f : 0.0f;
    actors_bubble_step(body, world, dt, cache, lift, impulse);
}

static bool room_active(const player_t *player,int home,uint64_t also) {
    for (int k=0;k<player->seen_count;++k) {
        const int room=player->seen[k];
        if (room==home || (room>=0 && room<64 && (also>>room&1))) return true;
    }
    return false;
}
static bool continuous_tick(particles_t *p,const player_t *player,float dt) {
    // Native factory and product activity masks are independent. A product
    // remains allocated while hidden; neither its motion nor lifetime advances.
    for (int i=0;i<p->count;++i) {
        const particle_emitter_def_t *d=&p->defs[i];
        if (d->sound_event!=0xffff && !p->sound_hook) return false;
        if (d->light_event!=0xffff) {
            float clock=0,color[3];if (!lights_key_step(&d->light_keys,&clock,0,color)) return false;
        }
    }
    if (p->light_order) {
        if (!lights_order_valid(p->light_order)) return false;
        uint32_t queued[32]={0};
        for (unsigned i=0;i<p->light_order->count;++i) {
            const unsigned id=p->light_order->ids[i];
            if (id>=p->light_base && id<p->light_base+(unsigned)p->capacity) {
                const unsigned slot=id-p->light_base;
                if (slot>=(unsigned)p->extent || p->list[slot].remaining<=0 || !p->list[slot].light.active) return false;
                queued[slot/32]|=1u<<(slot%32);
            }
        }
        for (int slot=0;slot<p->extent;++slot)
            if (p->list[slot].remaining>0 && p->list[slot].light.active && !(queued[slot/32]>>(slot%32)&1)) return false;
    }
    const float step=dt/10;
    for (int slot=0;slot<p->extent;++slot) {
        particle_t *x=&p->list[slot];if (x->remaining<=0) continue;
        const particle_emitter_def_t *d=&p->defs[x->emitter];
        const body_t *prototype=&p->world->bodies->list[d->prototype];
        const bool active=room_active(player,d->room,prototype->also);
        if (d->light_event!=0xffff) {
            const bool was_active=x->light.active;
            if (!particles_light_step(x,d,dt,active)) return false;
            if (p->light_order && was_active!=active && !lights_order_set(p->light_order,p->light_base+(unsigned)slot,active)) return false;
        }
        sound_tick(p,slot,player,dt,active);
        if (!active) continue;
        actors_strike_movable(&x->body,player);
        for (int sub=0;sub<10 && x->remaining>0;++sub) {
            scene_empty_region_t *cache = slot < p->query_capacity ? &p->query_cache[slot] : NULL;
            if (d->flags & PARTICLE_BUBBLE)
                particles_bubble_step(&x->body, &p->emitters[x->emitter], p->world, step, cache);
            else
                actors_passive_step_cached(&x->body, p->world, step, cache);
            x->remaining-=step;
            if (x->remaining<=0) {
                if (d->sound_event!=0xffff) p->sound_hook(p->sound_ctx,PARTICLE_SOUND_STOP,slot,d->sound_event,NULL,NULL);
                if (p->light_order && d->light_event!=0xffff && !lights_order_set(p->light_order,p->light_base+(unsigned)slot,false)) return false;
                x->light.active=false;x->remaining=0;--p->active;++p->expired;
            }
        }
    }
    while (p->extent>0 && p->list[p->extent-1].remaining<=0) --p->extent;
    // Existing products finish their update before factory births. A new
    // product first moves on the next tick, even if the clock crossed mid-tick.
    for (int i=0;i<p->count;++i) {
        const particle_emitter_def_t *d=&p->defs[i];particle_emitter_t *e=&p->emitters[i];
        const int instance=p->events->objects[d->event].instance;
        bool enabled=p->events->counter[d->event]!=0;
        for (int event=d->event;event>=0;event=p->events->objects[event].parent) enabled&=p->events->enabled[event];
        if (!enabled || !room_active(player,d->room,p->world->bodies->list[instance].also)) continue;
        for (int sub=0;sub<10;++sub) {
            e->timer-=step;
            while (e->timer<0) { e->timer+=d->period;if (!produce(p,i)) return false; }
        }
    }
    return true;
}
bool particles_tick(particles_t *p,const player_t *player,float dt) {
    if (!p || !isfinite(dt) || dt<=0) return false;
    // Empty levels have no emission capacity or integration step to bound.
    if (!p->count) return true;
    if (dt>p->max_tick) return false;
    if (p->continuous) return continuous_tick(p,player,dt);
    bool on[p->count ? p->count : 1],any_on=false;
    for (int i=0;i<p->count;++i) {
        const particle_emitter_def_t *d=&p->defs[i]; on[i]=p->events->counter[d->event]!=0;
        for (int e=d->event;e>=0;e=p->events->objects[e].parent) on[i]&=p->events->enabled[e];
        bool seen=false; for (int k=0;k<player->seen_count;++k) seen|=player->seen[k]==d->room;
        on[i]&=seen; any_on|=on[i];
    }
    // OFF countdowns freeze, so an empty pool needs no substep traversal.
    if (!p->active && !any_on) return true;
    for (int i=0;i<p->extent;++i) if (p->list[i].remaining>0) actors_strike_movable(&p->list[i].body,player);
    const float step=dt/10;
    for (int sub=0;sub<10;++sub) {
        for (int i=0;i<p->extent;++i) {
            particle_t *x=&p->list[i]; if (x->remaining<=0) continue;
            actors_passive_step_cached(&x->body,p->world,step,
                                      i<p->query_capacity ? &p->query_cache[i] : NULL);
            x->remaining-=step;
            if (x->remaining<=0) { x->remaining=0; --p->active; ++p->expired; }
        }
        while (p->extent>0 && p->list[p->extent-1].remaining<=0) --p->extent;
        for (int i=0;i<p->count;++i) if (on[i]) {
            const particle_emitter_def_t *d=&p->defs[i]; particle_emitter_t *e=&p->emitters[i];
            e->timer-=step;
            while (e->timer<0) {
                e->timer+=d->period;
                if ((d->chance<=1 || random_next(e)%d->chance==0) && !produce(p,i)) return false;
            }
        }
    }
    return true;
}
void particles_trace(const particles_t *p,uint32_t tick,void (*write)(const char *,...)) {
    write("MR64Q %lu %d %lu %lu %d %lu\n",(unsigned long)tick,p->active,(unsigned long)p->births,(unsigned long)p->expired,p->peak,(unsigned long)p->rejected);
    for (int i=0;i<p->count;++i) {
        const particle_emitter_t *e=&p->emitters[i];
        write("MR64R %lu %d %.6f %lu %lu\n",(unsigned long)tick,i,e->timer,(unsigned long)e->random,(unsigned long)e->produced);
    }
    for (int i=0;i<p->extent;++i) {
        const particle_t *x=&p->list[i]; if (x->remaining<=0) continue;
        const actor_t *a=&x->body;
        write("MR64P %lu %d %d %d %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f\n",
              (unsigned long)tick,i,x->emitter,a->room,x->remaining,a->p[0],a->p[1],a->p[2],a->v[0],a->v[1],a->v[2],a->yaw,a->pitch,x->scale[0]);
    }
}
