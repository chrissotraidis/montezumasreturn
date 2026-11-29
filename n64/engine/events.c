#include "events.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <float.h>
#include <limits.h>

_Static_assert(sizeof(event_object_t) == 80, "event object layout");
_Static_assert(sizeof(event_action_t) == 28, "event action layout");

enum { ACT_MESSAGE = 1, ACT_ENABLE = 2, ACT_DISABLE = 3, ACT_COMPLETE = 16,
       ACT_POINTS = 17, ACT_BOSS_SAVE = 18 };
enum { TO_PATH = 1, TO_OBJECT = 2, TO_COUNTER = 3, TO_FACTORY = 4, TO_LIGHT = 5, TO_CONTROLLER = 6, TO_COUNTER_DELTA = 7, TO_COUNTER_XOR = 8, TO_COUNTER_SET = 9 };
#define TOUCH_REACH 0.7f    // Max's radius plus a margin
#define TOUCH_EDGE 0.1f
enum { MSG_ON = 1, MSG_OFF = 2, MSG_FORWARD = 3, MSG_BACKWARD = 4, MSG_ENABLE = 5, MSG_DISABLE = 6,
       MSG_ADD = 7, MSG_WAKE = 10, MSG_DIE = 11, MSG_LIGHT_SET = 12, MSG_LIGHT_FADE = 13, MSG_REVERSE = 14, MSG_THROW0 = 15, MSG_THROW2 = 17 };

bool events_init(events_t *e, const uint8_t *data, int size, bodies_t *bodies) {
    if (!data || size < 16 || memcmp(data, "MR64EV03", 8))
        return false;
    memset(e, 0, sizeof *e);
    e->object_count = data[8] << 8 | data[9];
    const int actions = data[10] << 8 | data[11];
    e->action_count = actions;
    e->target_count = data[12] << 8 | data[13];
    if (size < 16 + 80 * e->object_count + 28 * actions + 2 * e->target_count) return false;
    e->objects = (const event_object_t *)(data + 16);
    e->actions = (const event_action_t *)(data + 16 + 80 * e->object_count);
    e->targets = (const uint16_t *)(data + 16 + 80 * e->object_count + 28 * actions);
    for (int i = 0; i < e->object_count; ++i) {
        const event_object_t *o = &e->objects[i];
        if ((o->kind != EV_ZONE && o->kind != EV_TOUCH && o->kind != EV_DAMAGE) ||
            !(o->flags & EV_NAMED_ACTIVATORS)) continue;
        uint32_t range = o->kind==EV_DAMAGE ? (uint32_t)o->counter : o->activator_range;
        unsigned first = range >> 16, count = range & 0xffff;
        if (first + count > (unsigned)e->target_count) return false;
        for (unsigned k = first; k < first + count; ++k)
            if (e->targets[k] >= e->object_count) return false;
    }
    e->bodies = bodies;
    const size_t n = (size_t)(e->object_count > 0 ? e->object_count : 1);
    e->enabled = calloc(n, sizeof(bool));
    e->inside = calloc(n, sizeof(bool));
    e->counter = calloc(n, sizeof(int32_t));
    for (int i=0;i<e->object_count;++i)
        e->damage_count+=e->objects[i].kind==EV_DAMAGE && (e->objects[i].flags&(EV_DAMAGE_PLAYER|EV_NAMED_ACTIVATORS)) && e->objects[i].damage>0;
    e->damage_objects=malloc((size_t)(e->damage_count ? e->damage_count : 1)*sizeof(int));
    int damage=0;
    for (int i=0;i<e->object_count;++i)
        if (e->objects[i].kind==EV_DAMAGE && (e->objects[i].flags&(EV_DAMAGE_PLAYER|EV_NAMED_ACTIVATORS)) && e->objects[i].damage>0)
            e->damage_objects[damage++]=i;
    for (int i=0;i<e->object_count;++i)
        e->water_count+=e->objects[i].kind==EV_WATER || e->objects[i].kind==EV_SUBMERGED;
    if (e->water_count) {
        e->water_objects=malloc((size_t)e->water_count*sizeof(int));
        if (!e->water_objects) return false;
        int water=0;
        for (int i=0;i<e->object_count;++i)
            if (e->objects[i].kind==EV_WATER || e->objects[i].kind==EV_SUBMERGED) e->water_objects[water++]=i;
    }
    events_reset(e);
    return true;
}

