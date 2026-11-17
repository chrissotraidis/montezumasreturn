#include "world.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

#define GRID_CELL 2.0f

typedef struct world_grid_s {
    float x0, z0;
    int nx, nz;
    uint32_t *first;         // nx * nz + 1 offsets into index
    uint16_t *index;         // triangle numbers within the room
    uint32_t stamp_base;     // this room's first entry in world->stamps
    float *box;              // per triangle: min x y z, max x y z
} world_grid_t;

static void tri_cells(const world_grid_t *g, const level_tri_t *t, int *ix0, int *ix1, int *iz0, int *iz1) {
    float lx = t->v[0][0], hx = lx, lz = t->v[0][2], hz = lz;
    for (int v = 1; v < 3; ++v) {
        lx = fminf(lx, t->v[v][0]), hx = fmaxf(hx, t->v[v][0]);
        lz = fminf(lz, t->v[v][2]), hz = fmaxf(hz, t->v[v][2]);
    }
    *ix0 = (int)floorf((lx - g->x0) / GRID_CELL), *ix1 = (int)floorf((hx - g->x0) / GRID_CELL);
    *iz0 = (int)floorf((lz - g->z0) / GRID_CELL), *iz1 = (int)floorf((hz - g->z0) / GRID_CELL);
    if (*ix0 < 0) *ix0 = 0;
    if (*iz0 < 0) *iz0 = 0;
    if (*ix1 >= g->nx) *ix1 = g->nx - 1;
    if (*iz1 >= g->nz) *iz1 = g->nz - 1;
}

void world_build_grids(world_t *w) {
    w->grids = calloc((size_t)(w->room_count > 0 ? w->room_count : 1), sizeof(world_grid_t));
    uint32_t total = 0;
    for (int r = 0; r < w->room_count; ++r) {
        const level_room_t *room = &w->rooms[r];
        world_grid_t *g = &w->grids[r];
        g->stamp_base = total;
        total += room->collision_count;
        g->x0 = room->min[0] - GRID_CELL, g->z0 = room->min[2] - GRID_CELL;
        g->nx = (int)((room->max[0] - room->min[0]) / GRID_CELL) + 3;
        g->nz = (int)((room->max[2] - room->min[2]) / GRID_CELL) + 3;
        if (g->nx * g->nz > 4096 || room->collision_count > 65535) {   // sky boxes: one cell
            g->x0 = -1e9f, g->z0 = -1e9f, g->nx = g->nz = 1;
        }
        const size_t cells = (size_t)g->nx * (size_t)g->nz;
        g->first = calloc(cells + 1, sizeof(uint32_t));
        const level_tri_t *tris = world_tris(w, r);
        g->box = calloc((size_t)(room->collision_count ? room->collision_count : 1) * 6, sizeof(float));
        for (uint32_t t = 0; t < room->collision_count; ++t)
            for (int k = 0; k < 3; ++k) {
                g->box[6 * t + k] = fminf(tris[t].v[0][k], fminf(tris[t].v[1][k], tris[t].v[2][k]));
                g->box[6 * t + 3 + k] = fmaxf(tris[t].v[0][k], fmaxf(tris[t].v[1][k], tris[t].v[2][k]));
            }
        int x0, x1, z0, z1;
        for (uint32_t t = 0; t < room->collision_count; ++t) {
            if (g->nx == 1) { ++g->first[1]; continue; }
            tri_cells(g, &tris[t], &x0, &x1, &z0, &z1);
            for (int z = z0; z <= z1; ++z)
                for (int x = x0; x <= x1; ++x) ++g->first[z * g->nx + x + 1];
        }
        for (size_t c = 0; c < cells; ++c) g->first[c + 1] += g->first[c];
        g->index = calloc(g->first[cells] ? g->first[cells] : 1, sizeof(uint16_t));
        uint32_t *fill = calloc(cells, sizeof(uint32_t));
        for (uint32_t t = 0; t < room->collision_count; ++t) {
            if (g->nx == 1) { g->index[fill[0]++] = (uint16_t)t; continue; }
            tri_cells(g, &tris[t], &x0, &x1, &z0, &z1);
            for (int z = z0; z <= z1; ++z)
                for (int x = x0; x <= x1; ++x) {
                    const int c = z * g->nx + x;
                    g->index[g->first[c] + fill[c]++] = (uint16_t)t;
                }
        }
        free(fill);
    }
    w->stamps = calloc(total ? total : 1, sizeof(uint32_t));
    w->stamp = 0;
}

void world_room_tris_near(world_t *w, int room, const float p[3], float reach,
                          world_tri_visit visit, void *ctx) {
    const world_grid_t *g = &w->grids[room];
    const level_tri_t *tris = world_tris(w, room);
    const uint32_t stamp = ++w->stamp;
    int x0 = 0, x1 = 0, z0 = 0, z1 = 0;
    if (g->nx > 1) {
        x0 = (int)floorf((p[0] - reach - g->x0) / GRID_CELL), x1 = (int)floorf((p[0] + reach - g->x0) / GRID_CELL);
        z0 = (int)floorf((p[2] - reach - g->z0) / GRID_CELL), z1 = (int)floorf((p[2] + reach - g->z0) / GRID_CELL);
        if (x0 < 0) x0 = 0;
        if (z0 < 0) z0 = 0;
        if (x1 >= g->nx) x1 = g->nx - 1;
        if (z1 >= g->nz) z1 = g->nz - 1;
    }
    for (int z = z0; z <= z1; ++z)
        for (int x = x0; x <= x1; ++x) {
            const int c = z * g->nx + x;
            for (uint32_t k = g->first[c]; k < g->first[c + 1]; ++k) {
                const uint16_t t = g->index[k];
                if (w->stamps[g->stamp_base + t] == stamp) continue;
                w->stamps[g->stamp_base + t] = stamp;
                const float *b = &g->box[6 * t];
                if (p[0] < b[0] - reach || p[0] > b[3] + reach || p[1] < b[1] - reach ||
                    p[1] > b[4] + reach || p[2] < b[2] - reach || p[2] > b[5] + reach)
                    continue;
                visit(ctx, &tris[t]);
            }
        }
}

bool world_init(world_t *w, uint8_t *data, int size) {
    if (!data || size < 12 || memcmp(data, "MR64LV04", 8))
        return false;
    memset(w, 0, sizeof *w);   // bodies and grids are attached later, if at all
    w->data = data;
    w->room_count = data[8] << 8 | data[9];
    w->texture_count = data[10] << 8 | data[11];
    w->textures = (const level_texture_t *)(data + 12);
    w->rooms = (const level_room_t *)(data + 12 + 12 * w->texture_count);
    return true;
}

int world_find_room(const world_t *w, const char *name) {
    for (int i = 0; i < w->room_count; ++i)
        if (!strncmp(w->rooms[i].name, name, 8))
            return i;
    return -1;
}

static bool inside(const level_room_t *r, const float p[3]) {
    for (int i = 0; i < 3; ++i)
        if (p[i] < r->min[i] || p[i] > r->max[i])
            return false;
    return true;
}

int world_locate(const world_t *w, int current, const float p[3]) {
    if (current >= 0 && inside(&w->rooms[current], p))
        return current;
    if (current >= 0)
        for (int i = 0; i < 6; ++i) {
            const int link = w->rooms[current].links[i];
            if (link >= 0 && inside(&w->rooms[link], p))
                return link;
        }
    for (int i = 0; i < w->room_count; ++i)
        if (inside(&w->rooms[i], p) && w->rooms[i].max[0] - w->rooms[i].min[0] < 1000)
            return i;
    return current;
}
