#pragma once
#include "world.h"

// The authored velocity is a target. The field applies full drag along
// its axis and one quarter of that drag perpendicular to the axis.
static inline void velocity_field_add(float result[3], const level_zone_t *zone,
                                      const float velocity[3], float scale) {
    const float *direction = zone->direction;
    const float squared = direction[0]*direction[0] + direction[1]*direction[1] + direction[2]*direction[2];
    if (squared <= 1e-12f) return;
    float delta[3];
    for (int i = 0; i < 3; ++i) delta[i] = direction[i] - velocity[i];
    const float projection = (delta[0]*direction[0] + delta[1]*direction[1] + delta[2]*direction[2]) / squared;
    for (int i = 0; i < 3; ++i)
        result[i] += zone->drag * scale * (.25f * delta[i] + .75f * projection * direction[i]);
}