static uint16_t bumper_u16(const uint8_t *p) { return (uint16_t)((uint16_t)p[0]<<8 | p[1]); }
static float bumper_f32(const uint8_t *p) {
    const uint32_t bits=(uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
    float value;memcpy(&value,&bits,4);return value;
}
event_throw_controller_t *events_throw_controller(events_t *e, int object) {
    for (unsigned i=0; i<e->throw_controller_count; ++i)
        if (e->throw_controllers[i].object==object) return &e->throw_controllers[i];
    return NULL;
}

bool events_throw_actions(events_t *e, const uint8_t *data, int size, unsigned clips) {
    if (!data) return size==0 && !e->throw_controller_count;
    if (size<16 || memcmp(data,"MR64TH01",8)) return false;
    unsigned rows=bumper_u16(data+8);
    if (!rows || rows%3 || size!=16+(int)rows*16 || bumper_u16(data+10)!=e->object_count ||
        bumper_u16(data+12)!=e->action_count || bumper_u16(data+14)) return false;
    event_throw_controller_t *controllers=calloc(rows/3,sizeof *controllers);
    if (!controllers) return false;
    for (unsigned i=0; i<rows; ++i) {
        const uint8_t *p=data+16+i*16;
        const unsigned owner=bumper_u16(p), command=bumper_u16(p+2);
        event_throw_controller_t *controller=&controllers[i/3];
        if (command!=i%3 || owner>=(unsigned)e->object_count ||
            (command && owner!=controller->object) || (!command && i && owner<=controllers[i/3-1].object))
            goto invalid;
        controller->object=owner;
        event_throw_action_t *a=&controller->actions[command];
        *a=(event_throw_action_t){bumper_u16(p+4),bumper_u16(p+6),bumper_u16(p+8),
                                  bumper_u16(p+10),bumper_f32(p+12)};
        if (a->clip>=clips || !a->count || a->first_action+a->count>e->action_count ||
            !isfinite(a->fps) || a->fps<=0) goto invalid;
    }
    free(e->throw_controllers);
    e->throw_controllers=controllers;
    e->throw_controller_count=rows/3;
    return true;
invalid:
    free(controllers);
    return false;
}

bool events_throw_release(events_t *e, event_throw_controller_t *controller) {
    int command=throw_queue_front(&controller->queue);
    if (command<0) return false;
    const event_throw_action_t *a=&controller->actions[command];
    bool dispatched=true;
    for (unsigned i=0; i<a->count; ++i)
        if (!events_queue_action(e,a->first_action+i)) dispatched=false;
    throw_queue_release(&controller->queue);
    return dispatched;
}

bool events_light_messages(events_t *e,const uint8_t *data,int size){
    if(!e || e->action_count<0 || e->object_count<0 || e->target_count<0 || (e->action_count && !e->actions))return false;
    unsigned expected=0;
    for(int i=0;i<e->action_count;++i){
        const event_action_t *a=&e->actions[i];
        if(a->message_count>4)return false;
        for(unsigned m=0;m<a->message_count;++m)
            expected+=a->kind==ACT_MESSAGE && a->messages[m][0]==TO_LIGHT &&
                      (a->messages[m][1]==MSG_LIGHT_SET || a->messages[m][1]==MSG_LIGHT_FADE);
    }
    if(!data){
        if(size || expected)return false;
        free(e->light_messages);e->light_messages=NULL;e->light_message_count=0;return true;
    }
    if(size<16 || memcmp(data,"MR64EM01",8) || bumper_u16(data+8)!=expected ||
       bumper_u16(data+10)!=e->object_count || bumper_u16(data+12)!=e->action_count ||
       bumper_u16(data+14) || size!=16+12*(int)expected)return false;
    event_light_message_t *list=calloc(expected ? expected : 1,sizeof *list);
    if(!list)return false;
    bool good=true;
    for(unsigned i=0;i<expected;++i){
        const uint8_t *p=data+16+12*i;event_light_message_t *r=&list[i];
        r->action=bumper_u16(p);r->slot=bumper_u16(p+2);
        for(unsigned k=0;k<2;++k){
            const uint8_t *v=p+4+4*k;
            if((v[0]&0x7f)==0x7f && (v[1]&0x80)){good=false;break;}
            if(k)r->period=bumper_f32(v);else r->fraction=bumper_f32(v);
        }
        if(!good || r->action>=e->action_count || r->slot>=4 || r->fraction<0 ||
           (i && (r->action<list[i-1].action || (r->action==list[i-1].action && r->slot<=list[i-1].slot)))){good=false;break;}
        const event_action_t *a=&e->actions[r->action];
        if(a->kind!=ACT_MESSAGE || r->slot>=a->message_count || a->messages[r->slot][0]!=TO_LIGHT ||
           (a->messages[r->slot][1]!=MSG_LIGHT_SET && a->messages[r->slot][1]!=MSG_LIGHT_FADE) ||
           (a->messages[r->slot][1]==MSG_LIGHT_SET ? r->period!=0 : r->period<=0) ||
           !a->target_count || !e->targets || a->first_target+a->target_count>e->target_count){good=false;break;}
        for(unsigned j=0;j<a->target_count;++j)if(e->targets[a->first_target+j]>=e->object_count){good=false;break;}
    }
    if(!good){free(list);return false;}
    free(e->light_messages);e->light_messages=list;e->light_message_count=expected;return true;
}
typedef struct force_sphere_s {
    uint16_t room, zone;
    float center[3], radius;
} force_sphere_t;

bool events_forces(events_t *e,const uint8_t *data,int size) {
    int expected=0;
    for (int i=0;i<e->object_count;++i) expected+=e->objects[i].kind==EV_FORCE || e->objects[i].kind==EV_FORCE_GATE;
    if (!data) return size==0 && expected==0;
    if (size<16 || bumper_u16(data+10)!=20) return false;
    const bool weighted=!memcmp(data,"MR64FZ04",8);
    const bool additional=weighted || !memcmp(data,"MR64FZ03",8);
    const bool gates=additional || !memcmp(data,"MR64FZ02",8);
    if (!gates && memcmp(data,"MR64FZ01",8)) return false;
    if (gates && (bumper_u16(data+12) || (!weighted && bumper_u16(data+14)))) return false;
    const int count=bumper_u16(data+8);
    const int sphere_count=weighted ? bumper_u16(data+14) : 0;
    if ((weighted && !sphere_count) || count<expected || sphere_count>count || size!=16+20*(count+sphere_count)) return false;
    int aliases=0;
    event_force_t *forces=calloc(1,(size_t)(count ? count : 1)*sizeof *forces + (size_t)sphere_count*sizeof(force_sphere_t));
    if (!forces) return false;
    bool good=true;
    for (int i=0;i<count;++i) {
        const uint8_t *raw=data+16+20*i;
        event_force_t *f=&forces[i];f->event=bumper_u16(raw);f->flags=bumper_u16(raw+2);
        if (f->event>=e->object_count) good=false;
        else {
            const event_object_t *o=&e->objects[f->event];
            if (f->flags==FORCE_GATE || f->flags==FORCE_ADDITIONAL_ROOM) {
                f->gate.room=bumper_u16(raw+4);f->gate.zone=bumper_u16(raw+6);
                good&=gates && o->kind==EV_FORCE_GATE && (o->flags&EV_HAS_ZONE) && o->parent<0 &&
                    o->room>=0;
                if (f->flags==FORCE_ADDITIONAL_ROOM) {
                    bool primary=false;
                    for (int j=0;j<i;++j) primary |= forces[j].event==f->event && forces[j].flags==FORCE_GATE;
                    good &= additional && primary && f->gate.room!=o->room && e->bodies && f->gate.room<e->bodies->room_count;
                    ++aliases;
                } else good &= f->gate.room==o->room;
                for (int k=8;k<20;++k) good&=raw[k]==0;
            } else {
                for (int k=0;k<3;++k) { f->origin[k]=bumper_f32(raw+4+4*k);good&=isfinite(f->origin[k]); }
                f->magnitude=bumper_f32(raw+16);good&=isfinite(f->magnitude) && f->flags<=FORCE_FALLOFF;
                good&=o->kind==EV_FORCE && (o->flags&EV_HAS_ZONE) && e->bodies && o->instance>=0 && o->instance<e->bodies->count;
            }
        }
        for (int j=0;j<i;++j) {
            if (forces[j].event==f->event && f->flags!=FORCE_ADDITIONAL_ROOM) good=false;
            if (f->flags>=FORCE_GATE && forces[j].flags>=FORCE_GATE &&
                forces[j].gate.room==f->gate.room && forces[j].gate.zone==f->gate.zone) good=false;
        }
    }
    force_sphere_t *spheres=(force_sphere_t *)(forces+count);
    for (int i=0;good && i<sphere_count;++i) {
        const uint8_t *record=data+16+20*(count+i);
        force_sphere_t *s=&spheres[i];
        s->room=bumper_u16(record);s->zone=bumper_u16(record+2);
        bool found=false;
        for (int j=0;j<count;++j)
            found |= forces[j].flags>=FORCE_GATE && forces[j].gate.room==s->room && forces[j].gate.zone==s->zone;
        for (int j=0;j<i;++j)
            if (spheres[j].room==s->room && spheres[j].zone==s->zone) found=false;
        for (int k=0;k<3;++k) {
            s->center[k]=bumper_f32(record+4+4*k);
            if (!isfinite(s->center[k])) good=false;
        }
        s->radius=bumper_f32(record+16);
        good &= found && isfinite(s->radius) && s->radius>0;
    }
    if (!good || count-aliases!=expected) { free(forces);return false; }
    e->force_spheres=sphere_count ? spheres : NULL;e->force_sphere_count=sphere_count;
    free(e->forces);e->forces=forces;e->force_count=count;return true;
}
static bool bumper_refresh(const events_t *e,event_bumper_t *out,float dt) {
    const body_t *body=&e->bodies->list[e->objects[out->event].instance];
    // The body update resolves the parent node into before/now, including
    // rigid node attachments on a movable actor.
    if (!body->inst) return false;
    if (out->cached && (!body->moving || out->epoch==e->bodies->pose_epoch)) return true;
    const float parent_scale=body->parent && body->parent->scale>1e-6f ? body->parent->scale : 1;
    float center[3]={0};
    for (int v=0;v<3;++v) for (int k=0;k<3;++k) {
        center[k]+=out->local[v][k]*(1.0f/3);
        float position=body->now.t[k];
        for (int j=0;j<3;++j) position+=body->now.r[3*k+j]/parent_scale*out->local[v][j];
        if (!isfinite(position)) return false;
        out->triangle.v[v][k]=position;
        if (!v) out->min[k]=out->max[k]=position;
        else { out->min[k]=fminf(out->min[k],position);out->max[k]=fmaxf(out->max[k],position); }
    }
    float a[3],b[3];
    for (int k=0;k<3;++k) { a[k]=out->triangle.v[1][k]-out->triangle.v[0][k];b[k]=out->triangle.v[2][k]-out->triangle.v[0][k]; }
    float *normal=out->triangle.n;
    normal[0]=a[1]*b[2]-a[2]*b[1];normal[1]=a[2]*b[0]-a[0]*b[2];normal[2]=a[0]*b[1]-a[1]*b[0];
    const float length=sqrtf(normal[0]*normal[0]+normal[1]*normal[1]+normal[2]*normal[2]);
    if (!isfinite(length) || length<=0) return false;
    for (int k=0;k<3;++k) normal[k]/=length;
    out->triangle.d=normal[0]*out->triangle.v[0][0]+normal[1]*out->triangle.v[0][1]+normal[2]*out->triangle.v[0][2];
    for (int k=0;k<3;++k) {
        float displacement=body->now.t[k]-body->before.t[k];
        for (int j=0;j<3;++j) displacement+=(body->now.r[3*k+j]-body->before.r[3*k+j])/parent_scale*center[j];
        out->velocity[k]=body->moving && dt>0 ? displacement/dt : 0;
    }
    out->cached=true;out->epoch=e->bodies->pose_epoch;return true;
}
bool events_bumpers(events_t *e,const uint8_t *data,int size) {
    int expected=0;
    for (int i=0;i<e->object_count;++i) expected+=e->objects[i].kind==EV_BUMPER;
    if (!data) return !expected && !size;
    if (size<16 || memcmp(data,"MR64BP01",8) || bumper_u16(data+10)) return false;
    const int count=bumper_u16(data+8);
    const float threshold=bumper_f32(data+12);
    if (count!=expected || size!=16+44*count || !isfinite(threshold) || threshold<0) return false;
    // The trailing candidate vector shares the bumper allocation/lifetime.
    event_bumper_t *list=calloc((size_t)(count ? count : 1),sizeof *list+sizeof(uint16_t));
    bool *seen=calloc((size_t)(e->object_count ? e->object_count : 1),sizeof *seen);
    if (!list || !seen) { free(list);free(seen);return false; }
    bool good=true;
    for (int i=0;i<count && good;++i) {
        const uint8_t *record=data+16+44*i;
        event_bumper_t *out=&list[i];
        out->event=bumper_u16(record);out->mode=bumper_u16(record+2);out->value=bumper_f32(record+4);
        if (out->event>=e->object_count || seen[out->event] || out->mode>1 || !isfinite(out->value)) { good=false;break; }
        seen[out->event]=true;
        const event_object_t *o=&e->objects[out->event];
        if (o->kind!=EV_BUMPER || !e->bodies || o->instance<0 || o->instance>=e->bodies->count) { good=false;break; }
        for (int v=0;v<3;++v) for (int k=0;k<3;++k) {
            out->local[v][k]=bumper_f32(record+8+12*v+4*k);
            good&=isfinite(out->local[v][k]);
        }
        good=good && bumper_refresh(e,out,0);
    }
    free(seen);
    if (!good) { free(list);return false; }
    free(e->bumpers);e->bumpers=list;e->bumper_count=count;e->bumper_threshold=threshold;
    e->bumper_candidates=(uint16_t *)(list+count);e->bumper_query_valid=false;
    return true;
}

bool events_inventory(events_t *e,const uint8_t *data,int size) {
    int expected=0;
    for (int i=0;i<e->object_count;++i) if ((e->objects[i].kind==EV_ZONE || e->objects[i].kind==EV_TOUCH) &&
        (e->objects[i].flags&EV_INVENTORY)) ++expected;
    if (!data) return !expected && !size;
    if (size<16 || memcmp(data,"MR64IV01",8) || bumper_u16(data+14)) return false;
    const int items=bumper_u16(data+8),pickups=bumper_u16(data+10),gates=bumper_u16(data+12);
    if (!items || items>10 || gates!=expected || size!=16+4*items+4*pickups+8*gates) return false;
    uint32_t *names=calloc((size_t)items,sizeof *names),*counts=calloc((size_t)items,sizeof *counts);
    event_inventory_pickup_t *p=calloc((size_t)pickups+1,sizeof *p);
    event_inventory_gate_t *g=calloc((size_t)gates+1,sizeof *g);
    if (!names || !counts || !p || !g) { free(names);free(counts);free(p);free(g);return false; }
    bool good=true;
    for (int i=0;i<items;++i) {
        const uint8_t *raw=data+16+4*i;
        names[i]=(uint32_t)bumper_u16(raw)<<16|bumper_u16(raw+2);
        for (int j=0;j<i;++j) if (names[i]==names[j]) good=false;
    }
    for (int i=0;i<pickups;++i) {
        const uint8_t *raw=data+16+4*items+4*i;
        p[i]=(event_inventory_pickup_t){bumper_u16(raw),bumper_u16(raw+2)};
        if (p[i].event>=e->object_count || p[i].item>=items) good=false;
        for (int j=0;j<i;++j) if (p[i].event==p[j].event) good=false;
    }
    for (int i=0;i<gates;++i) {
        const uint8_t *raw=data+16+4*items+4*pickups+8*i;
        g[i]=(event_inventory_gate_t){bumper_u16(raw),bumper_u16(raw+2),bumper_u16(raw+4),bumper_u16(raw+6)};
        if (g[i].event>=e->object_count || g[i].item>=items || !g[i].required || g[i].consume>1) good=false;
        else if (!(e->objects[g[i].event].flags&EV_INVENTORY) ||
                 (e->objects[g[i].event].kind!=EV_ZONE && e->objects[g[i].event].kind!=EV_TOUCH)) good=false;
        for (int j=0;j<i;++j) if (g[i].event==g[j].event) good=false;
    }
    if (!good) { free(names);free(counts);free(p);free(g);return false; }
    free(e->inventory_names);free(e->inventory_counts);free(e->inventory_pickup);free(e->inventory_gate);
    e->inventory_items=items;e->inventory_pickups=pickups;e->inventory_gates=gates;
    e->inventory_names=names;e->inventory_counts=counts;e->inventory_pickup=p;e->inventory_gate=g;
    return true;
}
void events_inventory_collect(events_t *e,int event) {
    for (int i=0;i<e->inventory_pickups;++i) if (e->inventory_pickup[i].event==event) {
        uint32_t *count=&e->inventory_counts[e->inventory_pickup[i].item];
        if (*count<UINT32_MAX) ++*count;
    }
}
static bool inventory_enter(events_t *e,int event) {
    for (int i=0;i<e->inventory_gates;++i) if (e->inventory_gate[i].event==event) {
        const event_inventory_gate_t *gate=&e->inventory_gate[i];
        uint32_t *count=&e->inventory_counts[gate->item];
        if (*count<gate->required) return false;
        if (gate->consume) --*count;
    }
    return true;
}

void events_reset(events_t *e) {
    for (unsigned i=0; i<e->throw_controller_count; ++i)
        e->throw_controllers[i].queue=(throw_queue_t){0};
    e->light_failed=false;
    e->bumper_query_valid=false;
    if (e->inventory_counts) memset(e->inventory_counts,0,(size_t)e->inventory_items*sizeof *e->inventory_counts);
    e->points = 0; e->checkpoint = false; e->boss_save_serial = 0; e->complete = false;
    e->pending_count = 0; e->fired = 0;
    e->damage_samples=0; e->damage_integral=0;
    for (int i = 0; i < e->object_count; ++i) {
        e->enabled[i] = (e->objects[i].flags & EV_ENABLED) && !(e->objects[i].flags & EV_TEMPLATE);
        e->inside[i] = false;
        e->counter[i] = e->objects[i].counter;
        if (e->bodies && e->objects[i].instance >= 0 && e->objects[i].instance < e->bodies->count)
            e->bodies->list[e->objects[i].instance].enabled = e->enabled[i];
    }
}

static bool water_at(void *ctx,const float p[3],float band,float *surface);
static void water_sample(void *ctx,int room,const float p[3],const float params[SWIM_PARAMS],water_sample_t *sample);
static void bumper_contact(void *ctx,const float p[3],float v[3],float radius,float dt,int owner);
static void bumper_at(void *ctx,const float p[3],float v[3],float radius,float dt) {
    bumper_contact(ctx,p,v,radius,dt,-1);
}
static void force_at(void *ctx,const float p[3],float acceleration[3]);
static float zone_weight(void *ctx,int room,unsigned zone,const float p[3]) {
    const events_t *e=ctx;
    for (int i=0;i<e->force_sphere_count;++i) {
        const force_sphere_t *s=&e->force_spheres[i];
        if (s->room!=room || s->zone!=zone) continue;
        const float x=p[0]-s->center[0], y=p[1]-s->center[1], z=p[2]-s->center[2];
        return fmaxf(0,1-sqrtf(x*x+y*y+z*z)/s->radius);
    }
    return 1;
}
static bool force_enabled(void *ctx,int room,unsigned zone) {
    const events_t *e=ctx;
    for (int n=0;n<e->force_count;++n) {
        const event_force_t *f=&e->forces[n];
        if (f->flags<FORCE_GATE || f->gate.room!=room || f->gate.zone!=zone) continue;
        for (int i=f->event;i>=0;i=e->objects[i].parent) if (!e->enabled[i]) return false;
    }
    return true;
}
void events_bind_world(events_t *e,world_t *world) {
    world->zone_damage=events_damage_rate;
    world->zone_damage_ctx=e;
    e->water_room=INT_MIN;
    if (e->water_count) { world->water_at=water_at;world->water_sample=water_sample;world->water_ctx=e; }
    world->movable_bumper_at=e->bumper_count ? bumper_contact : NULL;
    world->bumper_at=e->bumper_count ? bumper_at : NULL;world->bumper_ctx=e;
    bool points=false,gates=false;
    for(int i=0;i<e->force_count;++i) {
        gates|=e->forces[i].flags>=FORCE_GATE;points|=e->forces[i].flags<FORCE_GATE;
    }
    world->zone_acceleration=points ? force_at : NULL;world->zone_acceleration_ctx=e;
    world->zone_weight=e->force_sphere_count ? zone_weight : NULL;
    world->zone_enabled=gates ? force_enabled : NULL;world->zone_enabled_ctx=e;
}

static bool zone_local(const events_t *e,int index,const float p[3],float local[3]) {
    int frame=index;
    while (frame>=0 && e->objects[frame].instance<0) frame=e->objects[frame].parent;
    if (e->bodies && frame>=0 && e->objects[frame].instance<e->bodies->count) {
        const body_t *b=&e->bodies->list[e->objects[frame].instance];
        const float *r=b->now.r;
        float center[3];events_position(e,index,center);
        const float d[3]={p[0]-center[0],p[1]-center[1],p[2]-center[2]};
        const float det=r[0]*(r[4]*r[8]-r[5]*r[7])-r[1]*(r[3]*r[8]-r[5]*r[6])+r[2]*(r[3]*r[7]-r[4]*r[6]);
        if (fabsf(det)<1e-12f) return false;
        // Sub-objects inherit a parent's orientation, not its visual body scale.
        // Retain the zone's own OBJSTR scale, including nonuniform axes.
        const float parent_scale=frame!=index ? b->scale :
            b->parent && b->parent->scale>1e-6f ? b->parent->scale : 1;
        const float factor=parent_scale/det;
        local[0]=((r[4]*r[8]-r[5]*r[7])*d[0]+(r[2]*r[7]-r[1]*r[8])*d[1]+(r[1]*r[5]-r[2]*r[4])*d[2])*factor;
        local[1]=((r[5]*r[6]-r[3]*r[8])*d[0]+(r[0]*r[8]-r[2]*r[6])*d[1]+(r[2]*r[3]-r[0]*r[5])*d[2])*factor;
        local[2]=((r[3]*r[7]-r[4]*r[6])*d[0]+(r[1]*r[6]-r[0]*r[7])*d[1]+(r[0]*r[4]-r[1]*r[3])*d[2])*factor;
    } else {
        float center[3]; events_position(e,index,center);
        for (int k=0;k<3;++k) local[k]=p[k]-center[k];
    }
    return true;
}

static bool damage_contains(const events_t *e,int index,const float p[3]) {
    const event_object_t *o=&e->objects[index];
    float local[3];
    if (!zone_local(e,index,p,local)) return false;
    for (int k=0;k<3;++k)
        if (local[k]<fminf(o->box[k],o->box[k+3]) || local[k]>fmaxf(o->box[k],o->box[k+3])) return false;
    return true;
}

static void force_at(void *ctx,const float p[3],float acceleration[3]) {
    const events_t *e=ctx;
    for (int k=0;k<3;++k) acceleration[k]=0;
    for (int n=0;n<e->force_count;++n) {
        const event_force_t *f=&e->forces[n];
        if (f->flags>=FORCE_GATE) continue;
        bool enabled=true;
        for (int i=f->event;i>=0;i=e->objects[i].parent) enabled&=e->enabled[i];
        if (!enabled || !damage_contains(e,f->event,p)) continue;
        const body_t *b=&e->bodies->list[e->objects[f->event].instance];
        const float parent_scale=b->parent && b->parent->scale>1e-6f ? b->parent->scale : 1;
        float d[3];
        for (int k=0;k<3;++k) {
            float origin=b->now.t[k];
            for (int j=0;j<3;++j) origin+=b->now.r[3*k+j]/parent_scale*f->origin[j];
            d[k]=p[k]-origin;
        }
        const float radius2=d[2]*d[2]+d[0]*d[0]+d[1]*d[1];
        if (radius2<.1f) continue;
        const float scale=f->magnitude/((f->flags&1) ? radius2 : sqrtf(radius2));
        for (int k=0;k<3;++k) acceleration[k]+=d[k]*scale;
    }
}

static bool water_at(void *ctx,const float p[3],float band,float *surface) {
    const events_t *e=ctx;
    const float feet[3]={p[0],p[1]-band,p[2]};
    for (int n=0;n<e->water_count;++n) {
        const int index=e->water_objects[n];
        const event_object_t *o=&e->objects[index];
        bool enabled=true;
        for (int i=index;i>=0;i=e->objects[i].parent) enabled&=e->enabled[i];
        if (!enabled || !damage_contains(e,index,o->kind==EV_SUBMERGED ? p : feet)) continue;
        // Fully submerged passage volumes have no exposed water surface.
        if (o->kind==EV_SUBMERGED) { *surface=FLT_MAX;return true; }
        if (!e->bodies || o->instance<0) continue;
        const body_t *b=&e->bodies->list[o->instance];
        const float parent_scale=b->parent && b->parent->scale>1e-6f ? b->parent->scale : 1;
        *surface=b->now.t[1]+b->now.r[4]/parent_scale*fmaxf(o->box[1],o->box[4]);
        return true;
    }
    return false;
}

// Normal water has independent underwater, surface and restoring-force bands.
// Accumulate forces so overlapping authored volumes retain their effects.
static void water_sample(void *ctx,int room,const float p[3],const float params[SWIM_PARAMS],water_sample_t *sample) {
    events_t *e=ctx;
    *sample=(water_sample_t){.gravity=1};
    if (e->water_room!=room) {
        e->water_room=room;
        e->water_first=e->water_count;
        e->water_end=0;
        for (int n=0;n<e->water_count;++n) {
            if (e->objects[e->water_objects[n]].room!=room) continue;
            if (n<e->water_first) e->water_first=n;
            e->water_end=n+1;
        }
    }
    for (int n=e->water_first;n<e->water_end;++n) {
        const int index=e->water_objects[n];
        const event_object_t *o=&e->objects[index];
        if (o->room!=room || !(o->flags&EV_WATER_PLAYER)) continue;
        bool enabled=true;
        for (int i=index;i>=0;i=e->objects[i].parent) enabled&=e->enabled[i];
        if (!enabled) continue;
        if (o->kind==EV_SUBMERGED) {
            if (damage_contains(e,index,p)) {
                if (!sample->mode) sample->mode=2;
                sample->gravity-=1;sample->drag+=params[SWIM_DRAG];
            }
            continue;
        }
        if (!e->bodies || o->instance<0 || o->instance>=e->bodies->count) continue;
        float local[3];
        if (!zone_local(e,index,p,local)) continue;
        const float lo[3]={fminf(o->box[0],o->box[3]),fminf(o->box[1],o->box[4]),fminf(o->box[2],o->box[5])};
        const float hi[3]={fmaxf(o->box[0],o->box[3]),fmaxf(o->box[1],o->box[4]),fmaxf(o->box[2],o->box[5])};
        if (local[0]<lo[0] || local[0]>hi[0] || local[2]<lo[2] || local[2]>hi[2] || local[1]<lo[1]) continue;
        const float depth=hi[1]-local[1],band=params[SWIM_BAND];
        if ((o->flags&EV_WATER_UNDER) && depth>=band) {
            if (!sample->mode) sample->mode=2;
            sample->gravity-=1;sample->drag+=params[SWIM_DRAG];
        }
        if ((o->flags&EV_WATER_SURFACE) && depth>=-band && depth<=band) {
            sample->mode=3;sample->drag+=params[SWIM_DRAG];
        }
        if ((o->flags&EV_WATER_BUOYANCY) && depth>=-params[SWIM_BUOYANCY_TOP] && depth<=band) {
            const body_t *b=&e->bodies->list[o->instance];
            const float parent_scale=b->parent && b->parent->scale>1e-6f ? b->parent->scale : 1;
            const float vertical_scale=b->now.r[4]/parent_scale;
            sample->gravity-=1+params[SWIM_BUOYANCY]*(depth+params[SWIM_BUOYANCY_TOP])*vertical_scale;
        }
    }
}

static float damage_rate(const events_t *e,int receiver,const float p[3]) {
    float rate=0;
    for (int k=0;k<e->damage_count;++k) {
        const int i=e->damage_objects[k];
        const event_object_t *zone=&e->objects[i];
        bool applies=receiver<0 && (zone->flags&EV_DAMAGE_PLAYER);
        if (receiver>=0 && (zone->flags&EV_NAMED_ACTIVATORS)) {
            uint32_t range=(uint32_t)zone->counter;
            unsigned first=range>>16, count=range&0xffff;
            for (unsigned n=first;n<first+count;++n) applies |= e->targets[n]==receiver;
        }
        if (!applies) continue;
        bool enabled=true;
        for (int parent=i;parent>=0;parent=e->objects[parent].parent)
            if (parent>=e->object_count || !e->enabled[parent]) { enabled=false; break; }
        if (enabled && damage_contains(e,i,p)) rate+=zone->damage;
    }
    return rate;
}

float events_actor_damage(const events_t *e,int receiver,const float p[3]) {
    return damage_rate(e,receiver,p);
}

float events_damage_rate(void *ctx,const float p[3],float dt) {
    events_t *e=ctx;
    float rate=damage_rate(e,-1,p);
    if (rate>0 && dt>0) { ++e->damage_samples; e->damage_integral+=rate*dt; }
    return rate;
}

static void set_enabled(events_t *e, int target, bool on) {
    e->enabled[target] = on;
    const int inst = e->objects[target].instance;
    if (e->bodies && inst >= 0 && inst < e->bodies->count) e->bodies->list[inst].enabled = on;
}

static void queue_list(events_t *e, int object, int list, int counter_value);

static void run(events_t *e, const event_action_t *a) {
    ++e->fired;
    if (a->kind == ACT_COMPLETE) { e->complete = true; return; }
    if (a->kind == ACT_POINTS) { e->points += (int)a->value; return; }
    if (a->kind == ACT_BOSS_SAVE) { e->checkpoint = true; ++e->boss_save_serial; return; }
    for (int t = 0; t < a->target_count; ++t) {
        const int target = e->targets[a->first_target + t];
        if (a->kind == ACT_ENABLE) { set_enabled(e, target, true); continue; }
        if (a->kind == ACT_DISABLE) { set_enabled(e, target, false); continue; }
        if (a->kind != ACT_MESSAGE) continue;
        const int inst = e->objects[target].instance;
        body_t *b = e->bodies && inst >= 0 && inst < e->bodies->count ? &e->bodies->list[inst] : NULL;
        for (int m = 0; m < a->message_count; ++m) {
            const int to = a->messages[m][0], what = a->messages[m][1];
            if (to == TO_PATH && b) {
                for (int k = 0; k < 3; ++k) {
                    if (what == MSG_ON) b->on[k] = true;
                    if (what == MSG_OFF) b->on[k] = false;
                    if (what == MSG_FORWARD) b->dir[k] = 1;
                    if (what == MSG_BACKWARD) b->dir[k] = -1;
                    if (what == MSG_REVERSE) b->dir[k] = -b->dir[k];
                }
                b->awake = true;   // messaged paths keep running out of sight (traced BRIDGE segment)
            } else if (to == TO_OBJECT && (what == MSG_ENABLE || what == MSG_DISABLE)) {
                set_enabled(e, target, what == MSG_ENABLE);
            } else if (to == TO_FACTORY) {
                if (what==MSG_ON || what==MSG_OFF) e->counter[target]=what==MSG_ON;
                if (e->factory_message) e->factory_message(e->factory_ctx,target,what);
            } else if (to==TO_CONTROLLER && what>=MSG_THROW0 && what<=MSG_THROW2) {
                event_throw_controller_t *controller=events_throw_controller(e,target);
                if (controller) throw_queue_push(&controller->queue,what-MSG_THROW0);
            } else if (to == TO_CONTROLLER && what == MSG_WAKE) {
                if (e->wake) e->wake(e->wake_ctx, target);   // actors_wake (Gog)
            } else if (to==TO_LIGHT && (what==MSG_LIGHT_SET || what==MSG_LIGHT_FADE)) {
                const event_light_message_t *parameter=NULL;
                const unsigned action=(unsigned)(a-e->actions);
                for(unsigned i=0;i<e->light_message_count;++i)
                    if(e->light_messages[i].action==action && e->light_messages[i].slot==m){parameter=&e->light_messages[i];break;}
                if(!parameter || !e->light_message || !e->light_message(e->light_ctx,(unsigned)target,parameter->fraction,parameter->period))e->light_failed=true;
            } else if (to == TO_OBJECT && what == MSG_DIE) {
                if (e->die) e->die(e->die_ctx,target);
            } else if ((to == TO_COUNTER && what == MSG_ADD) || to == TO_COUNTER_DELTA ||
                       to == TO_COUNTER_XOR || to == TO_COUNTER_SET) {
                if (to == TO_COUNTER_XOR) e->counter[target] ^= what;
                else if (to == TO_COUNTER_SET) e->counter[target] = what;
                else {
                    const int delta = to == TO_COUNTER ? 1 : (int8_t)what;
                    e->counter[target] = (int32_t)((uint32_t)e->counter[target] + (uint32_t)delta);
                }
                queue_list(e, target, EV_ACTIONS, e->counter[target]);
            }
        }
    }
}

bool events_queue_action(events_t *e, int index) {
    if (index < 0 || index >= e->action_count) return false;
    const event_action_t *action = &e->actions[index];
    if (action->delay <= 0) run(e, action);
    else {
        if (e->pending_count >= EVENTS_PENDING) return false;
        e->pending[e->pending_count++] = (event_pending_t){(uint16_t)index, action->delay};
    }
    return true;
}

// Runs or schedules an object's action list (counter lists filter by value).
static void queue_list(events_t *e, int object, int list, int counter_value) {
    const event_object_t *o = &e->objects[object];
    for (int k = 0; k < o->lists[list][1]; ++k) {
        const int index = o->lists[list][0] + k;
        const event_action_t *a = &e->actions[index];
        if (list == EV_ACTIONS && a->condition >= 0 && a->condition != counter_value) continue;
        events_queue_action(e, index);
    }
}

// World-space zone box of an object (zones on bodies follow the body).
void events_position(const events_t *e, int i, float out[3]) {
    const event_object_t *o = &e->objects[i];
    if (e->bodies && o->instance >= 0 && o->instance < e->bodies->count) {
        memcpy(out, e->bodies->list[o->instance].now.t, 3 * sizeof(float));
        return;
    }
    memcpy(out, o->pos, 3 * sizeof(float));
    if (o->parent >= 0) {
        const event_object_t *p = &e->objects[o->parent];
        const int inst = p->instance;
        if (e->bodies && inst >= 0 && inst < e->bodies->count) {
            const xform_t *x = &e->bodies->list[inst].now;
            const float l[3] = {out[0], out[1], out[2]};
            for (int k = 0; k < 3; ++k)
                out[k] = x->r[3 * k] * l[0] + x->r[3 * k + 1] * l[1] + x->r[3 * k + 2] * l[2] + x->t[k];
        } else {
            float parent[3];
            events_position(e, o->parent, parent);
            for (int k = 0; k < 3; ++k) out[k] += parent[k];
        }
    }
}

static void zone_box(const events_t *e, int i, float lo[3], float hi[3]) {
    const event_object_t *o = &e->objects[i];
    for (int k = 0; k < 3; ++k) {
        const float a = o->box[k], b = o->box[k + 3];
        lo[k] = (a < b ? a : b);
        hi[k] = (a < b ? b : a);
    }
    // Touch sensors are flat plates: Max touches them from up to his radius
    // away (above a floor plate, either side of a wall plate such as Gog's
    // button), with a margin at the edges.
    if (o->kind == EV_TOUCH) {
        int thin = 0;
        for (int k = 1; k < 3; ++k) if (hi[k] - lo[k] < hi[thin] - lo[thin]) thin = k;
        for (int k = 0; k < 3; ++k) {
            if (k != thin) lo[k] -= TOUCH_EDGE, hi[k] += TOUCH_EDGE;
            else if (k == 1) hi[k] += TOUCH_REACH;
            else lo[k] -= TOUCH_REACH, hi[k] += TOUCH_REACH;
        }
    }
}

static bool zone_contains(const events_t *e, int i, const float p[3], const float lo[3], const float hi[3]) {
    float local[3];
    if (!zone_local(e,i,p,local)) return false;
    for (int k=0; k<3; ++k) if (local[k]<lo[k] || local[k]>hi[k]) return false;
    return true;
}

void events_tick(events_t *e, float dt, const float p[3]) {
    for (int i = 0; i < e->object_count; ++i) {
        const event_object_t *o = &e->objects[i];
        if (!(o->flags & EV_HAS_ZONE) || (o->kind != EV_ZONE && o->kind != EV_TOUCH)) continue;
        bool now = false;
        bool enabled=true;
        for (int parent=i;parent>=0;parent=e->objects[parent].parent) enabled&=e->enabled[parent];
        if (enabled) {
            float lo[3], hi[3];
            zone_box(e, i, lo, hi);
            if (!(o->flags & EV_NAMED_ACTIVATORS) || (o->flags & EV_ALSO_PLAYER))
                now = zone_contains(e,i,p,lo,hi);
            if (o->flags & EV_NAMED_ACTIVATORS) {
                unsigned first = o->activator_range >> 16, count = o->activator_range & 0xffff;
                for (unsigned k=first; !now && k<first+count; ++k) {
                    int target = e->targets[k];
                    bool active = true;
                    for (int j=target; j>=0; j=e->objects[j].parent) active &= e->enabled[j];
                    if (!active) continue;
                    float position[3];
                    events_position(e,target,position);
                    now = zone_contains(e,i,position,lo,hi);
                }
            }
        }
        if (now && !e->inside[i]) {
            if (inventory_enter(e,i)) {
                queue_list(e, i, EV_ENTER, -1);
                queue_list(e, i, EV_TRIGGER, -1);
            }
        } else if (!now && e->inside[i]) {
            queue_list(e, i, EV_EXIT, -1);
        }
        e->inside[i] = now;
    }
    for (int k = 0; k < e->pending_count;) {
        e->pending[k].wait -= dt;
        if (e->pending[k].wait <= 0) {
            const uint16_t action = e->pending[k].action;
            e->pending[k] = e->pending[--e->pending_count];
            run(e, &e->actions[action]);
        } else {
            ++k;
        }
    }
}

void events_fire(events_t *e, int object, int list, bool disable) {
    if (object < 0 || object >= e->object_count) return;
    queue_list(e, object, list, -1);
    if (disable) events_tree(e,object,false);
}

// Scene order is parent-before-child. Reset a proven factory lineage without
// affecting any sibling, then rebuild derived transforms after the spawn.
void events_tree(events_t *e,int root,bool reset) {
    if(e->light_tree && !e->light_tree(e->light_ctx,root,reset ? EV_LINEAGE_BIRTH : EV_LINEAGE_RETIRE))e->light_failed=true;
    for (int i=root;i<e->object_count;++i) {
        int ancestor=i;
        while (ancestor>=0 && ancestor!=root) ancestor=e->objects[ancestor].parent;
        if (ancestor!=root) continue;
        set_enabled(e,i,reset && (e->objects[i].flags&EV_ENABLED));
        e->inside[i]=false;
        if (!reset) continue;
        e->counter[i]=e->objects[i].counter;
        const int instance=e->objects[i].instance;
        if (!e->bodies || instance<0) continue;
        body_t *b=&e->bodies->list[instance];
        b->awake=false;
        for (int k=0;k<3;++k) {
            const path_level_t *l=&b->inst->path[k];
            b->theta[k]=l->kind==PATH_CONVEYOR ? 0 : l->theta0;
            b->linear[k]=l->kind==PATH_CONVEYOR ? l->conveyor.start : l->position[0];
            b->on[k]=b->inst->path[k].flags&PATH_ON;
            b->dir[k]=(b->inst->path[k].flags&PATH_BACKWARD) ? -1 : 1;
        }
    }
}

static void bumper_contact(void *ctx,const float p[3],float v[3],float radius,float dt,int owner) {
    events_t *e=ctx;
    bool fits=e->bumper_query_valid && e->bumper_query_epoch==e->bodies->pose_epoch;
    for (int k=0;fits && k<3;++k)
        fits=fabsf(p[k]-e->bumper_query_center[k])+radius<=e->bumper_query_reach;
    if (!fits) {
        memcpy(e->bumper_query_center,p,sizeof e->bumper_query_center);
        e->bumper_query_reach=radius+.25f;
        e->bumper_candidates_count=0;
        for (int i=0;i<e->bumper_count;++i) {
            event_bumper_t *b=&e->bumpers[i];
            if (!bumper_refresh(e,b,dt)) continue;
            bool near=true;
            const float reach=e->bumper_query_reach+.001f;
            for (int k=0;near && k<3;++k)
                near=p[k]>=b->min[k]-reach && p[k]<=b->max[k]+reach;
            if (near) e->bumper_candidates[e->bumper_candidates_count++]=(uint16_t)i;
        }
        e->bumper_query_epoch=e->bodies->pose_epoch;e->bumper_query_valid=true;
    }
    for (int candidate=0;candidate<e->bumper_candidates_count;++candidate) {
        const int i=e->bumper_candidates[candidate];
        event_bumper_t *b=&e->bumpers[i];
        bool inside=true;
        for (int k=0;k<3;++k) inside&=p[k]>=b->min[k]-radius && p[k]<=b->max[k]+radius;
        for (int parent=b->event;inside && parent>=0;parent=e->objects[parent].parent) inside=e->enabled[parent] && parent!=owner;
        if (!inside) continue;
        const level_tri_t *t=&b->triangle;const float *n=t->n;
        const float distance=n[0]*p[0]+n[1]*p[1]+n[2]*p[2]-t->d;
        if (distance<0 || distance>radius) continue;
        const float along=n[0]*v[0]+n[1]*v[1]+n[2]*v[2];
        const float surface=n[0]*b->velocity[0]+n[1]*b->velocity[1]+n[2]*b->velocity[2];
        const float relative=along-surface;
        if (relative>=e->bumper_threshold) continue;
        float nearest[3];world_closest_on_tri(p,t->v[0],t->v[1],t->v[2],nearest);
        float d2=0;
        for (int k=0;k<3;++k) { const float delta=p[k]-nearest[k];d2+=delta*delta; }
        if (d2>radius*radius) continue;
        const float target=b->mode ? surface-b->value : fminf(relative,0)*b->value;
        for (int k=0;k<3;++k) v[k]+=n[k]*(target-along);
        int32_t *serial=&e->counter[b->event];
        *serial=*serial==INT32_MAX ? INT32_MIN : *serial+1;
        if (e->bumper_sound) e->bumper_sound(i,(uint32_t)*serial,p);
        queue_list(e,b->event,EV_ENTER,-1);
    }
}
