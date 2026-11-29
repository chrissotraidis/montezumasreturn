// Object bodies shared by the N64 engine and the host simulator: placed
// instances (objects.bin v5), their scripted paths, and collision against
// their models. Plain C, no libdragon.
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "world.h"

enum { PATH_NONE, PATH_ROCKING, PATH_UNIFORM, PATH_LINEAR_SIN, PATH_BOUNCE, PATH_LINEAR, PATH_OFFSET, PATH_CONVEYOR, PATH_OFFSET_ROTATION, PATH_SINE_SINE, PATH_SINE_ROTATION };
enum { PATH_ON = 1, PATH_END_STOP = 2, PATH_LOOP = 4, PATH_ROTATE = 8, PATH_BACKWARD = 16, PATH_ORIENT_ALONG_LENGTH = 32 };

typedef struct {
    uint32_t kind, flags;
    union {
        struct {
            float amplitude, omega, theta0, center;
            float axis[3];
            float range_low, range_high;
            float position[3];
            float velocity;
            uint32_t pad;
        };
        struct {
            float rotate_radius, move_radius, start, speed;
            float axis[3], a[3], b[3];
            uint32_t pad;
        } conveyor;
        struct {
            float amplitude, omega, theta0, unused;
            float axis[3], child_amplitude, child_omega;
            // Shares position[0], the initial value of the second saved clock.
            float child_theta0, child_axis[3];
            uint32_t pad;
        } paired;
    };
} path_level_t;

typedef struct {
    char name[8];
    uint16_t node_count, pad;
    uint32_t nodes;          // first object_node_t
    uint32_t tris;           // first level_tri_t, model space
    uint32_t tri_count;
} object_model_t;

typedef struct {
    int16_t parent;
    uint16_t batch_count;
    uint8_t collide, depth, pad[2]; // original part depth; 255 for wrapper frames
    float rotation[9], translation[3], scale;
    uint32_t batches;
} object_node_t;

typedef struct {
    int16_t model, room;
    uint32_t flags;          // collision; bits 2..7 = attachment node + 1; high half = parent + 1
    float position[3], rotation[3], scale[3];
    uint32_t path_count;
    path_level_t path[3];    // parent first
    float body_basis[9], body_offset[3]; // authored BODY_ROTATION / BODY_OFFSET
} object_instance_t;

// BODY_COLLIDE true in the object's script; BODY_SPHERE_COLLIDE: a sphere
// whose radius in hundredths is flags >> 8 & 0xff.
enum { OBJECT_COLLIDE = 1, OBJECT_SPHERE = 2 };
// flags >> 16: parent instance + 1 for sub-objects placed in a parent's frame.

typedef struct {
    float r[9], t[3];        // world = r * model + t (r includes scale)
} xform_t;

typedef struct body_s {
    const object_instance_t *inst;
    const struct body_s *parent;   // sub-objects: posed in the parent's frame
    bool moving;             // has a path or a moving parent
    bool path_moving, driven, pose_active; // clocks; actor/animation driver; current driver visibility
    bool before_current;     // derived: previous frame already equals now
    uint64_t also;           // ADDITIONAL_ACTIVE_ROOMS: rooms whose view also runs it
    const level_tri_t *tris;
    uint32_t tri_count;
    float radius;            // model-space bounding radius times the largest scale
    float scale;             // largest instance scale
    float sphere;            // collision sphere radius, or 0
    float damage;            // BODY_SPHERE_COLLIDE_SURFACE's SAT penalty per second
    bool awake;              // woken by a message: runs even when its room is not seen
    bool enabled;            // disabled bodies neither collide nor draw
    bool on[3];              // per path level, from PATH ON or messages
    int8_t dir[3];           // +1 forward, -1 backward
    float theta[3], linear[3];
    xform_t place;           // placement without the path (fixed)
    xform_t now, before;
    // Derived collision frames are constant within the shared pose epoch.
    xform_t query_now,query_before;
    uint32_t query_epoch,query_requests,query_builds,query_candidates;
    bool query_cached,query_list_valid;
    uint32_t *query_indices,query_count,query_rebuilds;
    float query_center[3],query_reach;
} body_t;

struct bodies_s {
    body_t *list;
    int count;
    const uint8_t *data;
    int model_count;
    const object_model_t *models;
    float **model_boxes; // lazy local triangle bounds, released with a model payload
    const object_node_t **nodes;
    void *payload_ctx;
    const level_tri_t *(*triangles)(void *ctx,int model);
    int *moving, moving_count;        // bodies with paths
    int *by_room, *room_first;        // colliding bodies grouped by room
    int room_count;
    void *pose_ctx;
    void (*root_pose)(void *ctx, int instance, xform_t *pose);
    bool (*node_pose)(void *ctx, int instance, int node, xform_t *pose);
    uint32_t pose_epoch;
};
typedef struct bodies_s bodies_t;

// data: an objects.bin in host byte order.
bool bodies_init(bodies_t *bodies, const uint8_t *data, int size, int room_count);
bool bodies_init_stream(bodies_t *bodies,const uint8_t *header,int size,int room_count,
                        const uint8_t *masks,const object_node_t **nodes,void *ctx,
                        const level_tri_t *(*triangles)(void *,int));
static inline const object_node_t *bodies_nodes(const bodies_t *b,int model) {
    return b->nodes ? b->nodes[model] : (const object_node_t *)(b->data+b->models[model].nodes);
}
// Puts every body back at its start (clocks stopped, rest pose).
void bodies_reset(bodies_t *bodies);
// Rebuild derived transforms after validated progress has been restored.
void bodies_refresh(bodies_t *bodies);
// Refresh moving/animated frames without advancing paths or discarding the
// previous tick's surface pose. Used after actor and animation updates.
void bodies_sync(bodies_t *bodies);
// Body geometry can be offset/rotated within the object's physical frame.
xform_t bodies_model_frame(const body_t *body, const xform_t *object_frame);
// Advances the paths of bodies in the rooms Max saw last tick (the original
// only updates objects it draws) and of awake bodies.
void bodies_step(bodies_t *bodies, float dt, const int *rooms, int room_count);
typedef void (*body_touch_fn)(void *ctx, const float n[3], float distance, const float velocity[3]);
// Ordered collider candidates for one fixed pose. Queries outside this region use the full room lists.
enum { BODY_REGION_CAPACITY=48 };
typedef struct {
    int indices[BODY_REGION_CAPACITY],count;
    float center[3],extent;
    uint32_t epoch;
} body_region_t;
void bodies_gather_near(const bodies_t *bs,const int *rooms,int room_count,const float p[3],
                        float extent,body_region_t *region);
bool bodies_query_region(const bodies_t *bs,const body_region_t *region,const float p[3],float reach,
                         body_touch_fn touch,void *ctx);
// Reports every body triangle within reach of p, with the surface velocity there.
// Only bodies placed in the given rooms are tested.
void bodies_query(const bodies_t *bodies, const int *rooms, int room_count, const float p[3],
                  float reach, body_touch_fn touch, void *ctx);
// A physical owner ignores its own collider and all attached descendants.
// Other callers (including Max) still collide with those bodies normally.
void bodies_query_excluding(const bodies_t *bodies, const int *rooms, int room_count,
                            const float p[3], float reach, int owner,
                            body_touch_fn touch, void *ctx);
bool bodies_support(const bodies_t *bodies,const int *rooms,int room_count,
                    const float from[3],const float to[3]);

void bodies_query_stats(const bodies_t *bodies,uint32_t *requests,uint32_t *builds);

void bodies_drop_model_boxes(bodies_t *bodies,int model);
