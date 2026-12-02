#include "camera.h"
#include "view_axes.h"

bool camera_mirror = false;   // the native frames confirm no mirror (N2 evidence)

static void camera_forward(const camera_t *c,float forward[3]) {
    // Same heading as Max's walking direction (player.c). Straight up or down
    // has no defined screen "up", so keep the pitch just inside +-90 degrees.
    const float pitch = fmaxf(-1.5697f, fminf(1.5697f, c->pitch));
    forward[0]=sinf(c->yaw)*cosf(pitch);
    forward[1]=sinf(pitch);
    forward[2]=-cosf(c->yaw)*cosf(pitch);
}

void camera_apply(T3DViewport *viewport,const camera_t *c,float forward[3]) {
    float temporary[3];
    if (!forward) forward=temporary;
    camera_forward(c,forward);
    // Keep cached geometry's culling flags valid when the diagnostic mirror
    // changes handedness. The following RDPQ scene setup reloads the ucode
    // before any vertices, as required by Tiny3D's cull-invert API.
    t3d_state_set_cull_invert(camera_mirror);
    const float m = camera_mirror ? -1.0f : 1.0f;
    const float units = RENDER_UNITS_PER_WORLD_UNIT;
    T3DVec3 eye = {{units * m * c->x, units * c->y, units * c->z}};
    T3DVec3 target = {{units * m * (c->x + forward[0]), units * (c->y + forward[1]), units * (c->z + forward[2])}};
    t3d_viewport_set_projection(viewport, T3D_DEG_TO_RAD(CAMERA_VFOV_DEG), 0.1f * units, 1000.0f * units);
    T3DVec3 up={{0,1,0}};
    if (c->roll!=0) {
        const float pitch=fmaxf(-1.5697f,fminf(1.5697f,c->pitch));
        float right[3];
        view_screen_axes(sinf(c->yaw),cosf(c->yaw),sinf(pitch),cosf(pitch),c->roll,right,up.v);
        up.v[0]*=m;
    }
    t3d_viewport_look_at(viewport, &eye, &target, &up);
}
