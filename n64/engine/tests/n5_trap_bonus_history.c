// Supply only the map eligibility. Drive the real timed round using cartridge controls.
#include <libdragon.h>
#include <stdio.h>
#include <string.h>
#include "../frontend.h"
#include "../actors.h"
#include "../campaign.h"
#include "../harness.h"
#include "../input_n64.h"

static unsigned round_number, result_ticks, used, count;
static FILE *recording;
static unsigned save_ticks;
static joypad_inputs_t bonus_map_pad(frontend_t *m,unsigned ticks,const campaign_t *c,const actors_t *a) {
    joypad_inputs_t pad={0};
    if (m->screen==MENU_ATTRACT || m->screen==MENU_TITLE) {
        pad.btn.start=ticks==5 || ticks==12;
        return pad;
    }
    if (!round_number && m->screen==MENU_PLAY) {
        m->unlocked=STAGE_LAIR;m->selected=STAGE_LAIR;m->bonus_access=1u<<STAGE_LAIR;
        m->screen=MENU_STAGE_MAP;
        debugf("MR64 synthetic Lair bonus eligibility\n");
        round_number=1;
        return pad;
    }
    if (round_number==2 && !m->in_bonus) {
        // After the first timeout, enter ordinary Lair and save its 18% bonus history.
        switch (++save_ticks) {
        case 4:case 20:case 28:pad.btn.a=1;break;
        case 8:pad.btn.start=1;break;
        case 12:pad.btn.l=1;break;
        case 14:
            if (m->screen!=MENU_PAUSE || !m->notice || strcmp(m->notice,"Saved to Controller Pak") ||
                m->stage!=STAGE_LAIR || m->best_bonus_percent[STAGE_LAIR]!=18 || m->perfect_bonuses)
                harness_done("fail Lair partial bonus save");
            debugf("MR64 saved Lair bonus best=18 perfect=0\n");break;
        case 16:pad.btn.d_up=1;break;
        case 24:pad.btn.d_down=1;break;
        case 32:
            if (m->selected!=STAGE_LAIR || !frontend_bonus_available(m))
                harness_done("fail saved Lair map replay");
            pad.btn.r=1;break;
        }
        return pad;
    }
    if (m->screen==MENU_STAGE_MAP) {pad.btn.r=1;return pad;}
    if (!m->in_bonus || m->stage!=STAGE_LAIR) harness_done("fail TRAP map selection");
    if (m->screen==MENU_COMPLETE || m->screen==MENU_GAME_OVER) {
        if (++result_ticks==1) {
            const bool full=round_number==2;
            const unsigned best=round_number==1 ? 18 : 100;
            if (a->treasure!=(full ? 58 : 11) || a->treasure_total!=58 || full!=c->bonus_perfect ||
                full!=(c->remaining>0) || m->best_bonus_percent[STAGE_LAIR]!=best ||
                m->perfect_bonuses!=(round_number==1 ? 0 : (1u<<STAGE_LAIR)))
                harness_done("fail TRAP collection or saved result");
            debugf("MR64 TRAP round=%u found=%d total=%d best=%u perfect=%x time=%.3f\n",
                   round_number,a->treasure,a->treasure_total,best,m->perfect_bonuses,c->remaining);
            if (round_number==3) harness_done("ok partial perfect and replayed TRAP history");
            fclose(recording);recording=NULL;
        }
        pad.btn.d_down=round_number==2 && result_ticks==3;
        if (result_ticks==6) {pad.btn.start=1;++round_number;result_ticks=0;}
        return pad;
    }
    if (m->screen!=MENU_PLAY) harness_done("fail TRAP test screen");
    if (!recording) {
        char magic[8];
        recording=fopen("rom:/bonus3/live-route.bin","rb");
        if (!recording || fread(magic,1,8,recording)!=8 || memcmp(magic,"MR64RP01",8) ||
            fread(&count,4,1,recording)!=1 || !count) harness_done("fail TRAP input header");
        used=0;
    }
    if (round_number!=2 && a->treasure>=11) return pad;
    float dt;uint16_t keys;
    if (++used>count || fread(&dt,4,1,recording)!=1 || dt!=.016f ||
        fread(&keys,2,1,recording)!=1 || (keys&~0x7ffu)) harness_done("fail TRAP input record");
    return input_replay_pad(keys);
}
#define MR64_BONUS_MAP_PROBE 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
