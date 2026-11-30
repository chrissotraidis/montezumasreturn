#include "velocity_field.h"
#include "player.h"
#include "bodies.h"
#include <math.h>
#include "math_compat.h"
#include <string.h>
#include <stdlib.h>

// Values from PLAYER.OAT, JUMP.OAT, MOVABLE.OAT and the executable's
// defaults; see docs/N64_PHYSICS.md for where each one lives.
#define SPEED_CAP 25.0f            // the reference fall levels off at exactly 25 units/s
#define GRAVITY 10.0f              // default room gravity, straight down
#define AIR_FRICTION 1.0f          // default room air friction
#define WALK_GAIN 14000.0f         // force per unit of input
#define WALK_DAMP 3378.38f         // 12500 * 0.27027: force per unit/s of speed
#define WALK_MAX 3500.0f           // force limit per axis and for forward+side
#define AIR_MOVE 0.95f             // forward input kept while airborne
#define AIR_SIDE 0.855f            // sidestep input kept while airborne
#define TURN_MAX ((float)M_PI)     // rad/s
#define TURN_ACCEL (8 * (float)M_PI)   // rad/s^2, also the release dampening
#define JUMP_IMPULSE 300.0f        // ground-mode default; the trace shows JUMP.OAT 400 does not apply
#define JUMP_FLOAT_TIME 0.4f
#define JUMP_FLOAT_FRACTION 0.7f
#define JUMP_REACH 1.2f            // contacts within radius * 1.2 allow a jump
#define JUMP_MIN_UP 0.2f           // ... if their normal points this far up
#define STATIC_FRICTION 0.7f       // default surface coefficients
#define KINETIC_FRICTION 0.5f
#define IDLE_FRICTION_FACTOR 2.0f  // friction factor with no movement input
#define REST_DEPTH 0.0127f         // the original rests this far into a surface
#define PITCH_RATE ((float)M_PI)    // rad/s, traced
#define PITCH_FALL_SPEED 5.0f      // look down when falling faster (traced)
#define ROPE_CLIMB 3.33f           // units/s up or down a rope (EXIT's rope, native trace)
#define ROPE_PUSH 3.8f             // units/s along the facing when Max lets go
#define DRUM_BOUNCE 15.0f          // units/s off a drum skin (native drum-6: 14.9 every bounce)

static float dot3(const float a[3], const float b[3]) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

uint32_t (*player_clock)(void);
uint32_t player_time_bodies, player_time_sweep, player_time_jump, player_time_rest;
#define CLOCK() (player_clock ? player_clock() : 0u)

bool player_swim_config(world_t *world,const uint8_t *data,int size) {
    if (!data || size<8) return false;
    const int count=!memcmp(data,"MR64SW01",8) ? 11 : !memcmp(data,"MR64SW02",8) ? 13 :
                    !memcmp(data,"MR64SW03",8) ? SWIM_PARAMS : 0;
    if (!count || size!=8+4*count) return false;
    float values[SWIM_PARAMS]={0};
    for (int i=0;i<count;++i) {
        const uint8_t *p=data+8+4*i;
        uint32_t bits=(uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
        memcpy(&values[i],&bits,4);
        if (!isfinite(values[i]) || values[i]<=0) return false;
    }
    memcpy(world->swim,values,sizeof values);
    return true;
}

void player_spawn(player_t *pl, const world_t *level, const float p[3], float yaw, float pitch) {
    memset(pl, 0, sizeof *pl);
    memcpy(pl->p, p, sizeof pl->p);
    pl->yaw = yaw;
    pl->pitch = pitch;
    pl->spawn_fall_view = pl->fall_view = pitch < 0;
    pl->health = 1;
    pl->air = 1;
    pl->rope = -1;
    pl->room = world_locate(level, -1, pl->p);
    player_look(pl, level);
}

float player_view_roll(const player_t *pl) {
    if (pl->dizzy_elapsed<=0) return 0;
    const float phase=(float)M_PI*pl->dizzy_elapsed;
    return ((float)M_PI/16)*sinf(phase/3)*sinf(phase);
}

// Camera orientation is Y(-yaw), then X(pitch), then Z(roll).
static void view_rotation(float yaw,float pitch,float roll,float q[4]) {
    const float sy=sinf(-yaw*.5f),cy=cosf(-yaw*.5f);
    const float sx=sinf(pitch*.5f),cx=cosf(pitch*.5f);
    const float sz=sinf(roll*.5f),cz=cosf(roll*.5f);
    q[0]=cy*sx*cz+sy*cx*sz;
    q[1]=sy*cx*cz-cy*sx*sz;
    q[2]=cy*cx*sz-sy*sx*cz;
    q[3]=cy*cx*cz+sy*sx*sz;
}

void player_recovery_view_step(player_t *pl,float previous_elapsed,float previous_yaw,
                               float previous_pitch,float dt) {
    if (pl->dizzy_elapsed<=0) { pl->view_settling=false; return; }
    float *q=pl->view_rotation;
    if (previous_elapsed<=0) {
        view_rotation(previous_yaw,previous_pitch,0,q);
        pl->view_settling=true;
        dt=fminf(dt,pl->dizzy_elapsed);
    }
    if (!pl->view_settling) return;
    float target[4];
    view_rotation(pl->yaw,pl->pitch,player_view_roll(pl),target);
    float dot=0;
    for (int k=0;k<4;++k) dot+=q[k]*target[k];
    const float sign=dot<0 ? -1 : 1;
    const float half_angle=acosf(fminf(1,fabsf(dot)));
    const float step=(float)M_PI*dt;
    if (half_angle<=step || half_angle<.00001f) { pl->view_settling=false; return; }
    const float divisor=sinf(half_angle);
    const float from=sinf(half_angle-step)/divisor, to=sign*sinf(step)/divisor;
    float norm=0;
    for (int k=0;k<4;++k) { q[k]=from*q[k]+to*target[k]; norm+=q[k]*q[k]; }
    const float inv=1/sqrtf(norm);
    for (int k=0;k<4;++k) q[k]*=inv;
}

void player_view_angles(const player_t *pl,float *yaw,float *pitch,float *roll) {
    if (!pl->view_settling) {
        *yaw=pl->yaw; *pitch=pl->pitch; *roll=player_view_roll(pl);
        return;
    }
    const float *q=pl->view_rotation;
    const float x=q[0],y=q[1],z=q[2],w=q[3];
    *yaw=atan2f(-2*(x*z+w*y),1-2*(x*x+y*y));
    *pitch=asinf(fmaxf(-1,fminf(1,2*(w*x-y*z))));
    *roll=atan2f(2*(x*y+w*z),1-2*(x*x+z*z));
}

void player_eye(const player_t *pl, float eye[3]) {
    const float arm = -0.15f * sinf(pl->pitch);   // forward when looking down
    eye[0] = pl->p[0] + sinf(pl->yaw) * arm;
    eye[1] = pl->p[1] + 0.1f + 0.15f * cosf(pl->pitch);
    if (pl->dizzy_elapsed > 0 && pl->dizzy_elapsed < 1)
        eye[1] -= .5f * sinf(2 * (float)M_PI * pl->dizzy_elapsed);
    eye[2] = pl->p[2] - cosf(pl->yaw) * arm;
}

void player_look(player_t *pl, const world_t *level) {
    if (level->resident_room) level->resident_room(level->room_ctx,pl->room);
    float eye[3];
    player_eye(pl, eye);
    const int room = world_locate(level, pl->room, eye);
    pl->seen_count = world_visible_rooms(level, room, eye, pl->yaw, pl->pitch, pl->seen, WORLD_MAX_VISIBLE);
    // The eye can sit just outside Max's room; his room is always active.
    bool has_own = false;
    for (int k = 0; k < pl->seen_count; ++k) has_own |= pl->seen[k] == pl->room;
    if (!has_own && pl->seen_count < WORLD_MAX_VISIBLE) pl->seen[pl->seen_count++] = pl->room;
}

// Closest point on a triangle (Ericson, Real-Time Collision Detection 5.1.5).
void world_closest_on_tri(const float p[3], const float a[3], const float b[3], const float c[3],
                           float out[3]) {
    const float ab[3]={b[0]-a[0],b[1]-a[1],b[2]-a[2]};
    const float ac[3]={c[0]-a[0],c[1]-a[1],c[2]-a[2]};
    const float ap[3]={p[0]-a[0],p[1]-a[1],p[2]-a[2]};
    const float d1 = dot3(ab, ap), d2 = dot3(ac, ap);
    if (d1 <= 0 && d2 <= 0) { memcpy(out, a, 12); return; }
    const float bp[3]={p[0]-b[0],p[1]-b[1],p[2]-b[2]};
    const float d3 = dot3(ab, bp), d4 = dot3(ac, bp);
    if (d3 >= 0 && d4 <= d3) { memcpy(out, b, 12); return; }
    const float vc = d1 * d4 - d3 * d2;
    if (vc <= 0 && d1 >= 0 && d3 <= 0) {
        const float t = d1 / (d1 - d3);
        for (int i = 0; i < 3; ++i) out[i] = a[i] + t * ab[i];
        return;
    }
    const float cp[3]={p[0]-c[0],p[1]-c[1],p[2]-c[2]};
    const float d5 = dot3(ab, cp), d6 = dot3(ac, cp);
    if (d6 >= 0 && d5 <= d6) { memcpy(out, c, 12); return; }
    const float vb = d5 * d2 - d1 * d6;
    if (vb <= 0 && d2 >= 0 && d6 <= 0) {
        const float t = d2 / (d2 - d6);
        for (int i = 0; i < 3; ++i) out[i] = a[i] + t * ac[i];
        return;
    }
    const float va = d3 * d6 - d5 * d4;
    if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) {
        const float t = (d4 - d3) / ((d4 - d3) + (d5 - d6));
        for (int i = 0; i < 3; ++i) out[i] = b[i] + t * (c[i] - b[i]);
        return;
    }
    const float den = 1.0f / (va + vb + vc), v = vb * den, w = vc * den;
    for (int i = 0; i < 3; ++i) out[i] = a[i] + ab[i] * v + ac[i] * w;
}

