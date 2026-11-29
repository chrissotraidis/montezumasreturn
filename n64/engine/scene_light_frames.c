#include "scene_light_frames.h"
#include <math.h>
#include <float.h>
#include <string.h>
#include <stddef.h>

static bool own_direction(const float a[9],const float direction[3],double local[3]){
    const double inverse[9]={
        (double)a[4]*a[8]-(double)a[5]*a[7],(double)a[2]*a[7]-(double)a[1]*a[8],(double)a[1]*a[5]-(double)a[2]*a[4],
        (double)a[5]*a[6]-(double)a[3]*a[8],(double)a[0]*a[8]-(double)a[2]*a[6],(double)a[2]*a[3]-(double)a[0]*a[5],
        (double)a[3]*a[7]-(double)a[4]*a[6],(double)a[1]*a[6]-(double)a[0]*a[7],(double)a[0]*a[4]-(double)a[1]*a[3]};
    const double determinant=a[0]*inverse[0]+a[1]*inverse[3]+a[2]*inverse[6];
    if(!isfinite(determinant) || determinant==0)return false;
    for(unsigned i=0;i<3;++i){
        local[i]=0;
        for(unsigned j=0;j<3;++j)local[i]+=inverse[3*i+j]/determinant*direction[j];
        if(!isfinite(local[i]))return false;
    }
    return true;
}
static bool body_frame(void *ctx,const scene_light_def_t *d,float position[3],float direction[3],bool *active){
    const scene_light_frames_t *frames=ctx;
    const events_t *e=frames->events;
    if(!e || d->event>=e->object_count)return false;
    const ptrdiff_t index=d-frames->definitions;
    if(index<0 || (unsigned)index>=frames->count)return false;
    const event_object_t *o=&e->objects[d->event];
    if(o->instance<0 || o->instance>=e->bodies->count)return false;
    const body_t *b=&e->bodies->list[o->instance];
    bool enabled=true;
    unsigned visited=0;
    for(int parent=d->event;parent>=0;parent=e->objects[parent].parent){
        if(parent>=e->object_count || ++visited>(unsigned)e->object_count)return false;
        enabled&=e->enabled[parent];
    }
    *active=enabled && b->enabled && (frames->seen & ((1ull<<d->home)|b->also));
    if(!*active)return true;
    if(d->flags&SCENE_LIGHT_PROJECTILE){
        // DIZZY's getter matches DLIGHT, including when its visual mesh
        // pitches or scales away from the actor's gameplay origin.
        const int instance=e->objects[d->owner].instance;
        memcpy(position,e->bodies->list[instance].now.t,3*sizeof(float));
        memset(direction,0,3*sizeof(float));
        return true;
    }
    memcpy(position,b->now.t,3*sizeof(float));
    // The native light callback transforms LIGHT_DIR through the supplied
    // parent frame, without its own OBJSTR rotation/scale. Remove that local
    // placement from the completed body basis (own paths are not admitted).
    const double *local=frames->own_direction[index];
    if(local[0]==0 && local[1]==0 && local[2]==0){
        for(unsigned k=0;k<9;++k)if(!isfinite(b->now.r[k]))return false;
        memset(direction,0,3*sizeof *direction);return true;
    }
    for(unsigned i=0;i<3;++i){
        double component=0;
        for(unsigned j=0;j<3;++j){
            component+=(double)b->now.r[3*i+j]*local[j];
        }
        if(!isfinite(component) || fabs(component)>FLT_MAX)return false;
        direction[i]=(float)component;
    }
    return true;
}

