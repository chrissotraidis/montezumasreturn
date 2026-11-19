#include "events.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <float.h>

_Static_assert(sizeof(event_object_t) == 80, "event object layout");
_Static_assert(sizeof(event_action_t) == 28, "event action layout");

enum { ACT_MESSAGE = 1, ACT_ENABLE = 2, ACT_DISABLE = 3, ACT_COMPLETE = 16,
       ACT_POINTS = 17, ACT_BOSS_SAVE = 18 };
enum { TO_PATH = 1, TO_OBJECT = 2, TO_COUNTER = 3, TO_FACTORY = 4, TO_CONTROLLER = 6 };
#define TOUCH_REACH 0.7f    // Max's radius plus a margin
#define TOUCH_EDGE 0.1f
enum { MSG_ON = 1, MSG_OFF = 2, MSG_FORWARD = 3, MSG_BACKWARD = 4, MSG_ENABLE = 5, MSG_DISABLE = 6,
       MSG_ADD = 7, MSG_WAKE = 10, MSG_DIE = 11 };

bool events_init(events_t *e, const uint8_t *data, int size, bodies_t *bodies) {
    if (!data || size < 16 || memcmp(data, "MR64EV03", 8))
        return false;
    memset(e, 0, sizeof *e);
    e->object_count = data[8] << 8 | data[9];
    const int actions = data[10] << 8 | data[11];
    e->action_count = actions;
    e->objects = (const event_object_t *)(data + 16);
    e->actions = (const event_action_t *)(data + 16 + 80 * e->object_count);
    e->targets = (const uint16_t *)(data + 16 + 80 * e->object_count + 28 * actions);
    e->bodies = bodies;
    const size_t n = (size_t)(e->object_count > 0 ? e->object_count : 1);
    e->enabled = calloc(n, sizeof(bool));
    e->inside = calloc(n, sizeof(bool));
    e->counter = calloc(n, sizeof(int32_t));
    for (int i=0;i<e->object_count;++i)
        e->damage_count+=e->objects[i].kind==EV_DAMAGE && (e->objects[i].flags&EV_DAMAGE_PLAYER) && e->objects[i].damage>0;
    e->damage_objects=malloc((size_t)(e->damage_count ? e->damage_count : 1)*sizeof(int));
    int damage=0;
    for (int i=0;i<e->object_count;++i)
        if (e->objects[i].kind==EV_DAMAGE && (e->objects[i].flags&EV_DAMAGE_PLAYER) && e->objects[i].damage>0)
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

void events_reset(events_t *e) {
    e->points = 0; e->checkpoint = false; e->complete = false;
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
static void water_sample(void *ctx,const float p[3],const float params[SWIM_PARAMS],water_sample_t *sample);
void events_bind_world(events_t *e,world_t *world) {
    world->zone_damage=events_damage_rate;
    world->zone_damage_ctx=e;
    if (e->water_count) { world->water_at=water_at;world->water_sample=water_sample;world->water_ctx=e; }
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
static void water_sample(void *ctx,const float p[3],const float params[SWIM_PARAMS],water_sample_t *sample) {
    const events_t *e=ctx;
    *sample=(water_sample_t){.gravity=1};
    for (int n=0;n<e->water_count;++n) {
        const int index=e->water_objects[n];
        const event_object_t *o=&e->objects[index];
        if (!(o->flags&EV_WATER_PLAYER)) continue;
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

float events_damage_rate(void *ctx,const float p[3],float dt) {
    events_t *e=ctx;
    float rate=0;
    for (int k=0;k<e->damage_count;++k) {
        const int i=e->damage_objects[k];
        bool enabled=true;
        for (int parent=i;parent>=0;parent=e->objects[parent].parent)
            if (parent>=e->object_count || !e->enabled[parent]) { enabled=false; break; }
        if (enabled && damage_contains(e,i,p)) rate+=e->objects[i].damage;
    }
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
    if (a->kind == ACT_BOSS_SAVE) { e->checkpoint = true; return; }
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
                }
                b->awake = true;   // messaged paths keep running out of sight (traced BRIDGE segment)
            } else if (to == TO_OBJECT && (what == MSG_ENABLE || what == MSG_DISABLE)) {
                set_enabled(e, target, what == MSG_ENABLE);
            } else if (to == TO_FACTORY) {
                if (what==MSG_ON || what==MSG_OFF) e->counter[target]=what==MSG_ON;
                if (e->factory_message) e->factory_message(e->factory_ctx,target,what);
            } else if (to == TO_CONTROLLER && what == MSG_WAKE) {
                if (e->wake) e->wake(e->wake_ctx, target);   // actors_wake (Gog)
            } else if (to == TO_OBJECT && what == MSG_DIE) {
                if (e->die) e->die(e->die_ctx,target);
            } else if (to == TO_COUNTER && what == MSG_ADD) {
                queue_list(e, target, EV_ACTIONS, ++e->counter[target]);
            }
        }
    }
}

// Runs or schedules an object's action list (counter lists filter by value).
static void queue_list(events_t *e, int object, int list, int counter_value) {
    const event_object_t *o = &e->objects[object];
    for (int k = 0; k < o->lists[list][1]; ++k) {
        const int index = o->lists[list][0] + k;
        const event_action_t *a = &e->actions[index];
        if (list == EV_ACTIONS && a->condition >= 0 && a->condition != counter_value) continue;
        if (a->delay <= 0) { run(e, a); continue; }
        if (e->pending_count < EVENTS_PENDING)
            e->pending[e->pending_count++] = (event_pending_t){(uint16_t)index, a->delay};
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
            float local[3];
            now = zone_local(e,i,p,local) && local[0] >= lo[0] && local[0] <= hi[0] &&
                  local[1] >= lo[1] && local[1] <= hi[1] && local[2] >= lo[2] && local[2] <= hi[2];
        }
        if (now && !e->inside[i]) {
            queue_list(e, i, EV_ENTER, -1);
            queue_list(e, i, EV_TRIGGER, -1);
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
            b->theta[k]=b->inst->path[k].theta0;
            b->linear[k]=b->inst->path[k].position[0];
            b->on[k]=b->inst->path[k].flags&PATH_ON;
            b->dir[k]=1;
        }
    }
}