// The stored BSP plane can differ slightly from the plane through the three
// rounded world vertices. Project the sphere and the face into its 2D frame.
static void authored_plane_coordinates(const float point[3], const float origin[3],
                                       const float u[3], const float v[3], double xy[2]) {
    xy[0] = xy[1] = 0;
    for (int k = 0; k < 3; ++k) {
        const double offset = (double)point[k] - origin[k];
        // Preserve the reference coordinate transform's float intermediates.
        xy[0] += (k == 1 ? (float)offset : offset) * u[k];
        xy[1] += (double)(float)offset * v[k];
    }
}

typedef struct {
    level_tri_t source;
    float origin[3], u[3], v[3], vertices[3][2], directions[3][2];
    double lengths[3];
} authored_face_t;

static const authored_face_t *prepare_authored_face(const level_tri_t *tri) {
    // Room allocations can be reused after a stage change. Validate the
    // geometry in the slot before reusing its projected face and edge axes.
    static authored_face_t cache[32];
    authored_face_t *face = &cache[((uintptr_t)tri >> 4) & 31];
    if (memcmp(&face->source, tri, sizeof *tri) == 0) return face;
    face->source = *tri;
    const float *normal = tri->n;
    int axis = 0;
    for (int k = 1; k < 3; ++k)
        if (fabsf(normal[k]) < fabsf(normal[axis])) axis = k;

    float *origin = face->origin, *u = face->u, *v = face->v;
    double squared_length = 0;
    for (int k = 0; k < 3; ++k) {
        origin[k] = normal[k] * tri->d;
        u[k] = (k == axis) - (double)normal[k] * normal[axis];
        squared_length += (double)u[k] * u[k];
    }
    const double length = sqrt(squared_length);
    for (int k = 0; k < 3; ++k) u[k] /= length;
    for (int k = 0; k < 3; ++k) {
        const int a = (k + 1) % 3, b = (k + 2) % 3;
        v[k] = (double)normal[a] * u[b] - (double)normal[b] * u[a];
    }

    double projected[2];
    float (*vertices)[2] = face->vertices;
    for (int j = 0; j < 3; ++j) {
        authored_plane_coordinates(tri->v[j], origin, u, v, projected);
        vertices[j][0] = projected[0];
        vertices[j][1] = projected[1];
    }

    for (int j = 0; j < 3; ++j) {
        const float *start = vertices[j], *end = vertices[(j + 1) % 3];
        const float dx = end[0] - start[0], dy = end[1] - start[1];
        const double length = hypot(dx, dy);
        face->lengths[j] = length;
        if (length > 0) {
            face->directions[j][0] = dx / length;
            face->directions[j][1] = dy / length;
        }
    }
    return face;
}

static bool outside_authored_face(const authored_face_t *face, const double center[2]) {
    bool positive = false, negative = false;
    for (int j = 0; j < 3; ++j) {
        const float *start = face->vertices[j];
        if (face->lengths[j] == 0) continue;
        const float ux = face->directions[j][0], uy = face->directions[j][1];
        const float rx = (float)center[0] - start[0], ry = (float)center[1] - start[1];
        const double side = (double)rx * uy - (double)ry * ux;
        positive |= side > 0;
        negative |= side < 0;
        if (positive && negative) return true;
    }
    return false;
}

static void closest_on_authored_face(const level_tri_t *tri, const float point[3], float out[3]) {
    const authored_face_t *face = prepare_authored_face(tri);
    double center[2];
    authored_plane_coordinates(point, face->origin, face->u, face->v, center);
    float closest_x = center[0], closest_y = center[1];
    double nearest_squared = INFINITY;
    if (outside_authored_face(face, center)) {
        for (int j = 0; j < 3; ++j) {
            const double edge_length = face->lengths[j];
            if (edge_length == 0) continue;
            const float *start = face->vertices[j], *end = face->vertices[(j + 1) % 3];
            const float ux = face->directions[j][0], uy = face->directions[j][1];
            const float rx = (float)center[0] - start[0], ry = (float)center[1] - start[1];
            const float along = (double)rx * ux + (double)ry * uy;
            float x = start[0], y = start[1];
            if (along >= edge_length) {
                x = end[0];
                y = end[1];
            } else if (along > 0) {
                x += along * ux;
                y += along * uy;
            }
            const double dx = x - center[0], dy = y - center[1];
            const double distance_squared = dx * dx + dy * dy;
            if (distance_squared < nearest_squared) {
                nearest_squared = distance_squared;
                closest_x = x;
                closest_y = y;
            }
        }
    }
    for (int k = 0; k < 3; ++k)
        out[k] = (face->origin[k] + closest_x * face->u[k]) + closest_y * face->v[k];
}

typedef void (*touch_fn)(void *ctx, const float n[3], float distance);
// Flags of the room triangle being reported (TRI_DRUM), for resolve_touch.
enum { CONTACT_SAFE_LANDING = 0x8000 };
static uint16_t touch_flags;
uint16_t world_contact_texture = LEVEL_NO_TEXTURE;
float world_contact_damage;

// Calls touch for every triangle within reach of p (shared with bodies.c).
void world_tri_query_indexed(const level_tri_t *tris,const uint32_t *indices,uint32_t count,const float p[3],float reach,
                     touch_fn touch, void *ctx) {
    // A padded squared bound can only discard points well outside the sphere.
    // Retain the original sqrt/comparison at its boundary and for all contacts.
    const float far2=(reach*reach)*1.000004f;
    for (uint32_t t = 0; t < count; ++t) {
        const level_tri_t *tri=&tris[indices ? indices[t] : t];
        const float plane = dot3(tri->n, p) - tri->d;
        if (plane > reach || plane < -reach) continue;
        float q[3], delta[3];
        if (tri->flags & TRI_AUTHORED_PLANE) closest_on_authored_face(tri, p, q);
        else world_closest_on_tri(p, tri->v[0], tri->v[1], tri->v[2], q);
        for (int i = 0; i < 3; ++i) delta[i] = p[i] - q[i];
        const float dist2=dot3(delta,delta);
        if (dist2>far2) continue;
        const float dist = sqrtf(dist2);
        if (dist >= reach) continue;
        float n[3];
        if (dist > 1e-6f) for (int i = 0; i < 3; ++i) n[i] = delta[i] / dist;
        else for (int i = 0; i < 3; ++i) n[i] = plane >= 0 ? tri->n[i] : -tri->n[i];
        touch_flags = tri->flags;
        world_contact_texture = tri->texture;
        touch(ctx, n, dist);
        touch_flags = 0;
        world_contact_texture = LEVEL_NO_TEXTURE;
    }
}

void world_tri_query(const level_tri_t *tris,uint32_t count,const float p[3],float reach,
                     touch_fn touch,void *ctx) {
    world_tri_query_indexed(tris,NULL,count,p,reach,touch,ctx);
}

typedef struct {
    touch_fn touch;
    void *ctx;
} body_adapter_t;

// Displacement of the surface being reported, per step; zero for rooms.
static float surface_step[3];

static void body_touch(void *ctx, const float n[3], float distance, const float velocity[3]) {
    const body_adapter_t *a = ctx;
    memcpy(surface_step, velocity, sizeof surface_step);
    a->touch(a->ctx, n, distance);
    memset(surface_step, 0, sizeof surface_step);
}

typedef struct {
    const float *p;
    float reach;
    touch_fn touch;
    void *ctx;
} near_ctx_t;

static void near_visit(void *ctx, const level_tri_t *tri) {
    const near_ctx_t *n = ctx;
    world_tri_query(tri, 1, n->p, n->reach, n->touch, n->ctx);
}

// Room triangles near Max for the current tick (gather_tick), copied into one
// small array so the many queries of a tick stay in the data cache.
#define TICK_TRIS 384
static level_tri_t tick_tris[TICK_TRIS];
static int tick_count = -1;      // -1: no gather (fall back to the grid)
static int tick_rooms[7], tick_room_count;
static float tick_dt = 1.0f;

enum { TICK_QUERY_SLOTS=4, TICK_QUERY_CONTACTS=64 };
typedef struct { float normal[3],distance;uint16_t flags,texture; } tick_contact_t;
typedef struct {
    float point[3],reach;
    tick_contact_t contacts[TICK_QUERY_CONTACTS];
    int count;
    bool valid,overflow;
} tick_query_t;
static tick_query_t tick_queries[TICK_QUERY_SLOTS];
static unsigned tick_query_misses;
// A body pose is fixed throughout one player_tick. Cache exact query inputs
// only until the next gather_tick; every contact callback still runs in order.
enum { TICK_BODY_QUERY_SLOTS=8 };
typedef struct { float normal[3],distance,step[3],damage;uint16_t flags,texture; } tick_body_contact_t;
typedef struct {
    float point[3],reach;
    tick_body_contact_t contacts[TICK_QUERY_CONTACTS];
    int count;
    bool valid,overflow;
} tick_body_query_t;
static tick_body_query_t tick_body_queries[TICK_BODY_QUERY_SLOTS];
static unsigned tick_body_query_next;


static void tick_query_clear(void) {
    tick_query_misses=0;
    tick_body_query_next=0;
}
typedef struct { tick_query_t *query;touch_fn touch;void *ctx; } tick_record_t;
static void tick_record_touch(void *ctx,const float normal[3],float distance) {
    tick_record_t *record=ctx;
    tick_query_t *q=record->query;
    if (q->count<TICK_QUERY_CONTACTS) {
        tick_contact_t *hit=&q->contacts[q->count++];
        memcpy(hit->normal,normal,sizeof hit->normal);hit->distance=distance;
        hit->flags=touch_flags;hit->texture=world_contact_texture;
    } else q->overflow=true;
    record->touch(record->ctx,normal,distance);
}
static __attribute__((noinline)) void tick_tri_query(const float point[3],float reach,touch_fn touch,void *ctx) {
    // Avoid repeated lookup/recording overhead for continuously changing
    // queries. Direct computation preserves every callback and contact.
    if (tick_query_misses>=TICK_QUERY_SLOTS) {
        world_tri_query(tick_tris,(uint32_t)tick_count,point,reach,touch,ctx);
        return;
    }
    // Only examine room queries recorded since gather_tick. Each hit
    // replays the original triangle callbacks in their original order.
    for (unsigned age=0;age<tick_query_misses;++age) {
        const tick_query_t *q=&tick_queries[tick_query_misses-1-age];
        if (!q->valid || memcmp(q->point,point,sizeof q->point) || memcmp(&q->reach,&reach,sizeof reach)) continue;
        for (int h=0;h<q->count;++h) {
            const tick_contact_t *hit=&q->contacts[h];
            touch_flags=hit->flags;world_contact_texture=hit->texture;
            touch(ctx,hit->normal,hit->distance);
            touch_flags=0;world_contact_texture=LEVEL_NO_TEXTURE;
        }
        return;
    }
    tick_query_t *q=&tick_queries[tick_query_misses++];
    q->valid=false;q->overflow=false;q->count=0;
    memcpy(q->point,point,sizeof q->point);q->reach=reach;
    tick_record_t record={q,touch,ctx};
    world_tri_query(tick_tris,(uint32_t)tick_count,point,reach,tick_record_touch,&record);
    q->valid=!q->overflow;
}

