// The initial eligibility result is synthetic. All bonus timing and subsequent
// menu navigation use the normal assembled-stage loop and controller mapping.
#include "../frontend.h"
#include "../campaign.h"
#include "../actors.h"
#include "../stage_paths.h"
#include "../harness.h"
#include <string.h>

static unsigned map_ticks, result_ticks, bonus_starts, phase;
static joypad_inputs_t bonus_map_pad(frontend_t *m,unsigned ticks,const campaign_t *c,const actors_t *a) {
    joypad_inputs_t pad={0};
    if (m->screen==MENU_ATTRACT) {pad.btn.start=ticks==8;return pad;}
    if (m->screen==MENU_TITLE) {pad.btn.a=ticks==16;return pad;}
    if (phase==0 && m->screen==MENU_PLAY && ticks==24) {
        frontend_finish(m,true,false,1,3);
        frontend_earned_exit(m,1000,84,84);
        debugf("MR64 synthetic Temple bonus eligibility 84/84\n");
        phase=1;
    }
    if (phase==1 && m->screen==MENU_COMPLETE) {
        pad.btn.d_down=ticks==27;
        pad.btn.a=ticks==30;
        return pad;
    }
    if (m->screen==MENU_STAGE_MAP) {
        ++map_ticks;
        if (phase==1) {
            if (map_ticks==3) pad.btn.d_up=1;
            if (map_ticks==6) {
                if (!frontend_bonus_available(m)) harness_done("fail selected Temple bonus");
                pad.btn.r=1;phase=2;
            }
        } else if (phase==4) {
            if (map_ticks==3) pad.btn.d_down=1;
            if (map_ticks==6) {
                if (m->selected!=STAGE_CAT || frontend_bonus_available(m))
                    harness_done("fail returned map availability");
                pad.btn.a=1;phase=5;
            }
        }
        return pad;
    }
    if (m->in_bonus) {
        if (!ticks || (phase==3 && c->seconds<.04f && bonus_starts==1)) {
            if (strcmp(stage_rom_root(),"rom:/bonus1/") || c->lives!=1 || c->remaining<59.96f || c->remaining>60 || a->treasure_total!=20)
                harness_done("fail live bonus start");
            ++bonus_starts;
            debugf("MR64 bonus round start=%u time=%.3f hats=%d treasure=%d/%d\n",
                   bonus_starts,c->remaining,c->lives,a->treasure,a->treasure_total);
        }
        if (m->screen==MENU_GAME_OVER) {
            if (c->remaining!=0 || c->lives!=1 || c->bonus_perfect) harness_done("fail bonus timeout");
            ++result_ticks;
            if (phase==2 && result_ticks==3) pad.btn.d_down=1;
            if (result_ticks==6) {
                pad.btn.a=1;
                if (phase==2) {phase=3;result_ticks=0;}
                else {phase=4;map_ticks=0;}
            }
        }
        return pad;
    }
    if (phase==5 && m->stage==STAGE_CAT && ticks==10) {
        if (bonus_starts!=2 || strcmp(stage_rom_root(),"rom:/rec/") || c->lives!=3 || c->seconds<=0)
            harness_done("fail normal stage after bonus");
        harness_done("ok bonus timeout retry return and normal stage");
    }
    return pad;
}
#define MR64_BONUS_MAP_PROBE 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
