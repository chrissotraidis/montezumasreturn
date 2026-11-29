// Optional in-game measurements; only linked by the profiling ROM.
#pragma once
#include <stdint.h>
#include <libdragon.h>
enum { PROF_PLAYER, PROF_EVENTS, PROF_ACTORS, PROF_CAMPAIGN, PROF_ANIMATION,
       PROF_EFFECTS, PROF_MUSIC, PROF_DRAW, PROF_DISPLAY, PROF_SCENE,
       PROF_HUD, PROF_AUDIO_DRAW, PROF_FENCE, PROF_IDLE_AUDIO, PROF_PARTICLES, PROF_FACTORIES, PROF_COUNT };
void profile_start(void);
void profile_step(int section, uint32_t elapsed, uint32_t tick);
void profile_frame(void);
void profile_progress(uint32_t tick,float stage);
void profile_pace(float dt,uint32_t tick);
void profile_report(void);

void profile_pipeline(void);
void profile_present(surface_t *fb,bool wait);

enum { ATTR_LOGIC, ATTR_DRAW, ATTR_PACE, ATTR_PHASES };
extern volatile unsigned attr_phase;
extern uint32_t attr_room_draw,attr_object_draw;
void attr_snapshot(uint32_t tick);