typedef struct { tick_body_query_t *query;body_adapter_t adapter; } tick_body_record_t;
static void tick_body_record_touch(void *ctx,const float normal[3],float distance,const float step[3]) {
    tick_body_record_t *record=ctx;
    tick_body_query_t *q=record->query;
    if(q->count<TICK_QUERY_CONTACTS){
        tick_body_contact_t *hit=&q->contacts[q->count++];
        memcpy(hit->normal,normal,sizeof hit->normal);hit->distance=distance;
        memcpy(hit->step,step,sizeof hit->step);hit->damage=world_contact_damage;
        hit->flags=touch_flags;hit->texture=world_contact_texture;
    }else q->overflow=true;
    body_touch(&record->adapter,normal,distance,step);
}
static void tick_bodies_query(const world_t *level,const float point[3],float reach,touch_fn touch,void *ctx) {
    // Only this tick's inserted queries can match. Recent substeps often
    // repeat the last contact point before moving on to a new one.
    const unsigned slots=tick_body_query_next<TICK_BODY_QUERY_SLOTS ? tick_body_query_next : TICK_BODY_QUERY_SLOTS;
    for(unsigned age=0;age<slots;++age){
        const unsigned slot=(tick_body_query_next-1-age)%TICK_BODY_QUERY_SLOTS;
        const tick_body_query_t *q=&tick_body_queries[slot];
        if(!q->valid || memcmp(q->point,point,sizeof q->point) || memcmp(&q->reach,&reach,sizeof reach))continue;
        body_adapter_t adapter={touch,ctx};
        for(int h=0;h<q->count;++h){
            const tick_body_contact_t *hit=&q->contacts[h];
            touch_flags=hit->flags;world_contact_texture=hit->texture;world_contact_damage=hit->damage;
            body_touch(&adapter,hit->normal,hit->distance,hit->step);
            touch_flags=0;world_contact_texture=LEVEL_NO_TEXTURE;world_contact_damage=0;
        }
        return;
    }
    tick_body_query_t *q=&tick_body_queries[tick_body_query_next++%TICK_BODY_QUERY_SLOTS];
    q->valid=false;q->overflow=false;q->count=0;
    memcpy(q->point,point,sizeof q->point);q->reach=reach;
    tick_body_record_t record={q,{touch,ctx}};
    bodies_query(level->bodies,tick_rooms,tick_room_count,point,reach,tick_body_record_touch,&record);
    q->valid=!q->overflow;
}

static void gather_visit(void *ctx, const level_tri_t *tri) {
    (void)ctx;
    if (tick_count >= 0 && tick_count < TICK_TRIS) tick_tris[tick_count++] = *tri;
    else tick_count = -1;        // too many: queries use the grid this tick
}

static void gather_tick(const world_t *level, int room, const float p[3], float reach) {
    tick_query_clear();
    tick_room_count = 1;
    tick_rooms[0] = room;
    for (int l = 0; l < 6; ++l)
        if (level->rooms[room].links[l] >= 0) tick_rooms[tick_room_count++] = level->rooms[room].links[l];
    tick_count = 0;
    if (!level->grids) { tick_count = -1; return; }
    for (int k = 0; k < tick_room_count && tick_count >= 0; ++k) {
        const level_room_t *r = &level->rooms[tick_rooms[k]];
        bool outside = false;
        for (int i = 0; i < 3; ++i)
            outside |= p[i] < r->min[i] - reach || p[i] > r->max[i] + reach;
        if (!outside) world_room_tris_near((world_t *)level, tick_rooms[k], p, reach, gather_visit, NULL);
    }
}

// Calls touch for every triangle of the current and linked rooms within reach,
// and for bodies (without their velocity; see resolve below).
static void query(const world_t *level, int room, const float p[3], float reach, touch_fn touch,
                  void *ctx) {
    if (tick_count >= 0 && room == tick_rooms[0]) {
        tick_tri_query(p,reach,touch,ctx);
        tick_bodies_query(level,p,reach,touch,ctx);
        return;
    }
    scene_query(level, room, p, reach, touch, ctx);
}

void scene_query(const world_t *level, int room, const float p[3], float reach,
                 void (*touch)(void *ctx, const float n[3], float distance), void *ctx) {
    scene_query_parts(level,room,p,reach,true,true,touch,ctx);
}

bool world_tri_support(const level_tri_t *tri,const float from[3],const float to[3],const float up[3]) {
    // Match the sphere collider's two-sided room/model triangles.
    if (fabsf(dot3(tri->n,up))<=.5f) return false;
    const float a=dot3(tri->n,from)-tri->d, b=dot3(tri->n,to)-tri->d;
    if ((a<0 && b<0) || (a>0 && b>0) || fabsf(a-b)<1e-7f) return false;
    float p[3],q[3],delta[3];
    for (int k=0;k<3;++k) p[k]=from[k]+(to[k]-from[k])*(a/(a-b));
    world_closest_on_tri(p,tri->v[0],tri->v[1],tri->v[2],q);
    for (int k=0;k<3;++k) delta[k]=p[k]-q[k];
    return dot3(delta,delta)<1e-8f;
}

typedef struct { float from[3],to[3]; bool found; } support_t;
static void support_visit(void *ctx,const level_tri_t *tri) {
    support_t *s=ctx;
    const float up[3]={0,1,0};
    if (!s->found) s->found=world_tri_support(tri,s->from,s->to,up);
}

bool scene_support(const world_t *world,int room,const float foot[3],float rise,float drop,
                   bool environment,bool objects) {
    int rooms[7]={room},count=1;
    for (int l=0;l<6;++l) if (world->rooms[room].links[l]>=0) rooms[count++]=world->rooms[room].links[l];
    support_t s={.from={foot[0],foot[1]+rise,foot[2]},.to={foot[0],foot[1]-drop,foot[2]}};
    for (int k=0;environment && k<count && !s.found;++k) {
        if (world->grids) world_room_tris_near((world_t *)world,rooms[k],foot,fmaxf(rise,drop)+.001f,support_visit,&s);
        else {
            const level_tri_t *tris=world_tris(world,rooms[k]);
            for (uint32_t t=0;t<world->rooms[rooms[k]].collision_count && !s.found;++t) support_visit(&s,&tris[t]);
        }
    }
    return s.found || (objects && bodies_support(world->bodies,rooms,count,s.from,s.to));
}

void scene_query_parts(const world_t *level,int room,const float p[3],float reach,
                       bool environment,bool objects,
                       void (*touch)(void *ctx,const float n[3],float distance),void *ctx) {
    scene_query_parts_cached(level,room,p,reach,environment,objects,touch,ctx,NULL);
}

void scene_query_parts_cached(const world_t *level,int room,const float p[3],float reach,
                              bool environment,bool objects,
                              void (*touch)(void *ctx,const float n[3],float distance),void *ctx,
                              scene_empty_region_t *cache) {
    scene_query_parts_excluding(level,room,p,reach,environment,objects,touch,ctx,cache,-1);
}

void scene_query_parts_excluding(const world_t *level,int room,const float p[3],float reach,
                                 bool environment,bool objects,
                                 void (*touch)(void *ctx,const float n[3],float distance),void *ctx,
                                 scene_empty_region_t *cache,int owner) {
    if (environment && cache && level->grids) {
        bool fits=cache->valid && cache->world==level && cache->room==room &&
                  cache->epoch==level->collision_epoch && reach<=cache->reach;
        for (int k=0;k<3;++k) fits &= p[k]>=cache->lo[k] && p[k]<=cache->hi[k];
        if (!fits) {
            cache->world=level;cache->room=room;cache->reach=reach;
            for (int k=0;k<3;++k) { cache->lo[k]=p[k]-.125f;cache->hi[k]=p[k]+.125f; }
            cache->empty=world_region_empty((world_t *)level,room,cache->lo,cache->hi,reach);
            cache->epoch=level->collision_epoch;cache->valid=true;
        }
        if (cache->empty) environment=false;
    }
    if (!environment && !objects) return;
    int rooms[7] = {room}, count = 1;
    for (int l = 0; l < 6; ++l)
        if (level->rooms[room].links[l] >= 0) rooms[count++] = level->rooms[room].links[l];
    for (int k = 0; environment && k < count; ++k) {
        const level_room_t *r = &level->rooms[rooms[k]];
        bool outside = false;
        for (int i = 0; i < 3; ++i)
            outside |= p[i] < r->min[i] - reach || p[i] > r->max[i] + reach;
        if (outside) continue;
        if (level->grids) {
            near_ctx_t n = {p, reach, touch, ctx};
            world_room_tris_near((world_t *)level, rooms[k], p, reach, near_visit, &n);
        } else {
            world_tri_query(world_tris(level, rooms[k]), r->collision_count, p, reach, touch, ctx);
        }
    }
    body_adapter_t a = {touch, ctx};
    if (objects) bodies_query_excluding(level->bodies, rooms, count, p, reach, owner, body_touch, &a);
}

typedef struct {
    float push[3];
    player_t *pl;
    const world_t *world;
} resolve_t;

