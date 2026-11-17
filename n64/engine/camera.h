// First-person camera. Max looks and walks along (sin yaw, 0, -cos yaw);
// turning right raises yaw. Checked against native frames of the opening.
//
#pragma once
#include <t3d/t3d.h>

typedef struct {
    float x, y, z, yaw, pitch;
} camera_t;

// 90 degrees horizontal at 4:3, like ScenePreview and the original view.
#define CAMERA_VFOV_DEG 73.74f

// Draw the world mirrored in X. Off for the game; kept as a diagnostic switch
// because ScenePreview uses the mirrored convention.
extern bool camera_mirror;

void camera_apply(T3DViewport *viewport, const camera_t *camera);
