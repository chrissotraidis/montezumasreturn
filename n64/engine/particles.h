// Finite script-produced movable bodies. Fixed pool; no per-birth allocation.
#pragma once
#include "actors.h"
#include "bodies.h"

typedef struct {
    uint16_t event, prototype, room, maximum;
    float period, delay, lifetime;
    uint32_t chance;
    float position[3], velocity[3], rotation[3], angular[3], low[3], high[3];
    actor_def_t physical;
} particle_emitter_def_t;
typedef struct {
    float timer;
    uint32_t random, produced;
} particle_emitter_t;
typedef struct {
    actor_t body;
    float remaining, scale[3];
    uint16_t emitter;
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
} particles_t;
bool particles_init(particles_t *p,const uint8_t *data,int size,world_t *world,events_t *events);
void particles_reset(particles_t *p);
void particles_clear(particles_t *p);
bool particles_tick(particles_t *p,const player_t *player,float dt);
// Optional deterministic diagnostics; the callback writes a formatted line.
void particles_trace(const particles_t *p,uint32_t tick,void (*write)(const char *,...));