static void resolve_touch(void *ctx, const float n[3], float dist) {
    resolve_t *r = ctx;
    const float depth = PLAYER_RADIUS - dist;
    if (depth > REST_DEPTH)
        for (int i = 0; i < 3; ++i) r->push[i] += n[i] * (depth - REST_DEPTH);
    player_t *pl = r->pl;
    float rate = world_contact_damage;
    float texture_rate = 0;
    if (r->world->surface_damage && world_contact_texture < r->world->texture_count)
        texture_rate = r->world->surface_damage[world_contact_texture];
    pl->surface_rate = fmaxf(pl->surface_rate, fmaxf(rate, texture_rate));
    if (pl->contact_count < PLAYER_MAX_CONTACTS) {
        contact_t *c = &pl->contacts[pl->contact_count++];
        memcpy(c->n, n, 12);
        c->depth = depth;
        c->flags = touch_flags | ((rate < 0 || texture_rate < 0) ? CONTACT_SAFE_LANDING : 0);
        c->texture = world_contact_texture;
        memcpy(c->v, surface_step, 12);   // displacement; substep() divides by h
    }
}

// Surfaces Max can jump from: within jump reach and facing up.
typedef struct {
    int count;
    float n[4][3], d[4];
} launch_t;

static void can_jump_touch(void *ctx, const float n[3], float dist) {
    launch_t *l = ctx;
    if (n[1] > JUMP_MIN_UP && l->count < 4) l->d[l->count] = dist, memcpy(l->n[l->count++], n, 12);
}

// Moves the sphere to target, pushing it out of every surface it overlaps
// further than the resting depth.
static void sweep(player_t *pl, const world_t *level, float target[3]) {
    pl->contact_count = 0;
    for (int pass = 0; pass < 4; ++pass) {
        resolve_t r = {.pl = pl, .world = level};
        const int before = pl->contact_count;
        query(level, pl->room, target, PLAYER_RADIUS, resolve_touch, &r);
        if (pl->contact_count == before) break;
        // Average the pushes of this pass so corners do not double-count.
        const float scale = 1.0f / (float)(pl->contact_count - before);
        float len = 0;
        for (int i = 0; i < 3; ++i) target[i] += r.push[i] * (pass == 0 ? 1.0f : scale), len += r.push[i] * r.push[i];
        if (len < 1e-10f) break;
    }
}

// Force on one movement axis (forward, side or up) from the input along that
// axis and Max's speed along it.
static float axis_force(float input, float speed) {
    const float f = WALK_GAIN * input - WALK_DAMP * speed;
    if (input > 0.01f) return fminf(fmaxf(f, 0), WALK_MAX);
    if (input < -0.01f) return fmaxf(fminf(f, 0), -WALK_MAX);
    return 0;
}

static void turn_step(player_t *pl, float input, float h) {
    float accel;
    if (fabsf(input) < 1e-4f) {
        accel = pl->yaw_rate > 0 ? -TURN_ACCEL : pl->yaw_rate < 0 ? TURN_ACCEL : 0;
    } else {
        const float error = input * TURN_MAX - pl->yaw_rate;
        accel = fabsf(error) < 0.01f ? 0 : fmaxf(-1, fminf(1, error / TURN_MAX)) * TURN_ACCEL;
    }
    float rate = fmaxf(-TURN_MAX, fminf(TURN_MAX, pl->yaw_rate + accel * h));
    if ((rate > 0 && pl->yaw_rate < 0) || (rate < 0 && pl->yaw_rate > 0)) rate = 0;
    pl->yaw_rate = rate;
    pl->yaw += rate * h;
    if (pl->yaw >= (float)M_PI) pl->yaw -= 2 * (float)M_PI;
    if (pl->yaw < -(float)M_PI) pl->yaw += 2 * (float)M_PI;
}

// SW03 separates the body's swimming direction from the eased camera view.
static void swim_axis(float *angle,float *rate,float input,float h,float maximum,float acceleration) {
    const float error = input * maximum - *rate;
    float force;
    if (fabsf(input) < 1e-4f) {
        force = *rate > 0 ? -acceleration : *rate < 0 ? acceleration : 0;
    } else if (fabsf(error) < .01f) {
        force = 1e-8f;
    } else {
        force = fmaxf(-1, fminf(1, error / maximum)) * acceleration;
    }
    float next = fmaxf(-maximum, fminf(maximum, *rate + force * h));
    const bool crossed = (next > 0 && *rate < 0) || (next < 0 && *rate > 0);
    // Small reversals survive one substep during the original underwater coast.
    if (crossed && fabsf(next) >= h * 2.5132741232) next = 0;
    *rate = next;
    *angle += next * h;
}

// A tick has ten substeps. Reuse the movement basis while the yaw bits match,
// including the sign of zero. Rope motion can change yaw between substeps.
typedef struct {
    uint32_t yaw_bits;
    float sine, cosine;
    bool valid;
} heading_t;

// A corner can constrain the next velocity to either face, their shared
// edge, or a stop. Choose the closest velocity that leaves both faces.
static void constrain_corner(const contact_t contacts[2], float velocity[3]) {
    double candidates[5][3] = {{0}};
    double normals[2][3];
    for (int k = 0; k < 3; ++k) {
        candidates[0][k] = velocity[k];
        for (int j = 0; j < 2; ++j) normals[j][k] = contacts[j].n[k];
    }
    for (int j = 0; j < 2; ++j) {
        double along = 0;
        for (int k = 0; k < 3; ++k) along += velocity[k] * normals[j][k];
        for (int k = 0; k < 3; ++k) candidates[j + 1][k] = velocity[k] - along * normals[j][k];
    }
    double edge[3], length_squared = 0, along = 0;
    for (int k = 0; k < 3; ++k) {
        const int a = (k + 1) % 3, b = (k + 2) % 3;
        edge[k] = normals[0][a] * normals[1][b] - normals[0][b] * normals[1][a];
        length_squared += edge[k] * edge[k];
        along += edge[k] * velocity[k];
    }
    if (length_squared > 1e-12)
        for (int k = 0; k < 3; ++k) candidates[3][k] = edge[k] * along / length_squared;

    int best = 4;
    double nearest = INFINITY;
    for (int i = 0; i < 5; ++i) {
        double distance = 0, side[2] = {0};
        for (int k = 0; k < 3; ++k) {
            const double delta = candidates[i][k] - velocity[k];
            distance += delta * delta;
            for (int j = 0; j < 2; ++j) side[j] += candidates[i][k] * normals[j][k];
        }
        if (side[0] >= -.001 && side[1] >= -.001 && distance < nearest) {
            nearest = distance;
            best = i;
        }
    }
    for (int k = 0; k < 3; ++k) velocity[k] = candidates[best][k];
}

static void contact_friction(player_t *pl, const world_t *level, float v[3],
                             const float player_velocity[3], const float passive[3],
                             float friction_factor, float h) {
    // Friction from the contact that pushes back hardest against gravity and drag.
    int best = -1;
    float best_dot = 0;
    for (int c = 0; c < pl->contact_count; ++c) {
        const float d = dot3(pl->contacts[c].n, passive);
        if (d < best_dot) best_dot = d, best = c;
    }
    if (best >= 0) {
        const float *n = pl->contacts[best].n;
        const float *sv = pl->contacts[best].v;
        const float normal_force = -best_dot;
        const unsigned texture = pl->contacts[best].texture;
        const float *surface = level->surface_friction && texture < (unsigned)level->texture_count
            ? level->surface_friction + 2 * texture : NULL;
        const float static_friction = surface ? surface[0] : STATIC_FRICTION;
        const float kinetic_friction = surface ? surface[1] : KINETIC_FRICTION;
        float tangent[3], change[3], rel[3];
        for (int i = 0; i < 3; ++i) rel[i] = player_velocity[i] - sv[i];
        const float vn = dot3(rel, n);
        // During push-off the previous support still opposes the full
        // separating velocity until the sphere clears its contact radius.
        const bool lifting_off = level->authored_contacts && pl->jump_timer > 0 && vn > 0;
        for (int i = 0; i < 3; ++i) tangent[i] = lifting_off ? rel[i] : rel[i] - vn * n[i];
        const float vt = sqrtf(dot3(tangent, tangent));
        // Static: nearly still, and the force needed to move is within reach.
        for (int i = 0; i < 3; ++i) change[i] = (v[i] - pl->v[i]) * PLAYER_MASS / h;
        const float needed = sqrtf(dot3(change, change));
        if (vt < 0.05f && needed <= static_friction * friction_factor * normal_force) {
            for (int i = 0; i < 3; ++i) v[i] -= tangent[i];
        } else if (vt > 0) {
            const float dv = fminf(vt, kinetic_friction * friction_factor * normal_force / PLAYER_MASS * h);
            for (int i = 0; i < 3; ++i) v[i] -= tangent[i] / vt * dv;
        }
    }
    memset(pl->ground_v, 0, sizeof pl->ground_v);
    if (best >= 0) memcpy(pl->ground_v, pl->contacts[best].v, sizeof pl->ground_v);
}

