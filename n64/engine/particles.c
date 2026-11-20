#include "particles.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

static unsigned u16(const uint8_t *p) { return (unsigned)p[0]<<8 | p[1]; }
static uint32_t u32(const uint8_t *p) { return (uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3]; }
static float f32(const uint8_t *p) { uint32_t b=u32(p); float f; memcpy(&f,&b,4); return f; }
static uint32_t random_next(particle_emitter_t *e) {
    uint32_t x=e->random; x^=x<<13; x^=x>>17; x^=x<<5; return e->random=x;
}
void particles_clear(particles_t *p) {
    if (!p) return;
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
    if (!data || size<16 || memcmp(data,"MR64PT01",8)) return false;
    *p=(particles_t){.count=(int)u16(data+8),.capacity=(int)u16(data+10),.max_tick=f32(data+12),.world=world,.events=events};
    if (p->capacity<1 || p->capacity>1024 || p->count>32 || size!=16+220*p->count ||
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
        const uint8_t *r=data+16+220*i; particle_emitter_def_t *d=&p->defs[i];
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
        total+=d->maximum;
    }
    if (total>(unsigned)p->capacity) return false;
    particles_reset(p); world->particles=p; return true;
}
static bool produce(particles_t *p,int index) {
    particle_emitter_t *e=&p->emitters[index]; const particle_emitter_def_t *d=&p->defs[index];
    if (e->produced>=d->maximum || p->active>=p->capacity) { ++p->rejected; return false; }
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
    if (slot>=p->extent) p->extent=slot+1;
    ++e->produced; ++p->births; ++p->active; if (p->active>p->peak) p->peak=p->active;
    return true;
}
bool particles_tick(particles_t *p,const player_t *player,float dt) {
    if (!p || !isfinite(dt) || dt<=0 || dt>p->max_tick) return false;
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
