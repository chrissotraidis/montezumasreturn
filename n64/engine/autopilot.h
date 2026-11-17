// Test driver for N2: steers Max toward a recorded path with controller
// actions only. The world still decides where he can go.
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "input.h"
#include "player.h"

typedef struct {
    const float *points;     // x y z per waypoint
    uint32_t count, next;
} route_t;

// data: "MR64WP01", u32 count, f32 xyz... in host byte order after the header.
bool route_init(route_t *route, const uint8_t *data, int size);
void autopilot(route_t *route, const player_t *pl, input_t *in);
