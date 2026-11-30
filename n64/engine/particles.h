// Finite script-produced movable bodies. Fixed pool; no per-birth allocation.
#pragma once
#include "actors.h"
#include "bodies.h"
#include "lights.h"

typedef struct {
    uint16_t event, prototype, room, maximum;
    float period, delay, lifetime;
    uint32_t chance;
    float position[3], velocity[3], rotation[3], angular[3], low[3], high[3];
    actor_def_t physical;
    uint32_t flags;
    uint16_t sound_event,light_event;
    float sound_delay,light_intensity,sound_position[3],light_position[3];
    light_keys_t light_keys; // bound before the first live product
} particle_emitter_def_t;
enum { PARTICLE_CONTINUOUS=1, PARTICLE_SPRITE=2, PARTICLE_BUBBLE=4 };
typedef struct {
    float timer;
    uint32_t random, produced;
} particle_emitter_t;
typedef struct { float elapsed;bool active,pending; } particle_sound_t;
enum { PARTICLE_SOUND_UPDATE,PARTICLE_SOUND_PLAY,PARTICLE_SOUND_STOP };
typedef bool (*particle_sound_hook_t)(void *ctx,int command,int slot,int event,
                                      const float position[3],const player_t *player);
typedef struct { float clock,color[3],position[3];bool active; } particle_light_t;
typedef struct {
    actor_t body;
    float remaining, scale[3];
    uint16_t emitter;
    particle_sound_t sound;
    particle_light_t light;
} particle_t;
typedef struct particles_s {
    particle_emitter_def_t *defs;
    particle_emitter_t *emitters;
    particle_t *list;
    scene_empty_region_t *query_cache; // optional transient cache; never serialized
    int query_capacity;
    int count, capacity, active, peak;
    int extent; // derived: one past the last occupied slot, zero after clear/load
    uint32_t births, expired, rejected;
    float max_tick;
    world_t *world;
    events_t *events;
    bool continuous,lighting;
    light_order_t *light_order;
    unsigned light_base; // reserved range [base, base+capacity) in the scene order
    particle_sound_hook_t sound_hook;
    void *sound_ctx;
} particles_t;
// Integrate one substep of the authored upward/planar-warble bubble profile.
void particles_bubble_step(actor_t *body, particle_emitter_t *emitter, const world_t *world,
                           float dt, scene_empty_region_t *cache);
bool particles_init(particles_t *p,const uint8_t *data,int size,world_t *world,events_t *events);
void particles_reset(particles_t *p);
void particles_bind_sound(particles_t *p,particle_sound_hook_t hook,void *ctx);
// Bind an authored color controller while the pool is empty. A configured
// light without a valid controller prevents ticking before any state changes.
bool particles_bind_light(particles_t *p,int emitter,const light_keys_t *keys);
// MR64PL01 authored controllers: validates the complete event mapping and all
// records before binding any emitter. No per-frame allocation or scene admission.
bool particles_bind_light_table(particles_t *p,const uint8_t *data,int size);
// Share ordering with static scene lights. Reserves one stable ID per pool slot;
// binding requires an empty pool and an unused range in a valid scene order.
bool particles_bind_light_order(particles_t *p,light_order_t *order,unsigned base);
// Uses the preceding physical parent pose. Hidden lights freeze clock/color/
// position; births start white and inactive until their first product update.
bool particles_light_step(particle_t *particle,const particle_emitter_def_t *definition,float dt,bool active);
// Resolve an active pooled light before room/intensity filtering; zero intensity
// is valid and must retain its shared activation-order membership.
bool particles_light_candidate(const particles_t *p,int slot,light_candidate_t *candidate);
// Default affected-room rule: the light's authored home room only. This query
// does not choose the scene's ordering or silently truncate an eight-light list.
bool particles_light_point(const particles_t *p,int slot,int room,light_point_t *point);
// Returns true once a request matures and while an active source is ready.
bool particles_sound_clock(particle_sound_t *sound,float delay,float dt,bool active);
void particles_clear(particles_t *p);
bool particles_tick(particles_t *p,const player_t *player,float dt);
// Camera-facing sprite mode: uniform scale, no physical Euler spin. The
// forward vector is the same pitch-clamped world direction used by the view.
typedef struct {
    float rotation[9];
    bool valid;
} sprite_axes_t;
void sprite_set_axes(sprite_axes_t *axes,const float forward[3]);
bool sprite_frame_with_axes(const float position[3],float scale,const sprite_axes_t *axes,xform_t *frame);
bool particles_sprite_frame_with_axes(const particle_t *particle,const sprite_axes_t *axes,xform_t *frame);
bool sprite_frame(const float position[3],float scale,const float forward[3],xform_t *frame);
bool particles_sprite_frame(const particle_t *particle,const float forward[3],xform_t *frame);
// Optional deterministic diagnostics; the callback writes a formatted line.
void particles_trace(const particles_t *p,uint32_t tick,void (*write)(const char *,...));
