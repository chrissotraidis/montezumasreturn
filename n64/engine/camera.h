// First-person camera. Max looks and walks along (sin yaw, 0, -cos yaw);
// turning right raises yaw. Checked against native frames of the opening.
//
#pragma once
#include <t3d/t3d.h>

typedef struct {
    float x, y, z, yaw, pitch, roll;
} camera_t;

// 90 degrees horizontal at 4:3, like ScenePreview and the original view.
#define CAMERA_VFOV_DEG 73.74f

// Keep the packed-mesh unscale matrices away from Tiny3D's s16.16 precision
// floor. Apply this only at the GPU boundary, to models, view and clip range
// together: gameplay positions and the view distances stay in world units.
#define RENDER_UNITS_PER_WORLD_UNIT 16.0f

// Draw the world mirrored in X. Off for the game; kept as a diagnostic switch
// because ScenePreview uses the mirrored convention.
extern bool camera_mirror;

// Optionally return the same pitch-clamped world direction used by the view.
// Cull callers must use this output rather than an independent heading.
void camera_apply(T3DViewport *viewport,const camera_t *camera,float forward[3]);
