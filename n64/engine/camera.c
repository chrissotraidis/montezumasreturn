#include "camera.h"
#include <math.h>

bool camera_mirror = false;   // the native frames confirm no mirror (N2 evidence)

void camera_apply(T3DViewport *viewport, const camera_t *c) {
    // Same heading as Max's walking direction (player.c). Straight up or down
    // has no defined screen "up", so keep the pitch just inside +-90 degrees.
    const float pitch = fmaxf(-1.5697f, fminf(1.5697f, c->pitch));
    const float fx = sinf(c->yaw) * cosf(pitch), fy = sinf(pitch),
                fz = -cosf(c->yaw) * cosf(pitch);
    const float m = camera_mirror ? -1.0f : 1.0f;
    T3DVec3 eye = {{m * c->x, c->y, c->z}};
    T3DVec3 target = {{m * (c->x + fx), c->y + fy, c->z + fz}};
    t3d_viewport_set_projection(viewport, T3D_DEG_TO_RAD(CAMERA_VFOV_DEG), 0.1f, 1000.0f);
    t3d_viewport_look_at(viewport, &eye, &target, &(T3DVec3){{0, 1, 0}});
}
