#include "camera.h"
#include <math.h>

void camera_apply(T3DViewport *viewport, const camera_t *c) {
    const float fx = sinf(c->yaw) * cosf(c->pitch), fy = sinf(c->pitch),
                fz = cosf(c->yaw) * cosf(c->pitch);
    // Mirrored space: (x, y, z) -> (-x, y, z), in world units.
    T3DVec3 eye = {{-c->x, c->y, c->z}};
    T3DVec3 target = {{-c->x - fx, c->y + fy, c->z + fz}};
    t3d_viewport_set_projection(viewport, T3D_DEG_TO_RAD(CAMERA_VFOV_DEG), 0.1f, 1000.0f);
    t3d_viewport_look_at(viewport, &eye, &target, &(T3DVec3){{0, 1, 0}});
}
