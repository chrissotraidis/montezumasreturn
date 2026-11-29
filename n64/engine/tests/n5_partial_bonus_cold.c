// Load the Lair note written after the first timed round of n5_trap_bonus_history.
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
    case 5:case 40:pad.btn.start=1;break;
    case 10:case 20:case 24:case 52:pad.btn.d_down=1;break;
    case 15:case 28:case 48:case 56:pad.btn.a=1;break;
    case 34:
        if (m->screen!=MENU_PLAY || m->stage!=STAGE_LAIR || m->unlocked!=STAGE_LAIR ||
            m->bonus_access!=(1u<<STAGE_LAIR) || m->perfect_bonuses || m->best_bonus_percent[STAGE_LAIR]!=18)
            harness_done("fail cold partial Lair history");
        break;
    case 44:pad.btn.d_up=1;break;
    case 60:
        if (m->selected!=STAGE_LAIR || !frontend_bonus_available(m)) harness_done("fail cold Lair map");
        pad.btn.r=1;break;
    case 63:
        if (m->screen!=MENU_PLAY || !m->in_bonus || strcmp(stage_rom_root(),"rom:/bonus3/") ||
            a->treasure || a->treasure_total!=58 || c->lives!=1 || c->seconds>=.1f)
            harness_done("fail cold TRAP replay");
        debugf("MR64 cold TRAP best=%u treasure=%d/%d hats=%d\n",m->best_bonus_percent[STAGE_LAIR],
               a->treasure,a->treasure_total,c->lives);
        harness_done("ok cold partial TRAP history and replay");
        break;
    }
    return pad;
}
#define MR64_BONUS_MAP_PROBE 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
