#include "factories.h"
#include <math.h>
#include "math_compat.h"
#include <stdlib.h>
#include <string.h>

static unsigned u16(const uint8_t *p) { return (unsigned)p[0]<<8 | p[1]; }
static float f32(const uint8_t *p) {
    const uint32_t bits=(uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
    float value; memcpy(&value,&bits,4); return value;
}
static void message(void *ctx,int object,int command) {
    factories_t *f=ctx;
    bool matched=false;
    for (int i=0;i<f->count;++i) {
        factory_t *factory=&f->list[i];
        if (factory->event!=object) continue;
        if (command==1 || command==2) f->events->counter[object]=command==1;
        if (command!=8 || !f->events->counter[object]) continue;
        bool enabled=true;
        for (int parent=object;parent>=0;parent=f->events->objects[parent].parent)
            enabled &= f->events->enabled[parent];
        if (!enabled) return;
        matched=true;
        const actor_t *actor=&f->actors->list[factory->actor];
        // Death messages run before recursive removal. Reserve that dead
        // lineage now; the drain still requires removal to have completed.
        if (!factory->pending && !actor->alive && actor->death_remaining<=0) {
            if(f->events->light_tree && !f->events->light_tree(f->events->light_ctx,actor->def->event,EV_LINEAGE_RESERVE)){
                f->events->light_failed=true;
                return;
            }
            factory->pending=true;
            return;
        }
    }
    if (matched) { ++f->rejected; f->overflow=true; }
}
bool factories_init(factories_t *f,const uint8_t *data,int size,world_t *world,
                    events_t *events,actors_t *actors,animations_t *animations) {
    if (!data || size<16 || memcmp(data,"MR64FC02",8)) return false;
    memset(f,0,sizeof *f);
    f->count=(int)u16(data+8);
    if (size!=16+52*f->count) return false;
    f->list=calloc((size_t)(f->count ? f->count : 1),sizeof *f->list);
    if (!f->list) return false;
    f->world=world; f->events=events; f->actors=actors; f->animations=animations;
    for (int i=0;i<f->count;++i) {
        const uint8_t *r=data+16+52*i;
        factory_t *x=&f->list[i];
        x->event=(uint16_t)u16(r); x->actor=(uint16_t)u16(r+2);
        if (x->event>=events->object_count || x->actor>=actors->count ||
            events->objects[x->event].instance<0 ||
            events->objects[x->event].instance>=world->bodies->count ||
            actors->list[x->actor].def->event<0 || actors->list[x->actor].def->event>=events->object_count) return false;
        for (int k=0;k<3;++k) { x->position[k]=f32(r+4+4*k); x->velocity[k]=f32(r+16+4*k); }
        for (int k=0;k<3;++k) { x->rotation[k]=f32(r+28+4*k); x->angular[k]=f32(r+40+4*k); }
        for (int k=0;k<3;++k) if (!isfinite(x->rotation[k]) || !isfinite(x->angular[k])) return false;
        for (int k=0;k<3;++k) if (!isfinite(x->position[k]) || !isfinite(x->velocity[k])) return false;
    }
    events->factory_message=message; events->factory_ctx=f;
    return true;
}
static void clip_entry(void *ctx, int definition) {
    factories_t *f = ctx;
    for (unsigned i = 0; i < f->clip_count; ++i) {
        const uint8_t *r = f->clip_bindings + 6 * i;
        if (u16(r) != (unsigned)definition) continue;
        const unsigned first = u16(r + 2), count = u16(r + 4);
        for (unsigned k = 0; k < count; ++k)
            if (!events_queue_action(f->events, first + k)) f->overflow = true;
        return;
    }
}

bool factories_bind_clips(factories_t *f, const uint8_t *data, int size) {
    if (!data) return size == 0;
    if (size < 16 || memcmp(data, "MR64CA01", 8) ||
        u16(data + 10) != (unsigned)f->animations->program_definitions ||
        u16(data + 12) != (unsigned)f->events->action_count || u16(data + 14)) return false;
    const unsigned count = u16(data + 8);
    if (!count || (unsigned)size != 16 + 6 * count) return false;
    int previous = -1;
    for (unsigned i = 0; i < count; ++i) {
        const uint8_t *r = data + 16 + 6 * i;
        const int definition = (int)u16(r);
        if (definition <= previous || definition >= f->animations->program_definitions ||
            !u16(r + 4) || u16(r + 2) + u16(r + 4) > (unsigned)f->events->action_count) return false;
        previous = definition;
    }
    f->clip_count = count;
    f->clip_bindings = data + 16;
    f->animations->entry_ctx = f;
    f->animations->on_entry = clip_entry;
    return true;
}

bool factories_tick(factories_t *f) {
    if (f->overflow) { f->overflow=false; return false; }
    bool changed=false;
    for (int i=0;i<f->count;++i) {
        factory_t *factory=&f->list[i];
        if (!factory->pending) continue;
        factory->pending=false;
        actor_t *actor=&f->actors->list[factory->actor];
        const int root=actor->def->event;
        if (actor->alive || f->events->enabled[root]) { ++f->rejected; return false; }
        const int instance=f->events->objects[factory->event].instance;
        const body_t *body=&f->world->bodies->list[instance];
        const xform_t *frame=&body->now;
        const float scale=body->scale>1e-6f ? body->scale : 1;
        float p[3],v[3];
        for (int k=0;k<3;++k) {
            p[k]=frame->t[k]; v[k]=0;
            for (int j=0;j<3;++j) {
                p[k]+=frame->r[3*k+j]/scale*factory->position[j];
                v[k]+=frame->r[3*k+j]/scale*factory->velocity[j];
            }
        }
        events_tree(f->events,root,true);
        actors_spawn(f->actors,factory->actor,f->world,p,v,factory->rotation,factory->angular);
        for (int event=root;event<f->events->object_count;++event) {
            int parent=event;
            while (parent>=0 && parent!=root) parent=f->events->objects[parent].parent;
            if (parent==root) animations_reset_instance(f->animations,f->events->objects[event].instance);
        }
        ++f->produced; changed=true;
    }
    if (changed) bodies_refresh(f->world->bodies);
    return true;
}
