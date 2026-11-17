#include "objects.h"
#include <math.h>
#include <string.h>

_Static_assert(sizeof(object_node_t) == 64, "object node layout");
_Static_assert(sizeof(object_model_t) == 16, "object model layout");
_Static_assert(sizeof(object_instance_t) == 48, "object instance layout");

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

// Instance placement: translate, then rotate about Y, X and Z, then scale.
static mat4_t placement(const object_instance_t *in) {
    const float cx = cosf(in->rotation[0]), sx = sinf(in->rotation[0]);
    const float cy = cosf(in->rotation[1]), sy = sinf(in->rotation[1]);
    const float cz = cosf(in->rotation[2]), sz = sinf(in->rotation[2]);
    const mat4_t ry = {{{cy, 0, sy, 0}, {0, 1, 0, 0}, {-sy, 0, cy, 0}, {0, 0, 0, 1}}};
    const mat4_t rx = {{{1, 0, 0, 0}, {0, cx, -sx, 0}, {0, sx, cx, 0}, {0, 0, 0, 1}}};
    const mat4_t rz = {{{cz, -sz, 0, 0}, {sz, cz, 0, 0}, {0, 0, 1, 0}, {0, 0, 0, 1}}};
    const mat4_t t = {{{1, 0, 0, in->position[0]}, {0, 1, 0, in->position[1]},
                       {0, 0, 1, in->position[2]}, {0, 0, 0, 1}}};
    const mat4_t s = {{{in->scale[0], 0, 0, 0}, {0, in->scale[1], 0, 0},
                       {0, 0, in->scale[2], 0}, {0, 0, 0, 1}}};
    mat4_t m = mul(&t, &ry);
    m = mul(&m, &rx);
    m = mul(&m, &rz);
    return mul(&m, &s);
}

static void to_fixed(T3DMat4FP *out, const mat4_t *a) {
    T3DMat4 t;
    for (int i = 0; i < 4; ++i)
        for (int j = 0; j < 4; ++j)
            t.m[j][i] = a->m[i][j];   // Tiny3D stores columns
    t3d_mat4_to_fixed(out, &t);
}

bool objects_load(objects_t *o, const char *path) {
    int size = 0;
    uint8_t *data = asset_load(path, &size);
    if (!data || size < 16 || memcmp(data, "MR64OB01", 8))
        return false;
    data_cache_hit_writeback(data, size);
    o->data = data;
    o->model_count = data[8] << 8 | data[9];
    o->instance_count = data[10] << 8 | data[11];
    o->models = (const object_model_t *)(data + 16);
    o->instances = (const object_instance_t *)(data + 16 + 16 * o->model_count);
    o->matrices = calloc(o->instance_count, sizeof(T3DMat4FP *));
    o->blocks = calloc(o->instance_count, sizeof(rspq_block_t *));
    for (int i = 0; i < o->instance_count; ++i) {
        const object_instance_t *in = &o->instances[i];
        const object_model_t *model = &o->models[in->model];
        const object_node_t *nodes = (const object_node_t *)(data + model->nodes);
        o->matrices[i] = malloc_uncached(model->node_count * sizeof(T3DMat4FP));
        mat4_t world[model->node_count];
        const mat4_t root = placement(in);
        for (int n = 0; n < model->node_count; ++n) {
            const mat4_t local = from_rt(nodes[n].rotation, nodes[n].translation);
            world[n] = mul(nodes[n].parent >= 0 ? &world[nodes[n].parent] : &root, &local);
            const float s = 1.0f / nodes[n].scale;
            const mat4_t unscale = {{{s, 0, 0, 0}, {0, s, 0, 0}, {0, 0, s, 0}, {0, 0, 0, 1}}};
            const mat4_t final = mul(&world[n], &unscale);
            to_fixed(&o->matrices[i][n], &final);
        }
    }
    return true;
}

static void record(objects_t *o, level_t *level, int index) {
    const object_instance_t *in = &o->instances[index];
    const object_model_t *model = &o->models[in->model];
    const object_node_t *nodes = (const object_node_t *)(o->data + model->nodes);
    rspq_block_begin();
    for (int n = 0; n < model->node_count; ++n) {
        if (!nodes[n].batch_count) continue;
        t3d_matrix_push(&o->matrices[index][n]);
        level_draw_batches(level, o->data + nodes[n].batches, nodes[n].batch_count);
        t3d_matrix_pop(1);
    }
    o->blocks[index] = rspq_block_end();
}

void objects_draw_room(objects_t *o, level_t *level, int room) {
    for (int i = 0; i < o->instance_count; ++i) {
        if (o->instances[i].room != room) continue;
        if (!o->blocks[i]) record(o, level, i);
        rspq_block_run(o->blocks[i]);
    }
}
