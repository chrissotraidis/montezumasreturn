#include "objects.h"
#include <math.h>
#include <string.h>

_Static_assert(sizeof(object_node_t) == 64, "object node layout");

typedef struct { float m[4][4]; } mat4_t;   // row-major, column vectors

static mat4_t mul(const mat4_t *a, const mat4_t *b) {
    mat4_t r;
    for (int i = 0; i < 4; ++i)
        for (int j = 0; j < 4; ++j)
            r.m[i][j] = a->m[i][0] * b->m[0][j] + a->m[i][1] * b->m[1][j] +
                        a->m[i][2] * b->m[2][j] + a->m[i][3] * b->m[3][j];
    return r;
}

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
    const body_t *b = &o->bodies->list[index];
    const object_model_t *model = model_of(o, index);
    const object_node_t *nodes = (const object_node_t *)(o->data + model->nodes);
    mat4_t world[model->node_count];
    mat4_t root = from_rt(b->now.r, b->now.t);
    const int actor = o->actor_of ? o->actor_of[index] : -1;
    if (actor >= 0) {
        const actor_t *a = &o->actors->list[actor];
        const float angle = a->yaw - a->def->yaw, c = cosf(angle), s = sinf(angle);
        const mat4_t turn = {{{c, 0, s, 0}, {0, 1, 0, 0}, {-s, 0, c, 0}, {0, 0, 0, 1}}};
        root = mul(&turn, &root);
        for (int k = 0; k < 3; ++k) root.m[k][3] = a->p[k];
    }
    for (int n = 0; n < model->node_count; ++n) {
        float r[9], t[3];
        const bool animated = animations_pose(&o->animations, index, n, r, t);
        const mat4_t local = animated ? from_rt(r, t) : from_rt(nodes[n].rotation, nodes[n].translation);
        world[n] = mul(nodes[n].parent >= 0 ? &world[nodes[n].parent] : &root, &local);
        const float s = 1.0f / nodes[n].scale;
        const mat4_t unscale = {{{s, 0, 0, 0}, {0, s, 0, 0}, {0, 0, s, 0}, {0, 0, 0, 1}}};
        const mat4_t final = mul(&world[n], &unscale);
        to_fixed(&out[n], &final);
    }
}

bool objects_load(objects_t *o, world_t *world, const char *path) {
    o->actors = NULL;
    o->actor_of = NULL;
    o->frame = 0;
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
    o->blocks = calloc(2 * count, sizeof(rspq_block_t *));
    for (int i = 0; i < count; ++i) {
        const int nodes = model_of(o, i)->node_count;
        o->matrices[i] = malloc_uncached(2 * nodes * sizeof(T3DMat4FP));
        pose_nodes(o, i, o->matrices[i]);
    }
    return true;
}

void objects_bind_actors(objects_t *o, const actors_t *actors, const events_t *events) {
    o->actors = actors;
    o->actor_of = malloc((size_t)o->bodies->count * sizeof(int16_t));
    for (int i = 0; i < o->bodies->count; ++i) o->actor_of[i] = -1;
    for (int i = 0; i < actors->count; ++i) {
        const int event = actors->list[i].def->event;
        if (event < 0 || event >= events->object_count) continue;
        const int inst = events->objects[event].instance;
        if (inst >= 0 && inst < o->bodies->count) o->actor_of[inst] = (int16_t)i;
    }
}

bool objects_load_animations(objects_t *o, const char *path) {
    int size;
    uint8_t *data = asset_load(path, &size);
    if (!animations_init(&o->animations, data, size, o->bodies->count)) return false;
    data = asset_load("rom:/animprog.bin", &size);
    return animations_program(&o->animations, data, size);
}

void objects_step_animations(objects_t *o, float dt, const int *seen, int seen_count) {
    for (int i = 0; i < o->bodies->count; ++i) {
        if (!animations_bound(&o->animations, i)) continue;
        const body_t *b = &o->bodies->list[i];
        int role = ANIM_IDLE, room = b->inst->room;
        float speed = 0;
        uint32_t pulse = 0;
        const int actor = o->actor_of ? o->actor_of[i] : -1;
        if (actor >= 0) {
            const actor_t *a = &o->actors->list[actor];
            room = a->room;
            speed = sqrtf(a->v[0] * a->v[0] + a->v[2] * a->v[2]);
            if (a->awake && speed > .1f) role = speed > a->def->walk_speed + .1f ? ANIM_RUN : ANIM_MOVE;
            if (!a->awake && (a->def->flags & ACTOR_ASLEEP)) role = ANIM_SLEEP;
            if ((a->def->kind == ACTOR_FLYER && a->awake) || a->cooldown > .7f) {
                role = ANIM_ATTACK; pulse = (uint32_t)a->bitten;
            }
            if (a->stun > 0) { role = ANIM_HIT; pulse = a->hit_serial; }
            if (!a->alive) role = ANIM_DEATH;
        }
        bool active = false;
        for (int k = 0; k < seen_count; ++k) active |= room == seen[k];
        if (active) animations_control(&o->animations, i, role, dt, speed, pulse);
    }
}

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

static void prepare_instance(objects_t *o,level_t *level,int i) {
        if (o->blocks[2*i]) return;
        const bool dynamic=o->bodies->list[i].moving || (o->actor_of && o->actor_of[i]>=0) ||
                           animations_bound(&o->animations,i);
        // Geometry and texture commands never change with the pose. Record
        // both existing matrix buffers once; only their contents change.
        const int nodes=model_of(o,i)->node_count;
        for (int set=0;set<(dynamic ? 2 : 1);++set) {
            rspq_block_begin();
            draw_nodes(o,level,i,o->matrices[i]+set*nodes);
            o->blocks[2*i+set]=rspq_block_end();
        }
}

void objects_prepare(objects_t *o, level_t *level) {
    for (int i=0;i<o->bodies->count;++i) prepare_instance(o,level,i);
}

void objects_draw_room(objects_t *o, level_t *level, int room) {
    for (int i = 0; i < o->bodies->count; ++i) {
        const body_t *b = &o->bodies->list[i];
        const int actor = o->actor_of ? o->actor_of[i] : -1;
        if (actor >= 0) {
            const actor_t *a = &o->actors->list[actor];
            if ((!a->alive && !animations_visible(&o->animations, i)) || a->room != room) continue;
            body_t posed = *b;
            memcpy(posed.now.t, a->p, sizeof a->p);
            if (!visible(o, &posed)) continue;
        } else if (b->inst->room != room || !b->enabled || !visible(o, b)) continue;
        if (b->moving || actor >= 0 || animations_bound(&o->animations, i)) {
            // Pose into this frame's matrix set; reuse its geometry commands.
            T3DMat4FP *set = o->matrices[i] + o->frame * model_of(o, i)->node_count;
            pose_nodes(o, i, set);
            if (!o->blocks[2*i]) prepare_instance(o,level,i);
            rspq_block_run(o->blocks[2*i+o->frame]);
            continue;
        }
        if (!o->blocks[2*i]) {
            rspq_block_begin();
            draw_nodes(o, level, i, o->matrices[i]);
            o->blocks[2*i] = rspq_block_end();
        }
        rspq_block_run(o->blocks[2*i]);
    }
}