static void substep(player_t *pl, const world_t *level, const input_t *in, float h, heading_t *heading, int substep_index) {
    const bool recovering = pl->dizzy_elapsed > 0;
    pl->surface_rate = 0;
    // Original command layout: turn and forward are digital +-1 from keys.
    const float turn = in->turn;
    float move = in->move, side = 0;
    if (in->held & ACT_SLIDE_RIGHT) side += 1;
    if (in->held & ACT_SLIDE_LEFT) side -= 1;
    const bool jump = (in->held & ACT_JUMP) != 0 && pl->dizzy_elapsed == 0;
    const bool stroke=(in->held&(ACT_JUMP|ACT_KICK))!=0;
    const float *swim=level->swim;
    const bool oriented=swim[SWIM_TURN_MAX]>0;
    const uint8_t previous_mode=pl->water_mode;
    float surface=0;
    water_sample_t medium={.gravity=1};
    if (swim[SWIM_BUOYANCY]>0 && level->water_sample) {
        level->water_sample(level->water_ctx,pl->room,pl->p,swim,&medium);
        pl->water_mode=medium.mode;
    } else {
        const bool inside=swim[SWIM_PERIOD]>0 && level->water_at &&
            level->water_at(level->water_ctx,pl->p,swim[SWIM_BAND],&surface);
        pl->water_mode=inside ? (pl->p[1]<surface-swim[SWIM_BAND] ? 2 : 3) : 0;
        if (inside) { medium.gravity=0;medium.drag=swim[SWIM_DRAG]; }
    }
    const bool wet=pl->water_mode!=0;
    if (oriented) {
        if (wet && !previous_mode) {
            const float speed=sqrtf(dot3(pl->v,pl->v));
            pl->pitch_rate=0;
            pl->swim_pitch=speed>1e-4f ? pl->v[1]/speed*swim[SWIM_PITCH_LIMIT] : 0;
            pl->swim_pitch=fmaxf(-swim[SWIM_PITCH_LIMIT],fminf(swim[SWIM_PITCH_LIMIT],pl->swim_pitch));
        }
        if (!wet) pl->swim_pitch=0;
        if (pl->water_mode!=2) pl->pitch_rate=0;
    }
    if (!wet) { pl->swim_clock=0;pl->pitch_rate=0; }
    else {
        if (pl->water_mode==2) {
            if (oriented) {
                swim_axis(&pl->swim_pitch,&pl->pitch_rate,-in->move,h,swim[SWIM_TURN_MAX],swim[SWIM_TURN]);
                pl->swim_pitch=fmaxf(-swim[SWIM_PITCH_LIMIT],fminf(swim[SWIM_PITCH_LIMIT],pl->swim_pitch));
            } else {
                const float desired=-in->move*swim[SWIM_TURN];
                float acceleration=fmaxf(-1,fminf(1,(desired-pl->pitch_rate)/swim[SWIM_TURN]))*TURN_ACCEL;
                pl->pitch_rate=fmaxf(-swim[SWIM_TURN],fminf(swim[SWIM_TURN],pl->pitch_rate+acceleration*h));
                pl->pitch=fmaxf(-swim[SWIM_PITCH_LIMIT],fminf(swim[SWIM_PITCH_LIMIT],pl->pitch+pl->pitch_rate*h));
            }
            if (!oriented) {
                pl->air=fmaxf(0,pl->air-h/swim[SWIM_BREATH]);
                if (pl->air<=0) pl->health=0;
            }
        }
    }
    if (!oriented && pl->water_mode!=2 && swim[SWIM_REFILL]>0)
        pl->air=fminf(1,pl->air+h*swim[SWIM_REFILL]);
    if (oriented && pl->water_mode==2) {
        swim_axis(&pl->yaw,&pl->yaw_rate,turn,h,swim[SWIM_TURN_MAX],swim[SWIM_TURN]);
        if (pl->yaw >= (float)M_PI) pl->yaw -= 2*(float)M_PI;
        if (pl->yaw < -(float)M_PI) pl->yaw += 2*(float)M_PI;
    } else turn_step(pl, turn, h);
    if (!wet && !pl->grounded) move *= AIR_MOVE, side *= AIR_SIDE;
    // The surface walking force retains three quarters of forward input;
    // bounded native coast/drive observations also show its downward tilt.
    if (oriented && pl->water_mode==3) move *= .75f;

    // The original walks along (sin yaw, 0, -cos yaw); turning right raises yaw.
    uint32_t yaw_bits;
    memcpy(&yaw_bits, &pl->yaw, sizeof(yaw_bits));
    if (!heading->valid || heading->yaw_bits != yaw_bits) {
        heading->sine = sinf(pl->yaw);
        heading->cosine = cosf(pl->yaw);
        heading->yaw_bits = yaw_bits;
        heading->valid = true;
    }
    const float surface_pitch=oriented && pl->water_mode==3 ? -swim[SWIM_SURFACE_TILT] : 0;
    const float surface_cos=surface_pitch ? cosf(surface_pitch) : 1;
    const float fwd[3] = {heading->sine*surface_cos, surface_pitch ? sinf(surface_pitch) : 0,
                          -heading->cosine*surface_cos};
    const float right[3] = {heading->cosine, 0, heading->sine};
    float force[3] = {0, -GRAVITY * PLAYER_MASS * medium.gravity, 0};
    // Gravity and drag only: the original's friction normal force (walking
    // into a wall does not make it grip).
    float passive[3] = {0, -GRAVITY * PLAYER_MASS * medium.gravity, 0};
    float friction_factor = 1.0f;

    // Walking: aim along the input direction at the largest input's strength.
    float target[3];
    for (int i = 0; i < 3; ++i) target[i] = fwd[i] * move + right[i] * side;
    const float length = sqrtf(dot3(target, target));
    if (pl->water_mode!=2 && length > 1e-4f) {
        const float strength = fmaxf(fabsf(move), fabsf(side)) / length;
        for (int i = 0; i < 3; ++i) target[i] *= strength;
        float rel[3];
        for (int i = 0; i < 3; ++i) rel[i] = pl->v[i] - pl->ground_v[i];
        float f = axis_force(dot3(target, fwd), dot3(rel, fwd));
        float s = axis_force(dot3(target, right), dot3(rel, right));
        const float both = sqrtf(f * f + s * s);
        if (both > WALK_MAX) f *= WALK_MAX / both, s *= WALK_MAX / both;
        for (int i = 0; i < 3; ++i) force[i] += fwd[i] * f + right[i] * s;
    } else {
        friction_factor = IDLE_FRICTION_FACTOR;
    }

    // Jumping: an impulse, then a float that cancels part of gravity while held.
    bool floating = false;
    float impulse_up = 0;
    float swim_impulse[3]={0,0,0};
#ifdef MR64_PLAYER_OPENING
    if (pl->jump_pose_seconds > 0)
        pl->jump_pose_seconds = fminf(JUMP_POSE_DURATION, pl->jump_pose_seconds + h);
#endif
    pl->jump_timer -= h;
    if (pl->jump_timer >= 0) floating = jump && !wet;
    else pl->jump_timer = 0;
    if (wet) pl->swim_clock=pl->jump_timer;
    if (recovering && (in->held & ACT_JUMP)) pl->jump_spent = true;
    else if (wet ? !stroke : !jump) pl->jump_spent = false;
    if (!wet && pl->jump_timer == 0 && jump && !pl->jump_spent) {
        launch_t launch = {0};
        const uint32_t tj = CLOCK();
        query(level, pl->room, pl->p, PLAYER_RADIUS * JUMP_REACH, can_jump_touch, &launch);
        player_time_jump += CLOCK() - tj;
        if (launch.count) {
            impulse_up = JUMP_IMPULSE;
#ifdef MR64_PLAYER_OPENING
            pl->jump_pose_seconds = h;
#endif
            pl->spawn_fall_view = pl->fall_view = false;
            pl->jump_timer = JUMP_FLOAT_TIME;
            pl->jump_spent = true;
            floating = true;
            // Pushing off stops motion into every launch surface: walking
            // into NGCAVE's sloped ledge lip while jumping deflects Max up.
            for (int c = 0; c < launch.count; ++c) {
                const float into = dot3(pl->v, launch.n[c]);
                if (into < 0)
                    for (int i = 0; i < 3; ++i) pl->v[i] -= into * launch.n[c][i];
            }
        }
    }
    if (floating) force[1] += GRAVITY * PLAYER_MASS * JUMP_FLOAT_FRACTION;
    if (wet) {
        const float pitch=oriented ? pl->swim_pitch : pl->pitch;
        const float facing[3]={heading->sine*cosf(pitch),sinf(pitch),-heading->cosine*cosf(pitch)};
        if (stroke && pl->swim_clock<=0 && (pl->water_mode==2 || !pl->jump_spent)) {
            pl->jump_timer=pl->swim_clock=swim[SWIM_PERIOD];pl->jump_spent=true;
            if (pl->water_mode==3) impulse_up=(in->held&ACT_KICK) ?
                swim[SWIM_STRONG_IMPULSE]/swim[SWIM_PERIOD] : swim[SWIM_SURFACE_IMPULSE];
            else for (int i=0;i<3;++i)
                swim_impulse[i]=facing[i]*swim[(in->held&ACT_KICK) ? SWIM_STRONG_IMPULSE : SWIM_IMPULSE];
        }
        for (int i=0;i<3;++i) {
            if (pl->water_mode==2 && stroke && pl->swim_clock>0)
                force[i]+=PLAYER_MASS*swim[SWIM_BOOST]*facing[i];
        }
    }
    for (int i=0;i<3;++i) {
        const float drag=-PLAYER_MASS*medium.drag*pl->v[i];
        force[i]+=drag;passive[i]+=drag;
    }

    // Force zones in the current room (FORCE.OAT velocity fields).
    const level_zone_t *zones = world_zones(level, pl->room);
    for (uint32_t z = 0; z < level->rooms[pl->room].zone_count; ++z) {
        if (level->zone_enabled && !level->zone_enabled(level->zone_enabled_ctx,pl->room,z)) continue;
        bool in = true;
        for (int i = 0; i < 3; ++i) in &= pl->p[i] >= zones[z].min[i] && pl->p[i] <= zones[z].max[i];
        if (!in) continue;
        const float *d = zones[z].direction;
        const float weight=level->zone_weight ? level->zone_weight(level->zone_enabled_ctx,pl->room,z,pl->p) : 1;
        if (zones[z].effect != ZONE_VELOCITY) {
            for (int i = 0; i < 3; ++i) force[i] += PLAYER_MASS * d[i] * weight;
            continue;
        }
        if (level->authored_contacts) {
            // Preserve the operation order of the verified slide integration.
            const float length = sqrtf(dot3(d, d));
            if (length > 1e-6f) {
                const float along = dot3(pl->v, d) / length;
                for (int i = 0; i < 3; ++i)
                    force[i] += zones[z].drag * PLAYER_MASS *
                        (.75f * (length - along) * d[i] / length + .25f * (d[i] - pl->v[i])) * weight;
            }
        } else velocity_field_add(force, &zones[z], pl->v, PLAYER_MASS * weight);
    }

    if (level->zone_acceleration) {
        float acceleration[3]={0};
        level->zone_acceleration(level->zone_acceleration_ctx,pl->p,acceleration);
        for (int i=0;i<3;++i) force[i]+=PLAYER_MASS*acceleration[i];
    }

    // The dry jump impulse is already part of the velocity sampled by
    // air resistance on the native launch substep.
    float air_v[3] = {pl->v[0], pl->v[1], pl->v[2]};
    if (level->authored_contacts && !wet) air_v[1] += impulse_up / PLAYER_MASS;
    // Air drag: quadratic up to 6.25 units/s, constant above.
    const float speed2 = dot3(air_v, air_v);
    if (speed2 > 0) {
        const float speed = sqrtf(speed2);
        const float s = speed < 6.25f ? speed2 : 39.0625f;
        const float drag = AIR_FRICTION * 1100.0f * s / 156.25f;
        for (int i = 0; i < 3; ++i) force[i] -= air_v[i] / speed * drag, passive[i] -= air_v[i] / speed * drag;
    }

    // Integrate, then let the world decide where Max can be.
    float v[3], next[3];
    for (int i = 0; i < 3; ++i) v[i] = pl->v[i] + force[i] / PLAYER_MASS * h + swim_impulse[i]/PLAYER_MASS;
    v[1] += impulse_up / PLAYER_MASS;
    if (impulse_up > 0 && !wet)
        // Jumping off a moving body keeps its motion (NGCAVE's rocking slab).
        for (int i = 0; i < 3; ++i) v[i] += fmaxf(0.0f, pl->ground_v[i] - pl->v[i]) * (i == 1);
    if (level->authored_contacts) {
        contact_friction(pl, level, v, pl->v, pl->previous_load, friction_factor, h);
        memcpy(pl->previous_load, passive, sizeof pl->previous_load);
    }
    const float vv = dot3(v, v);
    if (vv > SPEED_CAP * SPEED_CAP)
        for (int i = 0; i < 3; ++i) v[i] *= SPEED_CAP / sqrtf(vv);
    for (int i = 0; i < 3; ++i) next[i] = pl->p[i] + v[i] * h;
    const uint32_t ts = CLOCK();
    if (level->authored_contacts) {
        pl->contact_count = 0;
        resolve_t result = {.pl=pl, .world=level};
        query(level, pl->room, pl->p, PLAYER_RADIUS, resolve_touch, &result);
    } else sweep(pl, level, next);
    player_time_sweep += CLOCK() - ts;
    // Surfaces Max has sunk into past his resting depth stop motion into
    // them, relative to their own motion: a rising body carries Max with it
    // (FALL's skulls launch him at their speed). Lighter touches do not.
    const float approach_y = v[1];
    bool safe_landing = false;
    const bool corner = level->authored_contacts && pl->contact_count == 2 &&
        (pl->contacts[0].flags & pl->contacts[1].flags & TRI_AUTHORED_PLANE);
    if (corner) constrain_corner(pl->contacts, v);
    for (int c = 0; c < pl->contact_count; ++c) {
        if (pl->contacts[c].n[1] > JUMP_MIN_UP) pl->spawn_fall_view = false;
        safe_landing |= (pl->contacts[c].flags & (CONTACT_SAFE_LANDING | TRI_DRUM)) != 0;
        if (corner || (!level->authored_contacts && pl->contacts[c].depth < REST_DEPTH)) continue;
        float rel[3];
        for (int i = 0; i < 3; ++i) rel[i] = v[i] - pl->contacts[c].v[i] / tick_dt;
        const float into = dot3(rel, pl->contacts[c].n);
        if (into < (level->authored_contacts ? -.001f : 0)) {
            for (int i = 0; i < 3; ++i) v[i] -= into * pl->contacts[c].n[i];
            // Drum skins throw Max back up at DRUM_BOUNCE whatever his landing speed.
            if ((pl->contacts[c].flags & TRI_DRUM) && pl->contacts[c].n[1] > 0.7f && into < -1.0f)
                for (int i = 0; i < 3; ++i) v[i] += pl->contacts[c].n[i] * fmaxf(-into, DRUM_BOUNCE);
        }
    }
    if (level->landing_impacts && !safe_landing && !wet) {
        const float impact = v[1] - approach_y;
        if (impact > pl->landing_impact) pl->landing_impact = impact;
        if (impact > 13 && pl->dizzy_elapsed == 0) pl->dizzy_elapsed = h;
    }
    float push[3] = {0};
    if (!level->authored_contacts) for (int i = 0; i < 3; ++i) push[i] = next[i] - (pl->p[i] + v[i] * h);
    pl->grounded = pl->contact_count > 0;
#ifdef MR64_PLAYER_OPENING
    // A held stomp starts retracting on the contact substep.
    if (pl->grounded && pl->attack_phase == 1 && pl->strike_pose == STRIKE_STOMP) {
        float remaining = (PLAYER_SUBSTEPS - 1 - substep_index) * h;
        if (ATTACK_ACTIVE - pl->attack_timer - remaining >= STOMP_EXTEND_SECONDS) {
            pl->attack_phase = 2;
            pl->attack_timer = ATTACK_RECOVER - remaining;
        }
    }
#else
    (void)substep_index;
#endif
    for (int c = 0; c < pl->contact_count; ++c)
        for (int i = 0; i < 3; ++i) pl->contacts[c].v[i] /= tick_dt;

    if (!level->authored_contacts)
        contact_friction(pl, level, v, v, passive, friction_factor, h);
    for (int i = 0; i < 3; ++i) {
        const float out = push[i];
        pl->p[i] += v[i] * h + out;
        pl->v[i] = v[i];
    }
    if (level->bumper_at) level->bumper_at(level->bumper_ctx,pl->p,pl->v,PLAYER_RADIUS,tick_dt);
    pl->room = world_locate(level, pl->room, pl->p);
    pl->health -= pl->surface_rate * h;
    if (level->zone_damage) pl->health-=level->zone_damage(level->zone_damage_ctx,pl->p,h)*h;
    // The automatic target persists through slow falls and manual glances.
    // Contact, water or a jump clears it; a fast dry fall sets it. The opening
    // fall starts looking down, while an ordinary short jump stays level.
    if (wet) pl->dizzy_elapsed = 0;
    else if (recovering) {
        pl->dizzy_elapsed += h;
        if (pl->dizzy_elapsed >= 3) pl->dizzy_elapsed = 0;
    }
    // An entrance can start against a shaft wall or ceiling before Max lands.
    if (wet) pl->spawn_fall_view = false;
    if (wet || (pl->grounded && !pl->spawn_fall_view)) pl->fall_view=false;
    else if (pl->v[1] < -PITCH_FALL_SPEED) pl->fall_view=true;
    const float look = oriented && wet ? pl->swim_pitch : pl->fall_view ? -(float)M_PI / 2 : 0;
    const float step = PITCH_RATE * h;
    if (oriented || pl->water_mode!=2)
        pl->pitch = look < pl->pitch ? fmaxf(look, pl->pitch - step) : fminf(look, pl->pitch + step);
}


