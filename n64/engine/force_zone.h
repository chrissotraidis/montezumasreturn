#ifndef MR64_FORCE_ZONE_H
#define MR64_FORCE_ZONE_H
#include "world.h"
#include <math.h>

// Native boundary probes distinguish the adjacent floats around squared
// radius 0.1. The inner region contributes no force rather than a singularity.
static inline float force_radial_scale(float radius2,float magnitude,bool falloff) {
    if (radius2<.1f) return 0;
    return magnitude/(falloff ? radius2 : sqrtf(radius2));
}

// These fields are sparse in the observed routes. Keep their calculation out
// of the established directional-force hot path and its instruction footprint.
static __attribute__((cold,noinline)) void force_radial_zone(const level_zone_t *zone,const float position[3],
                              float mass,float result[3]) {
    for (int k=0;k<3;++k) result[k]=0;
    for (int k=0;k<3;++k)
        if (position[k]<zone->min[k] || position[k]>zone->max[k]) return;
    if (zone->effect==ZONE_AXIS_RADIAL_ACCELERATION || zone->effect==ZONE_AXIS_RADIAL_FALLOFF) {
        // The admitted authored profile has a vertical unit axis. The packed
        // origin identifies that axis; its vertical coordinate is immaterial.
        const float x=position[0]-zone->origin[0],z=position[2]-zone->origin[2];
        const float scale=force_radial_scale(x*x+z*z,zone->drag,
                                            zone->effect==ZONE_AXIS_RADIAL_FALLOFF);
        result[0]=(x*scale)*mass;result[2]=(z*scale)*mass;
    }
}
#endif
