#include "world.h"
#include <math.h>
#include "math_compat.h"
#include "view_axes.h"
#include <stdlib.h>
#include <string.h>

#define GRID_CELL 2.0f
static uint64_t collision_epoch;

typedef struct world_grid_s {
    float x0, z0;
    int nx, nz;
    uint32_t *first;         // nx * nz + 1 offsets into index
    uint16_t *index;         // triangle numbers within the room
    uint32_t stamp_base;     // this room's first entry in world->stamps
    float *box;              // per triangle: min x y z, max x y z
} world_grid_t;

// Cell spans reuse the AABB already built for query rejection. The floor and
// clipping expressions stay identical; no second vertex-extrema scan is needed.
static void box_cells(const world_grid_t *g, const float box[6], int *ix0, int *ix1, int *iz0, int *iz1) {
    *ix0 = (int)floorf((box[0] - g->x0) / GRID_CELL), *ix1 = (int)floorf((box[3] - g->x0) / GRID_CELL);
    *iz0 = (int)floorf((box[2] - g->z0) / GRID_CELL), *iz1 = (int)floorf((box[5] - g->z0) / GRID_CELL);
    if (*ix0 < 0) *ix0 = 0;
    if (*iz0 < 0) *iz0 = 0;
    if (*ix1 >= g->nx) *ix1 = g->nx - 1;
    if (*iz1 >= g->nz) *iz1 = g->nz - 1;
}

static void grid_indices(world_t *w) {
    if (w->grids) return;
    w->collision_epoch=++collision_epoch;
    w->grids=calloc((size_t)(w->room_count ? w->room_count : 1),sizeof(world_grid_t));
    uint32_t total=0;
    for (int r=0;r<w->room_count;++r) {
        w->grids[r].stamp_base=total;total+=w->rooms[r].collision_count;
    }
    w->stamps=calloc(total ? total : 1,sizeof(uint32_t));w->stamp=0;
}
void world_drop_room_grid(world_t *w,int room) {
    if (!w->grids) return;
    world_grid_t *g=&w->grids[room];
    if (g->first) w->collision_epoch=++collision_epoch;
    free(g->first);free(g->index);free(g->box);g->first=NULL;g->index=NULL;g->box=NULL;
}
void world_build_room_grid(world_t *w,int r) {
    grid_indices(w);
    const level_room_t *room=&w->rooms[r];world_grid_t *g=&w->grids[r];
    if (g->first) return;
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
        box_cells(g, &g->box[6 * t], &x0, &x1, &z0, &z1);
        for (int z = z0; z <= z1; ++z)
            for (int x = x0; x <= x1; ++x) ++g->first[z * g->nx + x + 1];
    }
    for (size_t c = 0; c < cells; ++c) g->first[c + 1] += g->first[c];
    g->index = calloc(g->first[cells] ? g->first[cells] : 1, sizeof(uint16_t));
    uint32_t *fill = calloc(cells, sizeof(uint32_t));
    for (uint32_t t = 0; t < room->collision_count; ++t) {
        if (g->nx == 1) { g->index[fill[0]++] = (uint16_t)t; continue; }
        box_cells(g, &g->box[6 * t], &x0, &x1, &z0, &z1);
        for (int z = z0; z <= z1; ++z)
            for (int x = x0; x <= x1; ++x) {
                const int c = z * g->nx + x;
                g->index[g->first[c] + fill[c]++] = (uint16_t)t;
            }
    }
    free(fill);
}
void world_build_grids(world_t *w) {
    for (int r=0;r<w->room_count;++r) world_build_room_grid(w,r);
}

