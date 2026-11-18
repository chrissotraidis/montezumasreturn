// Periodic attempts with authored 1-in-N probability; independent of audio I/O.
#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef struct {
    float remaining;
    uint32_t random, attempts, products;
} factory_clock_t;
void factory_clock_reset(factory_clock_t *clock,float delay,uint32_t seed);
uint32_t factory_clock_tick(factory_clock_t *clock,float period,uint32_t chance,float dt,bool active);