bool scene_lights_bind_bodies(scene_lights_t *scene,scene_light_frames_t *frames,const events_t *e){
    if(!scene || !frames || !scene->defs || !scene->count || scene->count>SCENE_LIGHT_MAX || !e || !e->objects || !e->enabled ||
       e->object_count!=(int)scene->events || !e->bodies || !e->bodies->list || e->bodies->room_count!=(int)scene->rooms)return false;
    scene_light_frames_t next={.events=e,.definitions=scene->defs,.count=scene->count};
    for(unsigned i=0;i<scene->count;++i){
        const scene_light_def_t *d=&scene->defs[i];
        if(d->event>=e->object_count || d->home>=scene->rooms)return false;
        const event_object_t *o=&e->objects[d->event];
        if(o->instance<0 || o->instance>=e->bodies->count || o->room!=d->home ||
           ((o->flags&EV_TEMPLATE)!=0)!=((d->flags&(SCENE_LIGHT_TEMPLATE|SCENE_LIGHT_CARRIER|SCENE_LIGHT_PROJECTILE))!=0))return false;
        if(d->flags&SCENE_LIGHT_PROJECTILE){
            if(o->parent<0 || o->parent>=e->object_count)return false;
            const event_object_t *owner=&e->objects[o->parent];
            if(!(owner->flags&EV_TEMPLATE) || owner->instance<0 || owner->instance>=e->bodies->count ||
               owner->room!=o->room)return false;
        }
        const body_t *b=&e->bodies->list[o->instance];
        if(!b->inst || b->inst->room!=d->home || b->inst->path_count || b->tri_count || b->sphere ||
           (b->inst->flags&(OBJECT_COLLIDE|OBJECT_SPHERE)))return false;
        // Own paths and geometry offsets need additional native semantics.
        for(unsigned k=0;k<3;++k){
            if(!isfinite(b->inst->rotation[k]) || b->inst->position[k]!=d->position[k] ||
               b->inst->scale[k]!=d->scale[k] || b->inst->body_offset[k]!=0)return false;
        }
        // Empty point lights use the object frame's translation. BODY_ROTATION
        // belongs to drawable geometry and does not alter that point position.
        // Directional geometry-frame semantics remain outside this admission.
        for(unsigned k=0;k<9;++k)
            if(!isfinite(b->inst->body_basis[k]) ||
               (d->kind!=LIGHT_POINT && b->inst->body_basis[k]!=(k%4==0 ? 1 : 0)))return false;
        if(!(d->flags&SCENE_LIGHT_TEMPLATE) && !own_direction(b->place.r,d->direction,next.own_direction[i]))return false;
        for(unsigned j=0;j<i;++j)if(o->instance==e->objects[scene->defs[j].event].instance)return false;
        unsigned visited=0;
        for(int parent=d->event;parent>=0;parent=e->objects[parent].parent)
            if(parent>=e->object_count || ++visited>(unsigned)e->object_count)return false;
    }
    for(unsigned i=0;i<scene->count;++i)if(scene->defs[i].flags&SCENE_LIGHT_PROJECTILE)
        scene->defs[i].owner=e->objects[scene->defs[i].event].parent;
    *frames=next;
    scene_lights_bind_frames(scene,body_frame,frames);
    return true;
}

bool scene_light_frames_visible(scene_light_frames_t *frames,const int *rooms,unsigned count){
    if(!frames || !frames->events || !frames->events->bodies || (count && !rooms))return false;
    uint64_t seen=0;
    for(unsigned i=0;i<count;++i){
        if(rooms[i]<0 || rooms[i]>=frames->events->bodies->room_count || rooms[i]>=64)return false;
        seen|=1ull<<rooms[i];
    }
    frames->seen=seen;return true;
}

static bool light_message(void *ctx,unsigned event,float fraction,float period){
    scene_lights_t *scene=ctx;
    for(unsigned i=0;i<scene->count;++i){
        const scene_light_def_t *d=&scene->defs[i];
        if(d->event==event && (d->flags&SCENE_LIGHT_PROJECTILE)){
            const scene_light_frames_t *frames=scene->frame_ctx;
            return scene_lights_message(scene,event,fraction,period,frames->events->enabled[d->owner]);
        }
    }
    return scene_lights_fraction(scene,event,fraction,period);
}
static bool light_tree(void *ctx,int root,event_lineage_step_t step){
    if(step==EV_LINEAGE_RESERVE)return scene_lights_reserve_lineage(ctx,root);
    return scene_lights_reset_lineage(ctx,root,step==EV_LINEAGE_BIRTH);
}
bool scene_lights_bind_messages(scene_lights_t *scene,events_t *e){
    if(!scene || !scene->defs || !e || e->object_count!=(int)scene->events ||
       e->action_count<0 || e->target_count<0 || (e->action_count && !e->actions) ||
       (e->light_message_count && (!e->light_messages || !e->actions || !e->targets)))return false;
    unsigned expected=0;
    for(int i=0;i<e->action_count;++i){
        const event_action_t *a=&e->actions[i];if(a->message_count>4)return false;
        for(unsigned j=0;j<a->message_count;++j)
            expected+=a->kind==1 && a->messages[j][0]==5 && (a->messages[j][1]==12 || a->messages[j][1]==13);
    }
    if(expected!=e->light_message_count)return false;
    for(unsigned i=0;i<e->light_message_count;++i){
        const event_light_message_t *r=&e->light_messages[i];
        if(r->action>=e->action_count)return false;
        const event_action_t *a=&e->actions[r->action];
        if(a->first_target+a->target_count>e->target_count)return false;
        for(unsigned j=0;j<a->target_count;++j){
            const unsigned target=e->targets[a->first_target+j];bool found=false;
            for(unsigned k=0;k<scene->count;++k)
                found|=scene->defs[k].event==target && !(scene->defs[k].flags&SCENE_LIGHT_TEMPLATE);
            if(!found)return false;
        }
    }
    bool projectiles=false;
    for(unsigned i=0;i<scene->count;++i)projectiles|=(scene->defs[i].flags&SCENE_LIGHT_PROJECTILE)!=0;
    if(projectiles && (scene->frame!=body_frame || !scene->frame_ctx ||
       ((scene_light_frames_t *)scene->frame_ctx)->events!=e))return false;
    e->light_tree=projectiles ? light_tree : NULL;
    e->light_message=light_message;e->light_ctx=scene;return true;
}