void world_room_tris_near(world_t *w, int room, const float p[3], float reach,
                          world_tri_visit visit, void *ctx) {
    const level_tri_t *tris = world_tris(w, room);
    world_build_room_grid(w,room);
    const world_grid_t *g = &w->grids[room];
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
    if (!data || size < 12 || (memcmp(data,"MR64LV04",8) && memcmp(data,"MR64LV05",8)))
        return false;
    memset(w, 0, sizeof *w);   // bodies and grids are attached later, if at all
    w->data = data;
    w->room_lighting=!memcmp(data,"MR64LV05",8);
    w->room_count = data[8] << 8 | data[9];
    w->texture_count = data[10] << 8 | data[11];
    w->textures = (const level_texture_t *)(data + 12);
    if ((size_t)size < 12u + 12u * w->texture_count + sizeof(level_room_t) * w->room_count) return false;
    w->rooms = (const level_room_t *)(data + 12 + 12 * w->texture_count);
    w->authored_contacts = w->room_count && w->rooms[0].authored_contacts == 1;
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

// ---- Portal visibility ----------------------------------------------------
int world_vis_depth = 1;
#define VIS_FAR_LIMIT 1e9f
float world_vis_far = VIS_FAR_LIMIT;

typedef struct {
    const world_t *w;
    float eye[3], f[3], r[3], u[3];
    int *rooms, count, max;
    int path[WORLD_MAX_RENDER_ROOMS], depth, depth_limit;
    float near;
} vis_t;

#define VIS_TAN_H 1.0f      // 90 degrees across
#define VIS_TAN_V 0.75f     // 73.74 degrees down (4:3)
float world_vis_near = 0.05f;

// The face two linked rooms share: the axis where their bounds meet and the
// overlap on the other two. Returns false if they do not touch.
static bool shared_face(const level_room_t *a, const level_room_t *b, float c[4][3]) {
    for (int axis = 0; axis < 3; ++axis) {
        float plane;
        if (fabsf(a->max[axis] - b->min[axis]) < 0.01f) plane = a->max[axis];
        else if (fabsf(a->min[axis] - b->max[axis]) < 0.01f) plane = a->min[axis];
        else continue;
        const int i = (axis + 1) % 3, j = (axis + 2) % 3;
        const float lo_i = fmaxf(a->min[i], b->min[i]), hi_i = fminf(a->max[i], b->max[i]);
        const float lo_j = fmaxf(a->min[j], b->min[j]), hi_j = fminf(a->max[j], b->max[j]);
        if (lo_i >= hi_i || lo_j >= hi_j) continue;
        const float corner[4][2] = {{lo_i, lo_j}, {hi_i, lo_j}, {hi_i, hi_j}, {lo_i, hi_j}};
        for (int k = 0; k < 4; ++k) c[k][axis] = plane, c[k][i] = corner[k][0], c[k][j] = corner[k][1];
        return true;
    }
    return false;
}

static void add_room(vis_t *v, int room) {
    for (int k = 0; k < v->count; ++k)
        if (v->rooms[k] == room) return;
    if (v->count < v->max) v->rooms[v->count++] = room;
}

// Sees room through the screen window [x0, x1] x [y0, y1], then the rooms
// linked to it through their portals.
static void visit_room(vis_t *v, int room, float x0, float x1, float y0, float y1) {
    add_room(v, room);
    if (v->depth >= v->depth_limit) return;
    v->path[v->depth++] = room;
    const level_room_t *a = &v->w->rooms[room];
    for (int l = 0; l < 6; ++l) {
        const int next = a->links[l];
        if (next < 0) continue;
        bool on_path = false;
        for (int k = 0; k < v->depth; ++k) on_path |= v->path[k] == next;
        if (on_path) continue;
        float c[4][3];
        const uint8_t *por = v->w->portals ? v->w->portals + 12 + (size_t)(room * 6 + l) * 52 : NULL;
        if (por && *(const uint32_t *)por) {
            memcpy(c, por + 4, sizeof c);       // the room's POR quad for this side
        } else if (!shared_face(a, &v->w->rooms[next], c)) {
            continue;
        }
        // Camera space, clipped to the near plane.
        float cam[4][3], clip[8][3];
        unsigned inside = 0;
        for (int k = 0; k < 4; ++k) {
            float *d = c[k];
            for (int i = 0; i < 3; ++i) d[i] -= v->eye[i];
            cam[k][2] = d[0] * v->f[0] + d[1] * v->f[1] + d[2] * v->f[2];
            if (cam[k][2] >= v->near) inside |= 1u << k;
        }
        if (!inside) continue;
        // Only a portal with a corner in front needs screen coordinates.
        for (int k = 0; k < 4; ++k) {
            const float *d = c[k];
            cam[k][0] = d[0] * v->r[0] + d[1] * v->r[1] + d[2] * v->r[2];
            cam[k][1] = d[0] * v->u[0] + d[1] * v->u[1] + d[2] * v->u[2];
        }
        const float (*polygon)[3]=cam;
        int n=4;
        if (inside!=15) {
            polygon=clip;
            n=0;
            for (int k = 0; k < 4; ++k) {
                const float *p = cam[k], *q = cam[(k + 1) % 4];
                const bool pin = p[2] >= v->near, qin = q[2] >= v->near;
                if (pin) memcpy(clip[n++], p, 12);
                if (pin != qin) {
                    const float t = (v->near - p[2]) / (q[2] - p[2]);
                    for (int i = 0; i < 3; ++i) clip[n][i] = p[i] + (q[i] - p[i]) * t;
                    ++n;
                }
            }
        }
        if (n < 3) continue;
        if (world_vis_far < VIS_FAR_LIMIT) {
            float nearest = VIS_FAR_LIMIT;
            for (int k = 0; k < n; ++k) nearest = fminf(nearest, polygon[k][2]);
            if (nearest > world_vis_far) continue;
        }
        float lx = 1e9f, hx = -1e9f, ly = 1e9f, hy = -1e9f;
        for (int k = 0; k < n; ++k) {
            const float sx = polygon[k][0] / (polygon[k][2] * VIS_TAN_H), sy = polygon[k][1] / (polygon[k][2] * VIS_TAN_V);
            lx = fminf(lx, sx), hx = fmaxf(hx, sx), ly = fminf(ly, sy), hy = fmaxf(hy, sy);
        }
        lx = fmaxf(lx, x0), hx = fminf(hx, x1), ly = fmaxf(ly, y0), hy = fminf(hy, y1);
        if (lx < hx && ly < hy) visit_room(v, next, lx, hx, ly, hy);
    }
    --v->depth;
}

static int visible_rooms(const world_t *w,int eye_room,const float eye[3],float yaw,float pitch,
                         int *rooms,int max,int depth,float near,float roll) {
    if (eye_room < 0 || eye_room >= w->room_count || max <= 0) return 0;
    vis_t v = {.w=w,.rooms=rooms,.max=max,.depth_limit=depth,.near=near};
    memcpy(v.eye, eye, sizeof v.eye);
    const float sy = sinf(yaw), cy = cosf(yaw), sp = sinf(pitch), cp = cosf(pitch);
    const float f[3] = {sy * cp, sp, -cy * cp};
    memcpy(v.f,f,sizeof f);
    view_screen_axes(sy,cy,sp,cp,roll,v.r,v.u);
    visit_room(&v, eye_room, -1, 1, -1, 1);
    return v.count;
}

int world_visible_rooms(const world_t *w,int eye_room,const float eye[3],float yaw,float pitch,
                        int *rooms,int max) {
    const int depth=world_vis_depth<WORLD_MAX_RENDER_ROOMS ? world_vis_depth : WORLD_MAX_RENDER_ROOMS;
    return visible_rooms(w,eye_room,eye,yaw,pitch,rooms,max,depth,world_vis_near,0);
}
static int render_unwindowed(const world_t *w,const float eye[3],float yaw,float pitch,float roll,
                             int *rooms,int count,int max);
int world_render_rooms(const world_t *w,int eye_room,const float eye[3],float yaw,float pitch,float roll,
                       int *rooms,int max) {
    if (w->room_count>WORLD_MAX_RENDER_ROOMS) return -1;
    // Portals are visibility windows, not geometry. Clipping them at the
    // geometry near plane removes an opening just before the eye crosses it.
    // Keep a positive divisor while projecting windows almost at the eye.
    const int count=visible_rooms(w,eye_room,eye,yaw,pitch,rooms,max,w->room_count,.00001f,roll);
    return w->unwindowed_rooms ? render_unwindowed(w,eye,yaw,pitch,roll,rooms,count,max) : count;
}

bool world_region_empty(world_t *w,int room,const float lo[3],const float hi[3],float reach) {
    int rooms[7]={room},count=1;
    for (int l=0;l<6;++l)
        if (w->rooms[room].links[l]>=0) rooms[count++]=w->rooms[room].links[l];
    for (int r=0;r<count;++r) {
        const level_room_t *bounds=&w->rooms[rooms[r]];
        bool outside=false;
        for (int k=0;k<3;++k)
            outside |= hi[k]<bounds->min[k]-reach || lo[k]>bounds->max[k]+reach;
        if (outside) continue;
        world_build_room_grid(w,rooms[r]);
        const world_grid_t *g=&w->grids[rooms[r]];
        int x0=0,x1=0,z0=0,z1=0;
        if (g->nx>1) {
            x0=(int)floorf((lo[0]-reach-g->x0)/GRID_CELL);
            x1=(int)floorf((hi[0]+reach-g->x0)/GRID_CELL);
            z0=(int)floorf((lo[2]-reach-g->z0)/GRID_CELL);
            z1=(int)floorf((hi[2]+reach-g->z0)/GRID_CELL);
            if (x0<0) x0=0;
            if (z0<0) z0=0;
            if (x1>=g->nx) x1=g->nx-1;
            if (z1>=g->nz) z1=g->nz-1;
        }
        for (int z=z0;z<=z1;++z) for (int x=x0;x<=x1;++x) {
            const int c=z*g->nx+x;
            for (uint32_t i=g->first[c];i<g->first[c+1];++i) {
                const float *b=&g->box[6*g->index[i]];
                bool possible=true;
                for (int k=0;k<3;++k)
                    possible &= hi[k]>=b[k]-reach && lo[k]<=b[3+k]+reach;
                if (possible) return false;
            }
        }
    }
    return true;
}

bool world_set_portals(world_t *w, const uint8_t *data, int size) {
    if (!data || size < 12 || memcmp(data, "MR64PO01", 8) || (data[8] << 8 | data[9]) != w->room_count ||
        size < 12 + w->room_count * 6 * 52)
        return false;
    // Room bounds and links are immutable for the lifetime of this portal set.
    uint64_t unwindowed = 0;
    for (int r = 0; r < w->room_count && w->room_count <= WORLD_MAX_RENDER_ROOMS; ++r) {
        for (int side = 0; side < 6; ++side) {
            const int next = w->rooms[r].links[side];
            if (next < 0) continue;
            if (next >= w->room_count) return false;
            const uint8_t *portal = data + 12 + (r * 6 + side) * 52;
            float corners[4][3];
            if (!*(const uint32_t *)portal && !shared_face(&w->rooms[r], &w->rooms[next], corners))
                unwindowed |= UINT64_C(1) << r;
        }
    }
    w->unwindowed_rooms = unwindowed;
    w->portals = data;
    return true;
}

// Keep the render-only backdrop expansion out of the activation walker. A link
// without a supplied POR quad or a shared boundary has no window to project.
// Traverse it conservatively from the eye, following authored links only.
__attribute__((noinline)) static int render_unwindowed(const world_t *w,const float eye[3],float yaw,float pitch,float roll,
                                                      int *rooms,int count,int max) {
    uint64_t traversed=0;
    for (int r=0;r<count;++r) {
        const int room=rooms[r];
        if (!(w->unwindowed_rooms & (UINT64_C(1) << room))) continue;
        for (int l=0;l<6;++l) {
            const int next=w->rooms[room].links[l];
            if (next<0 || (traversed&(UINT64_C(1)<<next))) continue;
            const uint8_t *por=w->portals+12+(size_t)(room*6+l)*52;
            float corners[4][3];
            if (*(const uint32_t *)por || shared_face(&w->rooms[room],&w->rooms[next],corners)) continue;
            traversed|=UINT64_C(1)<<next;
            int linked[WORLD_MAX_RENDER_ROOMS];
            const int n=visible_rooms(w,next,eye,yaw,pitch,linked,WORLD_MAX_RENDER_ROOMS,w->room_count,.00001f,roll);
            for (int i=0;i<n;++i) {
                bool found=false;
                for (int j=0;j<count;++j) found|=rooms[j]==linked[i];
                if (!found && count<max) rooms[count++]=linked[i];
            }
        }
    }
    return count;
}
