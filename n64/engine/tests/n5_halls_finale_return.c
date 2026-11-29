// Cold-load an ordinary Halls note and exercise the movie/results boundary.
#include "../frontend.h"
#include "../input_n64.h"
#include "../stage_paths.h"
#include <stdio.h>
#include <string.h>
#include "../actors.h"
#include "../campaign.h"
#include "../harness.h"

static unsigned test_phase, results_ticks, map_ticks;
static FILE *tail;
static unsigned remaining, count;
static joypad_inputs_t finish_input(void) {
    if (!tail) {
        char magic[8];
        tail=fopen(STAGE_ROM("finish-tail.bin"),"rb");
        if (!tail || fread(magic,1,8,tail)!=8 || memcmp(magic,"MR64RP01",8) ||
            fread(&count,4,1,tail)!=1 || !count) harness_done("fail Halls tail header");
        remaining=count;
    }
    float dt;
    uint16_t keys;
    if (!remaining || fread(&dt,4,1,tail)!=1 || dt!=.016f ||
        fread(&keys,2,1,tail)!=1 || (keys&~0x7ffu)) harness_done("fail Halls tail input");
    --remaining;
    return input_replay_pad(keys);
}
static joypad_inputs_t finale_test_pad(frontend_t *m,unsigned tick,events_t *e,const actors_t *a,const campaign_t *c) {
    joypad_inputs_t pad={0};
    if (!test_phase && m->stage==STAGE_TEMPLE) {
        const unsigned select=32+4*STAGE_HALLS;
        pad.btn.start=tick==8;
        pad.btn.d_down=tick==16 || (tick>=32 && tick<select && (tick-32)%4==0);
        pad.btn.a=tick==24 || tick==select;
        if (tick>select+5) harness_done("fail finale Halls title load");
    } else if (!test_phase && m->stage==STAGE_HALLS && m->screen==MENU_PLAY) {
        if (!tail && (e->complete || e->points!=31500 || a->treasure!=17 || c->lives!=1))
            harness_done("fail Halls key return Pak");
        pad=finish_input();
    } else if (test_phase<2 && m->screen==MENU_COMPLETE) {
        if (!tail || remaining || !e->complete || m->stage!=STAGE_HALLS ||
            e->points!=31500 || a->treasure!=17 || c->lives!=1)
            harness_done("fail earned Halls retained results");
        if (!test_phase) {
            debugf("MR64 earned Halls finish inputs=%u score=%d treasure=%d hats=%d\n",count,e->points,a->treasure,c->lives);
            test_phase=1;
        }
        ++results_ticks;
        if (results_ticks==3) harness_dump_at(harness_frame_number());
        if (results_ticks==6) {fclose(tail);tail=NULL;pad.btn.a=1;test_phase=2;}
    } else if (test_phase==2 && m->screen==MENU_STAGE_MAP) {
        if (m->selected!=STAGE_HALLS || m->unlocked!=STAGE_HALLS) harness_done("fail finale earned map");
        ++map_ticks;
        if (map_ticks==3) harness_dump_at(harness_frame_number());
        if (map_ticks==6) harness_done("ok Halls ending returned to results and map");
    }
    return pad;
}
#define MR64_FINALE_RETURN_PROBE 1
#include "n4_play.c"
