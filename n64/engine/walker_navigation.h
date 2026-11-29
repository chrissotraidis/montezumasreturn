// Original AREA_PLANE grids used by scared land enemies in the absence of a guard target.
#ifndef MR64_WALKER_NAVIGATION_H
#define MR64_WALKER_NAVIGATION_H
#include <stdbool.h>
#include <stdint.h>

typedef struct {
    unsigned width,height,plane,cell_x,cell_z;
    float origin_x,origin_z,step_x,step_z,retreat_min,retreat_max;
    const uint8_t *cells;
} walker_area_t;

typedef struct {
    float target_x,target_z,last_range,remaining;
    uint32_t random;
    bool valid,retreat;
} walker_plan_t;
#endif