// Vertical ropes: up/down climb, turns orbit opposite free movement, and a
// fresh jump press lets go. AC06 supplies axial damping and gravity flags;
// AC05 keeps the accepted fixed controller. Max faces the axis at orbit radius.
static bool rope_sample(const world_t *level,int rope,float fraction,float dt,rope_sample_t *out) {
    if (level->rope_sample) return level->rope_sample(level->rope_ctx,rope,fraction,dt,out);
    if (rope<0 || rope>=level->rope_count) return false;
    *out=(rope_sample_t){.line=level->ropes[rope],.flags=ROPE_VERTICAL|ROPE_NO_GRAVITY};
    return true;
}
static bool rope_near(const player_t *pl,const world_t *level,int rope) {
    if (!level->ropes) return true; // custom dynamics probes can supply geometry only through the callback
    const int room=level->ropes[rope].room;
    if (room==pl->room) return true;
    // Match the collision query's room neighborhood before transforming a
    // distant rope on every physics substep. Attachment itself stays valid
    // when a player crosses a room boundary while hanging.
    for (int k=0;k<6;++k) if (level->rooms[pl->room].links[k]==room) return true;
    return false;
}
static void rope_detach(player_t *pl,const world_t *level) {
    if (level->rope_transition) level->rope_transition(level->rope_ctx,pl->rope,false);
    pl->rope=-1;pl->rope_cooldown=.5f;
}
static void rope_tick(player_t *pl, const world_t *level, const input_t *in) {
    rope_sample_t sample;
    if (!rope_sample(level,pl->rope,1,in->dt,&sample)) { rope_detach(pl,level);return; }
    const level_rope_t *r = &sample.line;
    const float h = in->dt / PLAYER_SUBSTEPS;
    const bool dynamic = level->rope_sample != NULL;
    float y = pl->p[1], vy = pl->v[1];
    for (int s = 0; s < PLAYER_SUBSTEPS; ++s) {
        turn_step(pl, -in->turn, h);
        if (!dynamic) continue;
        if (!rope_sample(level,pl->rope,(float)(s+1)/PLAYER_SUBSTEPS,in->dt,&sample)) {
            rope_detach(pl,level);return;
        }
        const float relative = vy-sample.velocity[1];
        const float speed = sqrtf(pl->v[0]*pl->v[0]+vy*vy+pl->v[2]*pl->v[2]);
        const float drag = speed>0 ? AIR_FRICTION*1100.0f*fminf(speed*speed,39.0625f)/156.25f/PLAYER_MASS/speed : 0;
        const float acceleration = axis_force(in->move,relative)/PLAYER_MASS-
            sample.along_damping/PLAYER_MASS*relative-drag*vy-
            ((sample.flags&ROPE_NO_GRAVITY) ? 0 : GRAVITY);
        vy += acceleration*h;
        y += vy*h;
        const float lo = fminf(r->a[1],r->b[1])+PLAYER_RADIUS;
        const float hi = fmaxf(r->a[1],r->b[1])-PLAYER_RADIUS;
        if (y<lo || y>hi) { y=fminf(hi,fmaxf(lo,y));vy=sample.velocity[1]; }
    }
    // AC05 retains its accepted fixed controller. AC06 supplies native axial
    // damping: released input keeps decaying velocity rather than stopping.
    if (!dynamic) {
        const float lo = fminf(r->a[1], r->b[1]) + PLAYER_RADIUS, hi = fmaxf(r->a[1], r->b[1]) - PLAYER_RADIUS;
        y = fminf(hi, fmaxf(lo, pl->p[1] + in->move * ROPE_CLIMB * in->dt));
    }
    const float fx = sinf(pl->yaw), fz = -cosf(pl->yaw);
    const float p[3] = {r->a[0] - fx * r->orbit, y, r->a[2] - fz * r->orbit};
    for (int i = 0; i < 3; ++i) pl->v[i] = in->dt > 0 ? (p[i] - pl->p[i]) / in->dt : 0;
    if (dynamic) pl->v[1] = vy;
    memcpy(pl->p, p, sizeof p);
    const bool jump = (in->held & ACT_JUMP) != 0;
    if (!jump) pl->jump_spent = false;
    if (jump && !pl->jump_spent) {
        pl->jump_spent = true;
        rope_detach(pl,level);
        pl->v[0] = fx * ROPE_PUSH, pl->v[1] = 0, pl->v[2] = fz * ROPE_PUSH;
    }
    pl->grounded = false;
    pl->room = world_locate(level, pl->room, pl->p);
}

