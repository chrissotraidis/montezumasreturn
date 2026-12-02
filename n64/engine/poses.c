#include "poses.h"
#include "pose_text.h"
#include <math.h>
#include "math_compat.h"
#include <stdlib.h>
#include <string.h>

_Static_assert(sizeof(object_node_t)==64,"object node layout");

MR64_POSE_TEXT static xform_t compose(const xform_t *a,const xform_t *b) {
    xform_t out;
    for (int i=0;i<3;++i) {
        for (int j=0;j<3;++j)
            out.r[3*i+j]=a->r[3*i]*b->r[j]+a->r[3*i+1]*b->r[3+j]+a->r[3*i+2]*b->r[6+j];
        out.t[i]=a->r[3*i]*b->t[0]+a->r[3*i+1]*b->t[1]+a->r[3*i+2]*b->t[2]+a->t[i];
    }
    return out;
}

MR64_POSE_TEXT static void root_pose(void *ctx,int instance,xform_t *pose) {
    const poses_t *p=ctx;
    const int actor=p->actor_of[instance];
    if (actor<0) return;
    const actor_t *a=&p->actors->list[actor];
    if (p->actor_angles) {
        p->actor_angles[actor][0]=a->yaw;
        p->actor_angles[actor][1]=a->pitch;
    }
    const float angle=a->yaw-a->def->yaw,c=cosf(angle),s=sinf(angle);
    const float cp=cosf(a->pitch),sp=sinf(a->pitch);
    const xform_t turn={{c,s*sp,s*cp,0,cp,-sp,-s,c*sp,c*cp},{0,0,0}};
    *pose=compose(&turn,pose);
    memcpy(pose->t,a->p,sizeof pose->t);
}

void poses_static_nodes(const bodies_t *bodies,int instance,const xform_t *root,xform_t *world) {
    const body_t *b=&bodies->list[instance];
    const object_model_t *m=&bodies->models[b->inst->model];
    const object_node_t *nodes=bodies_nodes(bodies,b->inst->model);
    for (int n=0;n<m->node_count;++n) {
        xform_t local; memcpy(local.r,nodes[n].rotation,sizeof local.r); memcpy(local.t,nodes[n].translation,sizeof local.t);
        world[n]=compose(nodes[n].parent>=0 ? &world[nodes[n].parent] : root,&local);
    }
}

MR64_POSE_TEXT void poses_nodes(const poses_t *p,int instance,xform_t *world) {
    const body_t *b=&p->bodies->list[instance];
    const object_model_t *m=&p->bodies->models[b->inst->model];
    const object_node_t *nodes=bodies_nodes(p->bodies,b->inst->model);
    const xform_t root=bodies_model_frame(b,&b->now);
    animation_pose_key_t key;
    const bool animated=p->animations && animations_pose_key(p->animations,instance,&key);
    for (int n=0;n<m->node_count;++n) {
        xform_t local;
        if (!animated || !animations_sample_key_draw(p->animations,&key,n,local.r,local.t)) {
            memcpy(local.r,nodes[n].rotation,sizeof local.r);
            memcpy(local.t,nodes[n].translation,sizeof local.t);
        }
        world[n]=compose(nodes[n].parent>=0 ? &world[nodes[n].parent] : &root,&local);
    }
}

MR64_POSE_TEXT static bool node_pose(void *ctx,int instance,int node,xform_t *out) {
    poses_t *p=ctx;
    const body_t *b=&p->bodies->list[instance];
    const object_model_t *model=&p->bodies->models[b->inst->model];
    const int count=model->node_count;
    if (node<0 || node>=count) return false;
    if (p->cached_epoch==p->bodies->pose_epoch &&
        p->cached_instance==instance && p->cached_node==node) {
        *out=p->cached_pose;
        return true;
    }
    // Attachments need only their ancestor chain, not every limb. Consecutive
    // children on the same part reuse this result within the current pose pass.
    const object_node_t *nodes=bodies_nodes(p->bodies,b->inst->model);
    int chain[count],used=0;
    for (int n=node;n>=0;n=nodes[n].parent) {
        if (n>=count || used>=count) return false;
        chain[used++]=n;
    }
    *out=bodies_model_frame(b,&b->now);
    animation_pose_key_t key;
    const bool animated=p->animations && animations_pose_key(p->animations,instance,&key);
    while (used) {
        const int n=chain[--used];
        xform_t local;
        if (!animated || !animations_sample_key(p->animations,&key,n,local.r,local.t)) {
            memcpy(local.r,nodes[n].rotation,sizeof local.r);
            memcpy(local.t,nodes[n].translation,sizeof local.t);
        }
        *out=compose(out,&local);
    }
    p->cached_instance=instance; p->cached_node=node;
    p->cached_epoch=p->bodies->pose_epoch; p->cached_pose=*out;
    return true;
}

static bool hit_complete(void *ctx,int actor,float dt) {
    const poses_t *p=ctx;
    if (p->actors->combat && (p->actors->combat[actor].flags&COMBAT_NO_HIT_CUE)) return false;
    for (int i=0;i<p->bodies->count;++i) if (p->actor_of[i]==actor)
        return animations_reaches(p->animations,i,dt,p->actors->combat ? p->actors->combat[actor].mode1_frame : -1);
    return false;
}

