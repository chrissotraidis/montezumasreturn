// Authored scene lights, independent of platform asset I/O and frame ownership.
#pragma once
#include "lights.h"
#define SCENE_LIGHT_MAX 256
enum { SCENE_LIGHT_FLICKER=1,SCENE_LIGHT_COLOR=2,SCENE_LIGHT_TEMPLATE=4,SCENE_LIGHT_AFFECTED=8,SCENE_LIGHT_CARRIER=16,SCENE_LIGHT_PROJECTILE=32 };
typedef struct {
    uint16_t event,home,kind,flags;
    int16_t owner;  // factory actor event for a generation-scoped point light
    uint64_t affected,also;
    float intensity,fraction,position[3],direction[3],color[3],scale[3];
    light_flicker_def_t flicker;
    light_color_program_t *program;
} scene_light_def_t;
typedef struct {
    float fraction,target,rate;
    bool fading;
} scene_light_fade_t;
typedef struct {
    scene_light_fade_t fade;
    bool reserved;
} scene_light_birth_t;
typedef struct {
    light_candidate_t candidate;
    float color[3];
    union {
        scene_light_fade_t fade;
        struct { float fraction,target,rate; bool fading; };
    };
    light_flicker_t flicker;
    light_color_state_t program;
} scene_light_state_t;
// Resolve position/direction and activity without mutating the scene. The
// backend chooses its verified update phase. Direction is normalized here.
typedef bool (*scene_light_frame_t)(void *ctx,const scene_light_def_t *definition,float position[3],float direction[3],bool *active);
typedef bool (*scene_light_external_t)(void *ctx,unsigned id,light_candidate_t *candidate);
typedef struct scene_lights_s {
    unsigned count,rooms,events;
    scene_light_def_t *defs;
    scene_light_state_t *states,*next;
    scene_light_birth_t *births;  // allocated only for scenes with produced projectile lights
    light_candidate_t *candidates;
    light_order_t order;
    uint16_t *next_ids;
    uint32_t random,initial_random;
    uint32_t asset_id;       // exact authored descriptor/program byte identity
    scene_light_frame_t frame;
    void *frame_ctx;
    light_point_t default_light;
} scene_lights_t;
bool scene_lights_init(scene_lights_t *scene,const uint8_t *data,unsigned size,unsigned pooled_slots,uint32_t seed);
void scene_lights_free(scene_lights_t *scene);
void scene_lights_reset(scene_lights_t *scene);
bool scene_lights_reserve_lineage(scene_lights_t *scene,int owner);
bool scene_lights_reset_lineage(scene_lights_t *scene,int owner,bool birth);
bool scene_lights_message(scene_lights_t *scene,unsigned event,float target,float period,bool placed);
void scene_lights_bind_frames(scene_lights_t *scene,scene_light_frame_t frame,void *ctx);
// Whole-update transaction: invalid frames/controllers/order do not alter live
// state, shared ordering or the random stream. Scratch is allocated at init.
bool scene_lights_tick(scene_lights_t *scene,float dt);
// Resolve initial/restarted visible poses and membership without advancing
// fades, controllers or random state. Keeps the current cached intensity/RGB.
bool scene_lights_prime(scene_lights_t *scene);
// A zero period sets the current fraction without cancelling an existing fade;
// a positive period replaces the fade target/rate and advances while active.
bool scene_lights_fraction(scene_lights_t *scene,unsigned event,float target,float period);
// External stable IDs (e.g. particle slots) resolve through the supplied hook.
bool scene_lights_select(scene_lights_t *scene,int room,scene_light_external_t external,void *ctx,
                         light_point_t output[LIGHT_MAX_RENDER],unsigned *count);