// Horizontal ropes constrain a sphere to a cylindrical orbit around the
// authored segment. Trim each endpoint by Max's radius, as observed in the
// native rope's world frame. The parent's visual scale does not shorten it.
static bool rope_radial(const level_rope_t *r,const float p[3],float axis[3],float radial[3],float *radius) {
    float length=0;
    for (int k=0;k<3;++k) { axis[k]=r->b[k]-r->a[k];length+=axis[k]*axis[k]; }
    length=sqrtf(length);
    if (length<=1e-6f) return false;
    for (int k=0;k<3;++k) axis[k]/=length;
    float offset[3];for (int k=0;k<3;++k) offset[k]=p[k]-r->a[k];
    const float lo=fminf(PLAYER_RADIUS,length*.5f),hi=length-lo;
    const float along=fminf(hi,fmaxf(lo,dot3(offset,axis)));
    *radius=0;
    for (int k=0;k<3;++k) { radial[k]=offset[k]-axis[k]*along;*radius+=radial[k]*radial[k]; }
    *radius=sqrtf(*radius);
    if (*radius<=1e-6f) return false;
    for (int k=0;k<3;++k) radial[k]/=*radius;
    return true;
}

static void horizontal_rope_step(player_t *pl,const world_t *level,const input_t *in,
                                 const rope_sample_t *sample,float h) {
    float axis[3],normal[3],radius;
    if (!rope_radial(&sample->line,pl->p,axis,normal,&radius)) { rope_detach(pl,level);return; }
    turn_step(pl,in->turn,h);
    float relative[3];for (int k=0;k<3;++k) relative[k]=pl->v[k]-sample->velocity[k];
    const float along=dot3(relative,axis),radial=dot3(relative,normal);
    float tangent[3];for (int k=0;k<3;++k) tangent[k]=relative[k]-normal[k]*radial-axis[k]*along;
    const float speed=sqrtf(dot3(pl->v,pl->v));
    const float drag=speed>0 ? AIR_FRICTION*1100.0f*fminf(speed*speed,39.0625f)/156.25f/PLAYER_MASS/speed : 0;
    float passive[3];for (int k=0;k<3;++k) passive[k]=-drag*pl->v[k];
    if (!(sample->flags&ROPE_NO_GRAVITY)) passive[1]-=GRAVITY;
    // Independently fitted from native no-input substeps, including an
    // extended stationary-parent capture. Radial passive force is cancelled.
    const float correction=1500*(sample->line.orbit-radius)-30*radial-
        2*dot3(tangent,tangent)/radius-dot3(passive,normal);
    float drive[3]={sinf(pl->yaw)*in->move,0,-cosf(pl->yaw)*in->move};
    const float side=(in->held&ACT_SLIDE_RIGHT ? 1.f : 0)-(in->held&ACT_SLIDE_LEFT ? 1.f : 0);
    drive[0]+=cosf(pl->yaw)*side;drive[2]+=sinf(pl->yaw)*side;
    const float into=dot3(drive,normal);
    for (int k=0;k<3;++k) drive[k]-=into*normal[k];
    const float drive_length=sqrtf(dot3(drive,drive));
    const float strength=fmaxf(fabsf(in->move),fabsf(side));
    float control[3]={0};
    if (drive_length>1e-4f) {
        for (int k=0;k<3;++k) drive[k]/=drive_length;
        const float force=axis_force(strength,dot3(relative,drive));
        for (int k=0;k<3;++k) control[k]=force/PLAYER_MASS*drive[k];
    }
    float velocity[3],next[3];
    for (int k=0;k<3;++k) {
        const float accel=passive[k]+correction*normal[k]-sample->across_damping/PLAYER_MASS*tangent[k]-
            sample->along_damping/PLAYER_MASS*along*axis[k]+control[k];
        velocity[k]=pl->v[k]+accel*h;
    }
    const float speed2=dot3(velocity,velocity);
    if (speed2>SPEED_CAP*SPEED_CAP)
        for (int k=0;k<3;++k) velocity[k]*=SPEED_CAP/sqrtf(speed2);
    for (int k=0;k<3;++k) next[k]=pl->p[k]+velocity[k]*h;
    sweep(pl,level,next);
    for (int c=0;c<pl->contact_count;++c) {
        if (pl->contacts[c].depth<REST_DEPTH) continue;
        float rel[3];for (int k=0;k<3;++k) rel[k]=velocity[k]-pl->contacts[c].v[k]/tick_dt;
        const float into=dot3(rel,pl->contacts[c].n);
        if (into<0) for (int k=0;k<3;++k) velocity[k]-=into*pl->contacts[c].n[k];
    }
    memcpy(pl->p,next,sizeof next);memcpy(pl->v,velocity,sizeof velocity);
    pl->grounded=false;pl->water_mode=0;pl->jump_timer=0;
    pl->room=world_locate(level,pl->room,pl->p);
    const bool jump=(in->held&ACT_JUMP)!=0;
    if (!jump) pl->jump_spent=false;
    if (jump && !pl->jump_spent) {
        pl->jump_spent=true;
        // Native releases after the first attached substep, adding one
        // unit/s away from the rope rather than the Temple climb push.
        if (rope_radial(&sample->line,pl->p,axis,normal,&radius))
            for (int k=0;k<3;++k) pl->v[k]+=normal[k];
        rope_detach(pl,level);
    }
}

static void horizontal_rope_catch(player_t *pl,const world_t *level,float fraction,float dt) {
    if (pl->rope_cooldown>0 || (level->rope_kinds && !(level->rope_kinds[pl->room]&ROPE_CATCH_HORIZONTAL))) return;
    for (int i=0;i<level->rope_count;++i) {
        if (!rope_near(pl,level,i)) continue;
        rope_sample_t sample;
        if (!rope_sample(level,i,fraction,dt,&sample) || (sample.flags&ROPE_VERTICAL)) continue;
        float axis[3],normal[3],radius;
        if (!rope_radial(&sample.line,pl->p,axis,normal,&radius) || radius>sample.line.capture) continue;
        float relative[3];for (int k=0;k<3;++k) relative[k]=pl->v[k]-sample.velocity[k];
        if (dot3(relative,normal)>=0) continue;
        pl->rope=i;pl->yaw=atan2f(-normal[0],normal[2]);pl->yaw_rate=0;pl->water_mode=0;
        if (level->rope_transition) level->rope_transition(level->rope_ctx,i,true);
        return;
    }
}

// A rope catches Max when he moves toward its axis within the capture radius.
static void rope_catch(player_t *pl, const world_t *level, float dt) {
    pl->rope_cooldown = fmaxf(0, pl->rope_cooldown - dt);
    if (pl->rope_cooldown>0 || (level->rope_kinds && !(level->rope_kinds[pl->room]&ROPE_CATCH_VERTICAL))) return;
    for (int i = 0; i < level->rope_count; ++i) {
        if (level->rope_sample && !rope_near(pl,level,i)) continue;
        rope_sample_t sample;
        if (!rope_sample(level,i,1,dt,&sample) || !(sample.flags&ROPE_VERTICAL)) continue;
        const level_rope_t *r = &sample.line;
        const float dx = r->a[0] - pl->p[0], dz = r->a[2] - pl->p[2];
        const float lo = fminf(r->a[1], r->b[1]), hi = fmaxf(r->a[1], r->b[1]);
        if (pl->p[1] < lo || pl->p[1] > hi || dx * dx + dz * dz > r->capture * r->capture) continue;
        if (pl->v[0] * dx + pl->v[2] * dz <= 0) continue;   // moving away
        pl->rope = i;
        pl->yaw = atan2f(dx, -dz);   // face the rope
        pl->yaw_rate = 0;
        if (level->rope_transition) level->rope_transition(level->rope_ctx,i,true);
        return;
    }
}

