// Level data shared by the N64 engine and the host simulator: room records,
// collision triangles and room location. Plain C, no libdragon.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#define LEVEL_NO_TEXTURE 0xFFFF

typedef struct {
    char name[8];
    uint16_t width, height;
} level_texture_t;

typedef struct {
    char name[8];
    float translation[3];
    int16_t links[6];        // north, south, east, west, up, down; -1 for none
    float min[3], max[3];    // world bounds
    float camera[6];         // editor camera x y z yaw pitch, valid flag
    float scale;             // vertex units per room-local unit
    uint16_t batch_count;
    uint8_t reserved, authored_contacts;
    uint32_t offset;         // first draw batch, from the start of the file
    uint32_t collision;      // first level_tri_t, from the start of the file
    uint32_t collision_count;
    uint32_t zones;          // first level_zone_t, from the start of the file
    uint32_t zone_count;
} level_room_t;

typedef struct {
    float v[3][3];           // world-space corners
    float n[3], d;           // plane: dot(n, p) = d
    uint16_t texture, flags;   // flags below
} level_tri_t;

enum { TRI_DRUM = 1, TRI_AUTHORED_PLANE = 0x4000 };   // DRUM's drum skins: they bounce Max (N64_PHYSICS, "Drums")

// Directional FORCE.OAT zones act inside a world-space box. For velocity
// fields, direction is the target velocity and drag is the response rate.
enum { ZONE_VELOCITY = 0, ZONE_ACCELERATION = 1 };
typedef struct {
    float min[3], max[3];
    float direction[3];
    float drag;
    uint32_t effect;
} level_zone_t;

// A rope Max can climb (actors.bin), world-space ends a (bottom) and b.
typedef struct {
    int16_t room;
    uint16_t pad;
    float a[3], b[3];
    float capture, orbit;   // ROPE_CAPTURE_RADIUS, ROPE_ORBIT_RADIUS
} level_rope_t;

enum { ROPE_VERTICAL=1, ROPE_NO_GRAVITY=2 };
enum { ROPE_CATCH_VERTICAL=1, ROPE_CATCH_HORIZONTAL=2 };
typedef struct {
    level_rope_t line;
    float velocity[3];
    float across_damping,along_damping;
    unsigned flags;
} rope_sample_t;

typedef struct level_s level_t;
struct bodies_s;
struct particles_s;
struct scene_lights_s;
enum { SWIM_BAND, SWIM_DRAG, SWIM_IMPULSE, SWIM_STRONG_IMPULSE, SWIM_BOOST,
       SWIM_PERIOD, SWIM_SURFACE_IMPULSE, SWIM_TURN, SWIM_PITCH_LIMIT,
       SWIM_BREATH, SWIM_REFILL, SWIM_BUOYANCY, SWIM_BUOYANCY_TOP,
       SWIM_TURN_MAX, SWIM_SURFACE_TILT, SWIM_PARAMS };
// SW03 uses the former refill slot for observed drowning health loss per second.
enum { SWIM_DROWN_RATE=SWIM_REFILL };
typedef struct { float gravity, drag; uint8_t mode; } water_sample_t;

typedef struct {
    uint8_t *data;
    void *room_ctx;
    void (*resident_room)(void *ctx,int room);
    const uint8_t *(*room_payload)(void *ctx,int room);
    int room_count, texture_count;
    const level_texture_t *textures;
    const level_room_t *rooms;
    struct particles_s *particles;
    struct bodies_s *bodies;   // placed objects, or NULL
    struct world_grid_s *grids;   // per room collision grid (world_build_grids)
    uint32_t *stamps;          // per room-triangle query stamp
    uint32_t stamp;
    uint64_t collision_epoch; // transient; changes when collision grids are replaced
    const uint8_t *portals;    // portals.bin (host byte order), or NULL: shared faces
    uint64_t unwindowed_rooms; // rooms with a render link lacking both a portal and a shared face
    const level_rope_t *ropes; // from actors.bin
    int rope_count;
    const uint8_t *rope_kinds; // Possible catches from each room, including its immediate links.
    void *rope_ctx;
    bool (*rope_sample)(void *ctx,int rope,float fraction,float dt,rope_sample_t *sample);
    void (*rope_transition)(void *ctx,int rope,bool attached);
    const uint8_t *frictionless; // optional bitmap of room textures with zero kinetic friction
    const float *surface_friction; // optional static/kinetic pairs, indexed by texture
    bool landing_impacts;        // stage supplies signed landing materials
    float *surface_damage;     // SAT/TSM rates, indexed by texture; NULL before campaign_init
    float (*zone_damage)(void *ctx, const float p[3], float dt);
    void *zone_damage_ctx;
    bool (*water_at)(void *ctx,const float p[3],float band,float *surface);
    void *water_ctx;
    void (*water_sample)(void *ctx,int room,const float p[3],const float params[SWIM_PARAMS],water_sample_t *sample);
    void (*movable_bumper_at)(void *ctx,const float p[3],float v[3],float radius,float dt,int owner);
    void (*bumper_at)(void *ctx,const float p[3],float v[3],float radius,float dt);
    void *bumper_ctx;
    void (*zone_acceleration)(void *ctx,const float p[3],float acceleration[3]);
    void *zone_acceleration_ctx;
    bool (*zone_enabled)(void *ctx,int room,unsigned zone);
    void *zone_enabled_ctx;
    float (*zone_weight)(void *ctx,int room,unsigned zone,const float position[3]);
    float swim[SWIM_PARAMS];
    struct scene_lights_s *scene_lights; // optional authored lights; included in progress snapshots
    bool authored_contacts;    // use prior contacts when integrating this stage
    bool room_lighting;        // LV05 vertex material IDs; renderer must bind a dictionary
} world_t;

