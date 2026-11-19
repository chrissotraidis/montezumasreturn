// Bounded gameplay lineages compiled from the player's scripts.
#pragma once
#include "poses.h"

typedef struct {
    uint16_t event, actor;
    float position[3], velocity[3], rotation[3], angular[3];
    bool pending;
} factory_t;
typedef struct {
    factory_t *list;
    int count;
    world_t *world;
    events_t *events;
    actors_t *actors;
    animations_t *animations;
    uint32_t produced, rejected;
    bool overflow;
} factories_t;
// Input remains big-endian on both platforms.
bool factories_init(factories_t *f,const uint8_t *data,int size,world_t *world,
                    events_t *events,actors_t *actors,animations_t *animations);
// Drain after actor removal and pose sync, before any checkpoint/save.
bool factories_tick(factories_t *f);