void poses_bind(poses_t *p,bodies_t *b,actors_t *actors,
                const events_t *events,animations_t *animations) {
    *p=(poses_t){.bodies=b,.actors=actors,.animations=animations,.cached_instance=-1};
    p->actor_angles=calloc(actors->count,sizeof *p->actor_angles);
    p->actor_of=malloc((size_t)b->count*sizeof(int16_t));
    for (int i=0;i<b->count;++i) p->actor_of[i]=-1;
    for (int i=0;i<actors->count;++i) {
        const int event=actors->list[i].def->event;
        if (event<0 || event>=events->object_count) continue;
        const int instance=events->objects[event].instance;
        if (instance>=0 && instance<b->count) p->actor_of[instance]=(int16_t)i;
    }
    b->moving_count=0;
    for (int i=0;i<b->count;++i) {
        body_t *body=&b->list[i];
        body->driven=p->actor_of[i]>=0 || animations_bound(animations,i) ||
                     (body->parent && body->parent->driven);
        body->moving|=body->driven;
        if (body->moving) b->moving[b->moving_count++]=i;
    }
    actors->hit_ctx=p;actors->hit_complete=hit_complete;
    b->pose_ctx=p; b->root_pose=root_pose; b->node_pose=node_pose;
    bodies_refresh(b);
}

void poses_step(poses_t *p,float dt,const int *seen,int seen_count) {
    for (int m=0;m<p->bodies->moving_count;++m) {
        const int i=p->bodies->moving[m];
        body_t *b=&p->bodies->list[i];
        if (!b->driven) continue;
        const int actor=p->actor_of[i];
        const int room=actor>=0 ? p->actors->list[actor].room : b->inst->room;
        bool active=false;
        for (int k=0;k<seen_count;++k) active|=room==seen[k];
        // A controller can cross out of a seen room on this tick. Finish its
        // changed root/children once even if the destination is not visible.
        if (actor>=0) active|=memcmp(b->now.t,p->actors->list[actor].p,sizeof b->now.t)!=0;
        // A stationary offscreen walker can continue turning. Keep its body
        // transform current without advancing its invisible animation clock.
        bool turned=actor>=0 && (!p->actor_angles || p->actor_angles[actor][0]!=p->actors->list[actor].yaw ||
                                 p->actor_angles[actor][1]!=p->actors->list[actor].pitch);
        b->pose_active=active || turned || (b->parent && b->parent->driven && b->parent->pose_active);
        if (!active || !animations_bound(p->animations,i)) continue;
        int role=ANIM_IDLE;
        float speed=0;
        uint32_t pulse=0;
        if (actor>=0) {
            const actor_t *a=&p->actors->list[actor];
            speed=sqrtf(a->v[0]*a->v[0]+a->v[2]*a->v[2]);
            if (a->awake && speed>.1f) role=speed>a->def->walk_speed+.1f ? ANIM_RUN : ANIM_MOVE;
            if (!a->awake && (a->def->flags&ACTOR_ASLEEP)) role=ANIM_SLEEP;
            if ((a->def->kind==ACTOR_FLYER && a->awake) || a->cooldown>.7f) {
                role=ANIM_ATTACK; pulse=(uint32_t)a->bitten;
            }
            if (a->hit_active) { role=ANIM_HIT; pulse=a->hit_pulse; }
            if (!a->alive) role=ANIM_DEATH;
        }
        animations_control(p->animations,i,role,dt,speed,pulse);
    }
    bodies_sync(p->bodies);
}

float poses_depth_pulse(float depth,float threshold) {
    const float phase=depth-threshold;
    if (phase<=0) return 1;
    if (phase<1) return 1+.8f*phase;
    if (phase<2) return 1.8f-1.65f*(phase-1);
    return .15f;
}
float poses_depth_value(const actor_t *actor) {
    if (!actor) return 0;
    const actor_def_t *d=actor->def;
    if (actor->alive && actor->death_remaining<=0) return d->depth_start;
    const float fraction=d->depth_period>0 ? fminf(1,actor->death_elapsed/d->depth_period) : 1;
    return d->depth_start+(d->depth_target-d->depth_start)*fraction;
}
float poses_render_scale(const actor_t *actor,const object_node_t *node) {
    if (!actor || (actor->alive && actor->death_remaining<=0) || node->depth==255) return 1;
    return poses_depth_pulse(node->depth,poses_depth_value(actor));
}

void poses_draw_nodes(const poses_t *p,int instance,xform_t *draw) {
    poses_nodes(p,instance,draw);
    const body_t *b=&p->bodies->list[instance];
    const object_model_t *m=&p->bodies->models[b->inst->model];
    const object_node_t *nodes=bodies_nodes(p->bodies,b->inst->model);
    const int actor=p->actor_of ? p->actor_of[instance] : -1;
    const actor_t *a=actor>=0 ? &p->actors->list[actor] : NULL;
    const bool dying=a && (!a->alive || a->death_remaining>0);
    const float threshold=dying ? poses_depth_value(a) : 0;
    for (int n=0;n<m->node_count;++n) {
        const float pulse=dying && nodes[n].depth!=255 ? poses_depth_pulse(nodes[n].depth,threshold) : 1;
        const float scale=pulse/nodes[n].scale;
        for (int k=0;k<9;++k) draw[n].r[k]*=scale;
    }
}
void poses_trace_draw(const poses_t *p,int instance,uint32_t tick,const xform_t *draw,void (*write)(const char *,...)) {
    const body_t *b=&p->bodies->list[instance];
    const object_model_t *m=&p->bodies->models[b->inst->model];
    const object_node_t *nodes=bodies_nodes(p->bodies,b->inst->model);
    const int actor=p->actor_of ? p->actor_of[instance] : -1;
    for (int n=0;n<m->node_count;++n) {
        const float scale=poses_render_scale(actor>=0 ? &p->actors->list[actor] : NULL,&nodes[n]);
        write("MR64D %lu %d %d %d %u %.6f",(unsigned long)tick,actor,instance,n,nodes[n].depth,scale);
        for (int k=0;k<9;++k) write(" %.6f",draw[n].r[k]);
        for (int k=0;k<3;++k) write(" %.6f",draw[n].t[k]);
        write("\n");
    }
}