// Conservative static-geometry test over a point box and maximum query radius.
// Moving bodies are excluded. Room bounds/links remain immutable until world_init;
// discard a room's grid before replacing its triangle payload.
bool world_region_empty(world_t *world,int room,const float lo[3],const float hi[3],float reach);

// Transient metadata while the single-threaded collision query calls touch.
extern uint16_t world_contact_texture;
extern float world_contact_damage;

_Static_assert(sizeof(level_room_t) == 108, "room record layout");
_Static_assert(sizeof(level_tri_t) == 56, "collision triangle layout");
_Static_assert(sizeof(level_zone_t) == 44, "force zone layout");

// Points the world at a loaded MR64LV04 file (already in host byte order).
bool world_init(world_t *world, uint8_t *data, int size);
int world_find_room(const world_t *world, const char *name);
static inline const level_tri_t *world_tris(const world_t *world, int room) {
    const level_room_t *r=&world->rooms[room];
    return (const level_tri_t *)(world->room_payload ?
        world->room_payload(world->room_ctx,room)+(r->collision-r->offset) : world->data+r->collision);
}
static inline const level_zone_t *world_zones(const world_t *world, int room) {
    const level_room_t *r=&world->rooms[room];
    return (const level_zone_t *)(world->room_payload ?
        world->room_payload(world->room_ctx,room)+(r->zones-r->offset) : world->data+r->zones);
}
// The room holding p: the current room if p is inside its bounds, else a
// linked room, else any ordinary room. Returns current if none contain p.
int world_locate(const world_t *world, int current, const float p[3]);
void world_closest_on_tri(const float p[3],const float a[3],const float b[3],const float c[3],float out[3]);
// Downward segment support, with up expressed in the triangle's coordinates.
bool world_tri_support(const level_tri_t *tri,const float from[3],const float to[3],const float up[3]);

// Rooms seen from an eye at (yaw, pitch) through the portals between linked
// rooms (the shared faces of their bounds), with the original 90 x 73.74
// degree view. The eye's room comes first. The original only updates the
// objects of rooms it sees (docs/N64_PHYSICS.md, "Room activity").
#define WORLD_MAX_VISIBLE 16
extern int world_vis_depth;   // portals followed from the eye room
extern float world_vis_far;   // portals beyond this depth are not seen
extern float world_vis_near;  // portals are clipped this far in front of the eye
int world_visible_rooms(const world_t *world, int eye_room, const float eye[3], float yaw, float pitch,
                        int *rooms, int max);
// Render traversal is independent of logical activation. The engine's residency
// mask supports at most 64 rooms; return -1 instead of silently dropping extras.
#define WORLD_MAX_RENDER_ROOMS 64
int world_render_rooms(const world_t *world,int eye_room,const float eye[3],float yaw,float pitch,float roll,
                       int *rooms,int max);
// Attaches a loaded portals.bin (MR64PO01, host byte order): per room and
// link side, the POR quad the original looks through.
bool world_set_portals(world_t *world, const uint8_t *data, int size);

// Builds an XZ grid of 2-unit cells per room listing the collision triangles
// that overlap each cell, so queries only test nearby triangles.
void world_build_grids(world_t *world);
void world_build_room_grid(world_t *world,int room);
void world_drop_room_grid(world_t *world,int room);
// Calls visit for each triangle of the room whose cells overlap the box
// [p - reach, p + reach] in X and Z, each triangle once per query.
typedef void (*world_tri_visit)(void *ctx, const level_tri_t *tri);
void world_room_tris_near(world_t *world, int room, const float p[3], float reach,
                          world_tri_visit visit, void *ctx);
