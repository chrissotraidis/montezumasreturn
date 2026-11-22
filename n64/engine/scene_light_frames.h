// Normal event/body binding for authored scene lights.
#pragma once
#include "scene_lights.h"
#include "events.h"
typedef struct {
    const events_t *events;
    uint64_t seen;
    const scene_light_def_t *definitions;
    unsigned count;
    double own_direction[SCENE_LIGHT_MAX][3];
} scene_light_frames_t;
// Bind only exports that retain each light's own meshless body. Does not tick
// or activate lights. Both destinations remain unchanged on validation failure.
// Own placement is immutable after binding; rebind if authored placement changes.
bool scene_lights_bind_bodies(scene_lights_t *scene,scene_light_frames_t *frames,const events_t *events);
// Set the current visibility set; invalid room IDs leave the old set unchanged.
bool scene_light_frames_visible(scene_light_frames_t *frames,const int *rooms,unsigned count);
// Bind the ordinary action dispatcher to scene-light fractions. Parameter
// tables and every target must already be valid; failure leaves hooks unchanged.
bool scene_lights_bind_messages(scene_lights_t *scene,events_t *events);
// Call scene_lights_tick AFTER the current body/animation poses are completed.
// Pooled particle children retain their separate preceding-parent tick path.
