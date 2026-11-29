// Boot from a copy of the Monkey Pak earned by n5_earned_dragonfly_bonus.
#include "../frontend.h"
#include "../campaign.h"
#include "../actors.h"
#include "../stage_paths.h"
#include "../harness.h"
#include <string.h>

static unsigned step;
static joypad_inputs_t bonus_map_pad(frontend_t *m,unsigned ticks,const campaign_t *c,const actors_t *a) {
    (void)ticks;
    joypad_inputs_t pad={0};
    switch (++step) {
    case 5: case 46: pad.btn.start=1;break;
    case 10: case 20: case 24: case 28: case 32: case 59: pad.btn.d_down=1;break;
    case 15: case 36: case 55: case 63: pad.btn.a=1;break;
    case 42:
        if (m->screen!=MENU_PLAY || m->stage!=STAGE_MONKEY || m->unlocked!=STAGE_MONKEY ||
            m->bonus_access!=(1u<<STAGE_DRAGONFLY) || m->perfect_bonuses!=m->bonus_access || m->best_bonus_percent[STAGE_DRAGONFLY]!=100)
            harness_done("fail cold perfect Dragonfly note");
        break;
    case 50: case 68: pad.btn.d_up=1;break;
    case 72:
        if (m->selected!=STAGE_DRAGONFLY || !frontend_bonus_available(m))
            harness_done("fail cold Dragonfly map replay");
        pad.btn.r=1;break;
    case 75:
        if (m->screen!=MENU_PLAY || !m->in_bonus || strcmp(stage_rom_root(),"rom:/bonus4/") ||
            a->treasure || a->treasure_total!=107 || c->lives!=1 || c->seconds>=.1f ||
            m->perfect_bonuses!=(1u<<STAGE_DRAGONFLY))
            harness_done("fail cold ANGLES replay");
        debugf("MR64 cold ANGLES replay treasure=%d/%d hats=%d bonus=%x perfect=%x\n",
               a->treasure,a->treasure_total,c->lives,m->bonus_access,m->perfect_bonuses);
        harness_done("ok cold earned perfect Dragonfly bonus replay");
        break;
    }
    return pad;
}
#define MR64_BONUS_MAP_PROBE 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
