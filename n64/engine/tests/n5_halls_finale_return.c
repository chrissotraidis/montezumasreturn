// Cold-load an ordinary Halls note and exercise the movie/results boundary.
#include "../frontend.h"
#include "../actors.h"
#include "../campaign.h"
#include "../harness.h"

static unsigned test_phase, results_ticks, map_ticks;
static int final_score, final_treasure, final_hats;
static joypad_inputs_t finale_test_pad(frontend_t *m,unsigned tick,events_t *e,const actors_t *a,const campaign_t *c) {
    joypad_inputs_t pad={0};
    if (!test_phase && m->stage==STAGE_TEMPLE) {
        const unsigned select=32+4*STAGE_HALLS;
        pad.btn.start=tick==8;
        pad.btn.d_down=tick==16 || (tick>=32 && tick<select && (tick-32)%4==0);
        pad.btn.a=tick==24 || tick==select;
        if (tick>select+5) harness_done("fail finale Halls title load");
    } else if (!test_phase && m->stage==STAGE_HALLS && tick==12 && m->screen==MENU_PLAY) {
        final_score=e->points;final_treasure=a->treasure;final_hats=c->lives;
        debugf("MR64 synthetic Halls exit after normal cold restore score=%d treasure=%d hats=%d\n",final_score,final_treasure,final_hats);
        e->complete=true;test_phase=1;
    } else if (test_phase==1 && m->screen==MENU_COMPLETE) {
        if (m->stage!=STAGE_HALLS || e->points!=final_score || a->treasure!=final_treasure || c->lives!=final_hats)
            harness_done("fail finale retained results");
        ++results_ticks;
        if (results_ticks==3) harness_dump_at(harness_frame_number());
        if (results_ticks==6) {pad.btn.a=1;test_phase=2;}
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
