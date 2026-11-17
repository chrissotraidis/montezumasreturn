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
    const mat4_t root = from_rt(b->now.r, b->now.t);
    for (int n = 0; n < model->node_count; ++n) {
        const mat4_t local = from_rt(nodes[n].rotation, nodes[n].translation);
        world[n] = mul(nodes[n].parent >= 0 ? &world[nodes[n].parent] : &root, &local);
        const float s = 1.0f / nodes[n].scale;
        const mat4_t unscale = {{{s, 0, 0, 0}, {0, s, 0, 0}, {0, 0, s, 0}, {0, 0, 0, 1}}};
        const mat4_t final = mul(&world[n], &unscale);
        to_fixed(&out[n], &final);
    }
}

bool objects_load(objects_t *o, world_t *world, const char *path) {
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
        const int sets = o->bodies->list[i].inst->path_count ? 2 : 1;
        o->matrices[i] = malloc_uncached(sets * nodes * sizeof(T3DMat4FP));
        pose_nodes(o, i, o->matrices[i]);
    }
    return true;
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

void objects_prepare(objects_t *o, level_t *level) {
    for (int i = 0; i < o->bodies->count; ++i) {
        if (o->bodies->list[i].inst->path_count || o->blocks[i]) continue;
        rspq_block_begin();
        draw_nodes(o, level, i, o->matrices[i]);
        o->blocks[i] = rspq_block_end();
    }
}

void objects_draw_room(objects_t *o, level_t *level, int room) {
    for (int i = 0; i < o->bodies->count; ++i) {
        const body_t *b = &o->bodies->list[i];
        if (b->inst->room != room || !b->enabled || !visible(o, b)) continue;
        if (b->inst->path_count) {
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
