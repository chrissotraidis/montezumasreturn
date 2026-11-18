#include "objects.h"
#include <math.h>
#include <string.h>

_Static_assert(sizeof(object_node_t) == 64, "object node layout");

typedef struct { float m[4][4]; } mat4_t;   // row-major, column vectors

static mat4_t from_rt(const float r[9], const float t[3]) {
    return (mat4_t){{{r[0], r[1], r[2], t[0]}, {r[3], r[4], r[5], t[1]},
                     {r[6], r[7], r[8], t[2]}, {0, 0, 0, 1}}};
}

static void to_fixed(T3DMat4FP *out, const mat4_t *a) {
    T3DMat4 t;
    for (int i = 0; i < 4; ++i)
        for (int j = 0; j < 4; ++j)
            t.m[j][i] = a->m[i][j];   // Tiny3D stores columns
    t3d_mat4_to_fixed(out, &t);
}

static const object_model_t *model_of(const objects_t *o, int index) {
    return &o->bodies->models[o->bodies->list[index].inst->model];
}

// Node matrices for an instance at its body's current pose.
static void pose_nodes(objects_t *o, int index, T3DMat4FP *out) {
    const object_model_t *model = model_of(o, index);
    xform_t world[model->node_count];
    // Before actors/animations bind, the same static hierarchy is sufficient.
    const poses_t fallback={.bodies=o->bodies};
    const poses_t *poses=o->poses.bodies ? &o->poses : &fallback;
    poses_draw_nodes(poses,index,world);
    if (o->depth_actor>=0 && o->actor_of && o->actor_of[index]==o->depth_actor)
        poses_trace_draw(poses,index,o->depth_tick,world,debugf);
    for (int n=0;n<model->node_count;++n) {
        const mat4_t final=from_rt(world[n].r,world[n].t);
        to_fixed(&out[n],&final);
    }
}

bool objects_load(objects_t *o, world_t *world, const char *path) {
    o->particles=NULL; o->particle_matrices=NULL; o->particle_nodes=0;
    o->actors = NULL;
    o->actor_of = NULL;
    o->frame = 0; o->depth_actor=-1; o->depth_tick=0;
    memset(&o->poses,0,sizeof o->poses);
    memset(&o->animations, 0, sizeof o->animations);
    int size = 0;
    uint8_t *data = asset_load(path, &size);
    o->bodies = calloc(1, sizeof(bodies_t));
    if (!bodies_init(o->bodies, data, size, world->room_count))
        return false;
    data_cache_hit_writeback(data, size);
    o->data = data;
    world->bodies = o->bodies;
    const int count = o->bodies->count;
    o->matrices = calloc(count, sizeof(T3DMat4FP *));
    o->blocks = calloc(count, sizeof(rspq_block_t *));
    for (int i = 0; i < count; ++i) {
        const int nodes = model_of(o, i)->node_count;
        o->matrices[i] = malloc_uncached(2 * nodes * sizeof(T3DMat4FP));
        pose_nodes(o, i, o->matrices[i]);
    }
    return true;
}

void objects_bind_actors(objects_t *o, const actors_t *actors, const events_t *events) {
    o->actors = actors;
    poses_bind(&o->poses,o->bodies,actors,events,&o->animations);
    o->actor_of=o->poses.actor_of;
}

bool objects_load_animations(objects_t *o, const char *path) {
    int size;
    uint8_t *data = asset_load(path, &size);
    if (!animations_init(&o->animations, data, size, o->bodies->count)) return false;
    data = asset_load("rom:/animprog.bin", &size);
    if (!animations_program(&o->animations,data,size)) return false;
    // Some animated bodies have no actor. Their descendants must also update.
    o->bodies->moving_count=0;
    for (int i=0;i<o->bodies->count;++i) {
        body_t *b=&o->bodies->list[i];
        b->driven|=animations_bound(&o->animations,i) || (b->parent && b->parent->driven);
        b->moving|=b->driven;
        if (b->moving) o->bodies->moving[o->bodies->moving_count++]=i;
    }
    bodies_refresh(o->bodies);
    return true;
}

void objects_step_animations(objects_t *o, float dt, const int *seen, int seen_count) {
    poses_step(&o->poses,dt,seen,seen_count);
}

void objects_audit_depth(objects_t *o,int actor,uint32_t tick) { o->depth_actor=actor; o->depth_tick=tick; }

void objects_begin_frame(objects_t *o) { o->frame ^= 1; }

void objects_set_view(objects_t *o, const float eye[3], const float forward[3]) {
    memcpy(o->eye, eye, sizeof o->eye);
    memcpy(o->forward, forward, sizeof o->forward);
}

#define DRAW_DISTANCE 80.0f

