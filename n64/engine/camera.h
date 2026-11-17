// First-person camera in the original game's left-handed world.
// The level matrix mirrors X so Tiny3D's right-handed look-at shows the
// same image as the original orientation.
#pragma once
#include <t3d/t3d.h>

typedef struct {
    float x, y, z, yaw, pitch;
} camera_t;

// 90 degrees horizontal at 4:3, like ScenePreview and the original view.
#define CAMERA_VFOV_DEG 73.74f

void camera_apply(T3DViewport *viewport, const camera_t *camera);