#ifdef MR64_PLAYER_OPENING
static void update_walk_pose(player_t *pl, const input_t *in) {
    const float dt=in->dt;
    bool was_walking=pl->walking;
    uint8_t previous=pl->walk_variant;
    pl->walking=false;
    pl->walk_variant=GAIT_WALK;
    if (!pl->grounded || PLAYER_LOCOMOTION(pl)!=1 || dt<=0 ||
        (pl->attack_phase && pl->attack_kind==ATTACK_KICK)) return;
    // Measure stride relative to the supporting surface.
    float vx=pl->v[0]-pl->ground_v[0], vz=pl->v[2]-pl->ground_v[2];
    float vy=pl->v[1]-pl->ground_v[1];
    float speed=sqrtf(vx*vx+vy*vy+vz*vz);
    int side=!!(in->held & ACT_SLIDE_RIGHT)-!!(in->held & ACT_SLIDE_LEFT);
    float s=sinf(pl->yaw), c=cosf(pl->yaw);
    float forward=s*vx-c*vz, sideways=c*vx+s*vz;
    // Gravity can set the body moving sideways again after it comes to rest
    // on a slope. With no side button, the motion selects the starting foot.
    bool continuing_walk=was_walking && previous==GAIT_WALK;
    bool coasting=!continuing_walk && !in->turn && !in->move && speed>=.5f &&
                  (fabsf(sideways)>fabsf(forward) || (was_walking && previous!=GAIT_WALK));
    if (speed<.5f && !in->turn && !in->move && !side) {
        if (was_walking) {
            // The walk changes its leading foot at frames ten and thirty.
            bool left=previous!=GAIT_WALK || pl->walk_frame<10.f || pl->walk_frame>=30.f;
            pl->walk_variant=left ? GAIT_LEFT_REST : GAIT_RIGHT_REST;
            pl->walk_frame=previous==GAIT_WALK ? 0.f : 9.f;
        } else if (previous>=GAIT_RIGHT_REST) {
            pl->walk_variant=previous;
            if (pl->walk_frame<9.f) pl->walk_frame=fminf(9.999f,pl->walk_frame+60.f*dt);
        }
        return;
    }
    if (!in->move && (side || coasting || (in->turn && vx*vx+vz*vz<.25f))) {
        bool continuing=was_walking && previous!=GAIT_WALK;
        uint8_t variant=previous;
        float rate=30.f;
        if (side || coasting) {
            if (speed<.5f) return;
            if (side || !continuing)
                variant=(side ? side>0 : sideways>0) ? GAIT_RIGHT_SHUFFLE : GAIT_LEFT_SHUFFLE;
            rate*=fminf(1.f,speed/3.5f);
        } else if (!continuing) variant=in->turn<0 ? GAIT_RIGHT_SHUFFLE : GAIT_LEFT_SHUFFLE;
        pl->walk_variant=variant;
        pl->walk_frame=fmodf((continuing && previous==variant ? pl->walk_frame : 0.f)+rate*dt,SHUFFLE_FRAMES);
        pl->walking=true;
        return;
    }
    if ((!was_walking || previous!=GAIT_WALK) && !in->move) return;
    // A forward or backward diagonal uses the full ground speed for its
    // stride. Keep that clip as the two velocity components decay together.
    if (speed<.5f || forward==0) return;
    if (!side && !continuing_walk && fabsf(forward)<fabsf(sideways)) return;
    float rate=copysignf(fminf(50.f,speed/.07f),forward);
    float frame=(was_walking && previous==GAIT_WALK ? pl->walk_frame : 10.f) + rate*dt;
    pl->walk_frame=fmodf(frame,WALK_FRAMES);
    if (pl->walk_frame<0) pl->walk_frame+=WALK_FRAMES;
    pl->walking=true;
}
#endif

void player_tick(player_t *pl, const world_t *level, const input_t *in) {
    const float h = in->dt / PLAYER_SUBSTEPS;
    const float previous_pitch = pl->pitch, previous_yaw=pl->yaw, previous_elapsed=pl->dizzy_elapsed;
    pl->landing_impact = level->landing_impacts ? 0 : -1;
    // Strikes: a fresh press of punch or kick starts one unless one is active.
    const bool strike = (in->held & (ACT_PUNCH | ACT_KICK)) != 0;
    if (pl->attack_phase) {
        pl->attack_timer -= in->dt;
        bool phase_done = pl->attack_timer <= 0;
        float recovery = ATTACK_RECOVER;
#ifdef MR64_PLAYER_OPENING
        if (pl->attack_phase == 2 && pl->strike_pose == STRIKE_STOMP)
            phase_done = strike_recovery_frame(pl->attack_timer) >= STRIKE_LAST_FRAME;
        if (pl->attack_phase == 1 && pl->strike_pose == STRIKE_STOMP) {
            float elapsed = ATTACK_ACTIVE - pl->attack_timer;
            phase_done = elapsed >= STOMP_MAX_SECONDS ||
                (elapsed >= STOMP_EXTEND_SECONDS && (!(in->held & ACT_KICK) || pl->grounded));
            if (phase_done && h > 0) {
                // The switch consumes one substep. The remaining full
                // substeps advance the retraction in the same display tick.
                float available = fminf(in->dt-h, elapsed-STOMP_EXTEND_SECONDS);
                recovery -= floorf(available/h + .0001f)*h;
            }
        }
#endif
        if (phase_done) {
            pl->attack_phase = pl->attack_phase == 1 ? 2 : 0;
            pl->attack_timer = pl->attack_phase ? recovery : 0;
            if (!pl->attack_phase) pl->strike_pose = STRIKE_STRAIGHT;
        }
    }
    if (!strike) pl->attack_spent = false;
    else if (pl->dizzy_elapsed > 0) pl->attack_spent = true;
#ifdef MR64_PLAYER_OPENING
    // Retail tests the camera angle before applying this tick's glance input.
    const bool looking_down = pl->pitch < 0;
    const bool stomp = looking_down && !pl->grounded && PLAYER_LOCOMOTION(pl)==1 && (in->held & ACT_KICK);
    if (strike && looking_down && !stomp) pl->attack_spent = true;
#endif
    if (strike && pl->dizzy_elapsed == 0 && !pl->attack_spent && pl->attack_phase != 1) {
        pl->attack_phase = 1;
        pl->attack_timer = ATTACK_ACTIVE;
        pl->attack_kind = (in->held & ACT_KICK) ? ATTACK_KICK : ATTACK_PUNCH;
        pl->strike_pose = STRIKE_STRAIGHT;
        pl->attack_spent = true;
#ifdef MR64_PLAYER_OPENING
        // Retail samples turn input at press time, even during an airborne
        // kick or while Max is still rotating from a previous input.
        if (stomp) {
            pl->strike_pose = STRIKE_STOMP;
            pl->attack_timer -= in->dt-h;
        }
        else if (in->held & ACT_LEFT) pl->strike_pose = STRIKE_TURN_LEFT;
        else if (in->held & ACT_RIGHT) pl->strike_pose = STRIKE_TURN_RIGHT;
        else if (pl->attack_kind == ATTACK_KICK && !pl->grounded) pl->strike_pose = STRIKE_AIR_KICK;
#endif
        ++pl->attack_serial;
    }
    // Everything Max can touch this tick: his radius (and jump reach), how far
    // he can move at the speed cap, and a margin.
    const float speed = sqrtf(dot3(pl->v, pl->v)) + 10.0f * in->dt;   // plus what one tick can add
    tick_dt = in->dt > 0 ? in->dt : 1.0f;
    gather_tick(level, pl->room, pl->p, PLAYER_RADIUS * JUMP_REACH + speed * in->dt + 0.25f);
    // Bodies are posed once per tick (cheaper on the N64); their contacts
    // report the tick's displacement as surface velocity.
    const uint32_t tb = CLOCK();
    // The original updates objects in the rooms it drew last frame.
    if (level->bodies) bodies_step(level->bodies, in->dt, pl->seen, pl->seen_count);
    player_time_bodies += CLOCK() - tb;
    heading_t heading = {0};
    rope_sample_t attached;
    const bool horizontal=pl->rope>=0 && rope_sample(level,pl->rope,0,in->dt,&attached) && !(attached.flags&ROPE_VERTICAL);
    if (level->rope_sample && (pl->rope<0 || horizontal)) {
        if (pl->rope<0) pl->rope_cooldown=fmaxf(0,pl->rope_cooldown-in->dt);
        for (int s=0;s<PLAYER_SUBSTEPS;++s) {
            const float fraction=(float)(s+1)/PLAYER_SUBSTEPS;
            rope_sample_t sample;
            if (pl->rope>=0 && !rope_sample(level,pl->rope,fraction,in->dt,&sample)) rope_detach(pl,level);
            if (pl->rope>=0) {
                horizontal_rope_step(pl,level,in,&sample,h);
                if (level->zone_damage) pl->health-=level->zone_damage(level->zone_damage_ctx,pl->p,h)*h;
            }
            else {
                substep(pl,level,in,h,&heading,s);
                horizontal_rope_catch(pl,level,fraction,in->dt);
            }
        }
        if (pl->rope<0) rope_catch(pl,level,0);
    } else if (pl->rope >= 0) {
        rope_tick(pl, level, in);
        if (level->zone_damage) pl->health-=level->zone_damage(level->zone_damage_ctx,pl->p,in->dt)*in->dt;
    } else {
        for (int s = 0; s < PLAYER_SUBSTEPS; ++s) {
            substep(pl, level, in, h, &heading, s);
        }
        if (level->rope_count) rope_catch(pl, level, in->dt);
    }
#ifdef MR64_PLAYER_OPENING
    if (pl->grounded || pl->water_mode || pl->rope >= 0 ||
        (pl->attack_phase && pl->attack_kind == ATTACK_KICK))
        pl->jump_pose_seconds = 0;
    update_walk_pose(pl,in);
#endif
    if (pl->landing_impact > 10) pl->health -= .01f * pl->landing_impact;
    // Native oxygen exhaustion charges one full tick of health loss when
    // that tick ends without air, including the first tick that empties it.
    if (level->swim[SWIM_TURN_MAX]>0) {
        if (pl->water_mode==2) {
            pl->air=fmaxf(0,pl->air-in->dt/level->swim[SWIM_BREATH]);
            if (pl->air<=0) pl->health-=in->dt*level->swim[SWIM_DROWN_RATE];
        } else pl->air=1;
    }
    // Ordinary PageUp/PageDown (N64 C-Up/C-Down) override the automatic
    // falling view. Native samples move the view once per tick at
    // pi radians/second, clamp at +/-pi/2 and prefer Up when both are held.
    // A rope has no free-motion substeps to recenter its released glance.
    if (pl->rope>=0) { pl->spawn_fall_view=pl->fall_view=false; pl->dizzy_elapsed=0; }
    const uint16_t glance = in->held & (ACT_GLANCE_UP | ACT_GLANCE_DOWN);
    if (pl->dizzy_elapsed > 0) {
        const float phase = (float)M_PI * pl->dizzy_elapsed;
        pl->pitch = -((float)M_PI / 16) * sinf(phase / 3) * cosf(phase);
    } else if ((glance && pl->water_mode != 2) || pl->rope >= 0) {
        const float target = glance & ACT_GLANCE_UP ? (float)M_PI / 2 :
                             glance & ACT_GLANCE_DOWN ? -(float)M_PI / 2 : 0;
        const float step = PITCH_RATE * in->dt;
        pl->pitch = target < previous_pitch ? fmaxf(target, previous_pitch - step) :
                                             fminf(target, previous_pitch + step);
    }
    player_recovery_view_step(pl,previous_elapsed,previous_yaw,previous_pitch,in->dt);
    player_look(pl, level);
}
