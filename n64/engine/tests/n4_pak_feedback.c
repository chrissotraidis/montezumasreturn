// Real Pak I/O with scripted controller inputs. Run with a fresh emulator Pak.
#include <libdragon.h>
#include <string.h>
#include "../frontend.h"
#include "../harness.h"
#include "../pak.h"

static joypad_inputs_t feedback_pad(unsigned tick) {
    joypad_inputs_t pad={0};
    switch(tick){
        case 10: case 120: case 152: pad.btn.start=1; break;
        case 14: case 124: pad.btn.d_down=1; break;
        case 24: pad.btn.d_up=1; break;
        case 18: case 28: case 128: pad.btn.a=1; break;
        case 122: pad.btn.r=1; break;
        case 140: pad.btn.l=1; break;
    }
    return pad;
}

static void feedback_check(unsigned tick,const frontend_t *menu,float stage,float *paused_at) {
    if(tick==120)*paused_at=stage;
    if(tick>120 && tick<152 && stage!=*paused_at)harness_done("fail Pak menu advanced stage");
    if(tick==18 || tick==128 || tick==140){
        const bool from_title=tick==18;
        if(menu->screen!=(from_title ? MENU_TITLE : MENU_PAUSE) ||
           menu->selected!=(from_title ? 1u : 0u) || !menu->notice ||
           strcmp(menu->notice,pak_message(tick==140 ? PAK_OK : PAK_EMPTY,tick==140)))
            harness_done("fail Pak feedback screen or selection");
        debugf("MR64 feedback tick=%u stage=%.6f notice=%s\n",tick,stage,menu->notice);
        harness_dump_at(harness_frame_number());
    }
    if(tick==24 && (menu->screen!=MENU_TITLE || menu->selected || menu->notice))
        harness_done("fail Pak notice after moving title selection");
    if(tick==164)
        harness_done(menu->screen==MENU_PLAY && stage>*paused_at ? "ok empty Pak recovery and save" : "fail Pak recovery");
}

#define MR64_LIVE 1
#define MR64_FRONTEND 1
#define MR64_FEEDBACK_PROBE 1
#include "n4_temple.c"
