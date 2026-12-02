// Scripted triggers shared by the N64 engine and the host simulator: zones,
// counters and their delayed actions (events.bin from n64/tools/mr64events.py).
// Plain C.
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "bodies.h"
#include "throw_queue.h"

enum { EV_ZONE = 1, EV_COUNTER = 2, EV_TOUCH = 3, EV_BODY = 4, EV_DAMAGE = 6, EV_WATER = 9, EV_SUBMERGED = 10, EV_BUMPER = 11, EV_FORCE = 12, EV_FORCE_GATE = 13, EV_DAMAGEABLE_ACTOR = 14 };
enum { EV_ENTER, EV_EXIT, EV_TRIGGER, EV_ACTIONS, EV_DEATH, EV_PREDEATH, EV_LISTS };
enum { EV_ENABLED = 1, EV_HAS_ZONE = 2, EV_DAMAGE_PLAYER = 4, EV_TEMPLATE = 8 };
enum { EV_INVENTORY = 16, EV_NAMED_ACTIVATORS = 32, EV_ALSO_PLAYER = 64 }; // action-zone flag; water kinds use their own bits
enum { EV_WATER_UNDER = 16, EV_WATER_SURFACE = 32, EV_WATER_BUOYANCY = 64, EV_WATER_PLAYER = 128 };

typedef struct {
    uint32_t id;
    int16_t room;
    uint8_t kind, flags;
    int16_t parent, instance;     // parent event object, body instance (or -1)
    float pos[3];                 // world, or parent-local for subobjects
    float box[6];                 // zone corners relative to pos
    int32_t counter;
    uint16_t lists[EV_LISTS][2];  // first action, count
    union {
        float damage;             // HEALTH_PENALTY per second in damage zones
        uint32_t activator_range; // named zone activators in targets (first:count)
    };
} event_object_t;

typedef struct {
    float delay;
    int32_t condition;            // counter value that fires it, or -1
    uint8_t kind, message_count, pad[2];
    float value;
    uint16_t first_target, target_count;
    uint8_t messages[4][2];       // target kind, contents
} event_action_t;

typedef struct {
    uint16_t action;
    float wait;
} event_pending_t;

typedef struct { uint16_t event,item; } event_inventory_pickup_t;
typedef struct { uint16_t event,item,required,consume; } event_inventory_gate_t;
#define EVENTS_PENDING 64
enum { FORCE_FALLOFF=1, FORCE_GATE=2, FORCE_ADDITIONAL_ROOM=3 };
typedef struct {
    uint16_t event,flags;
    union {
        struct { float origin[3],magnitude; };
        struct { uint16_t room,zone;uint32_t reserved[3]; } gate;
    };
} event_force_t;
typedef struct { uint16_t action,slot;float fraction,period; } event_light_message_t;
typedef struct {
    uint16_t clip, frame, first_action, count;
    float fps;
} event_throw_action_t;
typedef struct {
    uint16_t object;
    throw_queue_t queue;
    event_throw_action_t actions[3];
} event_throw_controller_t;
typedef enum { EV_LINEAGE_RESERVE, EV_LINEAGE_BIRTH, EV_LINEAGE_RETIRE } event_lineage_step_t;
typedef struct {
    uint16_t event, mode;
    float value, min[3], max[3], local[3][3], velocity[3];
    uint32_t epoch;
    bool cached;
    level_tri_t triangle;
} event_bumper_t;

typedef struct {
    const event_object_t *objects;
    const event_action_t *actions;
    const uint16_t *targets;
    int object_count, action_count;
    int target_count;
    bodies_t *bodies;
    bool *enabled, *inside;
    int32_t *counter;
    event_pending_t pending[EVENTS_PENDING];
    int pending_count;
    event_throw_controller_t *throw_controllers;
    unsigned throw_controller_count;
    int points;
    uint32_t boss_save_serial;     // Changes only when the authored action fires.
    bool checkpoint;              // GAME BOSS_SAVE reached (the campaign boss checkpoint)
    bool complete;                // bare TYPE GAME action: level complete
    void (*wake)(void *ctx, int object);   // controller WAKE_UP messages, by event object
    void *wake_ctx;
    void (*die)(void *ctx,int object);
    void *die_ctx;
    void (*factory_message)(void *ctx,int object,int message);
    void *factory_ctx;
    event_light_message_t *light_messages;
    unsigned light_message_count;
    bool (*light_message)(void *ctx,unsigned event,float fraction,float period);
    bool (*light_tree)(void *ctx,int root,event_lineage_step_t step);
    void *light_ctx;
    bool light_failed;           // sticky dispatch/configuration error until reset
    uint32_t fired;               // actions run (diagnostic)
    int *damage_objects, damage_count;
    int *water_objects, water_count;
    int water_room, water_first, water_end; // authored range for the most recent player room
    event_bumper_t *bumpers;
    int bumper_count;
    void (*bumper_sound)(int bumper, uint32_t serial, const float position[3]);
    struct force_sphere_s *force_spheres;
    int force_sphere_count;
    event_force_t *forces;
    int force_count;
    float bumper_threshold;
    // Derived broadphase only: candidates retain authored processing order.
    uint16_t *bumper_candidates;
    int bumper_candidates_count;
    float bumper_query_center[3],bumper_query_reach;
    uint32_t bumper_query_epoch;
    bool bumper_query_valid;
    int inventory_items,inventory_pickups,inventory_gates;
    uint32_t *inventory_names,*inventory_counts;
    event_inventory_pickup_t *inventory_pickup;
    event_inventory_gate_t *inventory_gate;
    uint32_t damage_samples;      // diagnostic; not persistent progress
    float damage_integral;
} events_t;

bool events_throw_actions(events_t *events, const uint8_t *data, int size, unsigned clips);
event_throw_controller_t *events_throw_controller(events_t *events, int object);
bool events_throw_release(events_t *events, event_throw_controller_t *controller);
bool events_forces(events_t *events,const uint8_t *data,int size);
// Optional parameter table for new light SET/FADE messages, big-endian. Complete
// coverage is required; malformed/rebound tables fail without changing state.
bool events_light_messages(events_t *events,const uint8_t *data,int size);

// data: events.bin in host byte order.
bool events_init(events_t *events, const uint8_t *data, int size, bodies_t *bodies);
// TRIANGLE bumper records, big-endian; NULL is valid only without bumpers.
bool events_bumpers(events_t *events,const uint8_t *data,int size);
bool events_inventory(events_t *events,const uint8_t *data,int size);
void events_inventory_collect(events_t *events,int event);
void events_reset(events_t *events);
void events_tree(events_t *events,int root,bool reset);
void events_bind_world(events_t *events, world_t *world);
// Oriented damage volumes sample the player's point at each physics substep.
float events_actor_damage(const events_t *events,int receiver,const float p[3]);
float events_damage_rate(void *events, const float p[3], float dt);
// Zone entries and exits for Max at p, then due actions.
void events_tick(events_t *events, float dt, const float p[3]);
// Runs or schedules one of an object's action lists (EV_DEATH when an actor
// dies) and disables it if asked.
bool events_queue_action(events_t *events, int index);
void events_fire(events_t *events, int object, int list, bool disable);
// Current centre, including the body's path and parent frame.
void events_position(const events_t *events, int object, float out[3]);