static bool visible(const objects_t *o, const body_t *b) {
    float d[3];
    for (int i = 0; i < 3; ++i) d[i] = b->now.t[i] - o->eye[i];
    const float r = b->radius + 2.0f;
    const float along = d[0] * o->forward[0] + d[1] * o->forward[1] + d[2] * o->forward[2];
    if (along < -r) return false;
    return d[0] * d[0] + d[1] * d[1] + d[2] * d[2] < (DRAW_DISTANCE + r) * (DRAW_DISTANCE + r);
}

static void draw_nodes(objects_t *o, level_t *level, int index, const T3DMat4FP *matrices) {
    const object_model_t *model = model_of(o, index);
    const object_node_t *nodes = (const object_node_t *)(o->data + model->nodes);
    for (int n = 0; n < model->node_count; ++n) {
        if (!nodes[n].batch_count) continue;
        t3d_matrix_push(&matrices[n]);
        level_draw_batches(level, o->data + nodes[n].batches, nodes[n].batch_count);
        t3d_matrix_pop(1);
    }
}

void objects_prepare(objects_t *o, level_t *level) {
    for (int i = 0; i < o->bodies->count; ++i) {
        if (o->bodies->list[i].moving || (o->actor_of && o->actor_of[i] >= 0) ||
            animations_bound(&o->animations, i) || o->blocks[i]) continue;
        rspq_block_begin();
        draw_nodes(o, level, i, o->matrices[i]);
        o->blocks[i] = rspq_block_end();
    }
}

bool objects_bind_particles(objects_t *o,particles_t *p) {
    o->particles=p;
    for (int i=0;i<p->count;++i) {
        const int count=model_of(o,p->defs[i].prototype)->node_count;
        if (count>o->particle_nodes) o->particle_nodes=count;
    }
    o->particle_matrices=malloc_uncached(2*p->capacity*o->particle_nodes*sizeof(T3DMat4FP));
    return o->particle_matrices!=NULL;
}
static void draw_particles(objects_t *o,level_t *level,int room) {
    particles_t *p=o->particles; if (!p || !p->active) return;
    for (int i=0;i<p->capacity;++i) {
        const particle_t *x=&p->list[i]; const actor_t *a=&x->body;
        if (x->remaining<=0 || a->room!=room) continue;
        const int index=p->defs[x->emitter].prototype;
        const body_t *b=&o->bodies->list[index];
        body_t posed=*b; memcpy(posed.now.t,a->p,sizeof a->p);
        if (!visible(o,&posed)) continue;
        const float c=cosf(a->yaw),s=sinf(a->yaw),cp=cosf(a->pitch),sp=sinf(a->pitch);
        xform_t frame={{c,s*sp,s*cp,0,cp,-sp,-s,c*sp,c*cp},{a->p[0],a->p[1],a->p[2]}};
        for (int row=0;row<3;++row) for (int col=0;col<3;++col) frame.r[3*row+col]*=x->scale[col];
        const xform_t root=bodies_model_frame(b,&frame);
        const object_model_t *model=model_of(o,index);
        const object_node_t *nodes=(const object_node_t *)(o->data+model->nodes);
        xform_t world[model->node_count]; poses_static_nodes(o->bodies,index,&root,world);
        T3DMat4FP *set=o->particle_matrices+(o->frame*p->capacity+i)*o->particle_nodes;
        for (int n=0;n<model->node_count;++n) {
            for (int k=0;k<9;++k) world[n].r[k]/=nodes[n].scale;
            const mat4_t final=from_rt(world[n].r,world[n].t); to_fixed(&set[n],&final);
        }
        draw_nodes(o,level,index,set);
    }
}
void objects_draw_room(objects_t *o, level_t *level, int room) {
    draw_particles(o,level,room);
    for (int i = 0; i < o->bodies->count; ++i) {
        const body_t *b = &o->bodies->list[i];
        const int actor = o->actor_of ? o->actor_of[i] : -1;
        if (actor >= 0) {
            const actor_t *a = &o->actors->list[actor];
            if (!b->enabled || a->room != room) continue;
            body_t posed = *b;
            memcpy(posed.now.t, a->p, sizeof a->p);
            if (!visible(o, &posed)) continue;
        } else if (b->inst->room != room || !b->enabled || !visible(o, b)) continue;
        if (b->moving || actor >= 0 || animations_bound(&o->animations, i)) {
            // Moving: pose into this frame's matrix set and draw directly.
            T3DMat4FP *set = o->matrices[i] + o->frame * model_of(o, i)->node_count;
            pose_nodes(o, i, set);
            draw_nodes(o, level, i, set);
            continue;
        }
        if (!o->blocks[i]) {
            rspq_block_begin();
            draw_nodes(o, level, i, o->matrices[i]);
            o->blocks[i] = rspq_block_end();
        }
        rspq_block_run(o->blocks[i]);
    }
}
