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
typedef struct {
    uint64_t total_us[PROF_COUNT];
    uint32_t calls[PROF_COUNT];
    uint32_t samples,rsp_active,rdp_active;
} profile_sections_t;
void profile_sections_read(profile_sections_t *out);
void profile_sections_report(const profile_sections_t *start,const profile_sections_t *end);

void profile_pipeline(void);
void profile_present(surface_t *fb,bool wait);
