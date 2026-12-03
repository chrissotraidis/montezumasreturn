// Boot from a copy of the next-stage Pak earned after a perfect Bonus Round.
#include "../frontend.h"
#include "../campaign.h"
#include "../actors.h"
#include "../stage_paths.h"
#include "../harness.h"
#include <string.h>

#ifdef MR64_COLD_TEMPLE_BONUS
#define SAVED_STAGE STAGE_CAT
#define BONUS_OWNER STAGE_TEMPLE
#define BONUS_ROOT "rom:/bonus1/"
#define BONUS_ROOM "BOUNCE"
#define BONUS_NAME "Temple"
enum { BONUS_TREASURE=20 };
#elif defined(MR64_COLD_CAT_BONUS)
#define SAVED_STAGE STAGE_LAIR
#define BONUS_OWNER STAGE_CAT
#define BONUS_ROOT "rom:/bonus2/"
#define BONUS_ROOM "WHIRL"
#define BONUS_NAME "Cat"
enum { BONUS_TREASURE=82 };
#elif defined(MR64_COLD_HALLS_BONUS)
#define SAVED_STAGE STAGE_HALLS
#define BONUS_OWNER STAGE_HALLS
#define BONUS_ROOT "rom:/bonus8/"
#define BONUS_ROOM "BA"
#define BONUS_NAME "Halls"
enum { BONUS_TREASURE=48 };
#elif defined(MR64_COLD_MONKEY_BONUS)
#define SAVED_STAGE STAGE_CIRCUS
#define BONUS_OWNER STAGE_MONKEY
#define BONUS_ROOT "rom:/bonus5/"
#define BONUS_ROOM "TOP"
#define BONUS_NAME "Monkey"
enum { BONUS_TREASURE=29 };
#elif defined(MR64_COLD_LAIR_BONUS)
#define SAVED_STAGE STAGE_DRAGONFLY
#define BONUS_OWNER STAGE_LAIR
#define BONUS_ROOT "rom:/bonus3/"
#define BONUS_ROOM "TRAP"
#define BONUS_NAME "Lair"
enum { BONUS_TREASURE=58 };
#elif defined(MR64_COLD_CIRCUS_BONUS)
#define SAVED_STAGE STAGE_SPIKES
#define BONUS_OWNER STAGE_CIRCUS
#define BONUS_ROOT "rom:/bonus6/"
#define BONUS_ROOM "BONUS8"
#define BONUS_NAME "Circus"
enum { BONUS_TREASURE=58 };
#elif defined(MR64_COLD_SPIKES_BONUS)
#define SAVED_STAGE STAGE_RAT
#define BONUS_OWNER STAGE_SPIKES
#define BONUS_ROOT "rom:/bonus7/"
#define BONUS_ROOM "FLIPPER"
#define BONUS_NAME "Spikes"
enum { BONUS_TREASURE=32 };
#elif defined(MR64_COLD_RAT_BONUS)
#define SAVED_STAGE STAGE_HALLS
#define BONUS_OWNER STAGE_RAT
#define BONUS_ROOT "rom:/bonus9/"
#define BONUS_ROOM "GEMBOX"
#define BONUS_NAME "Rat"
enum { BONUS_TREASURE=30 };
#else
#define SAVED_STAGE STAGE_MONKEY
#define BONUS_OWNER STAGE_DRAGONFLY
#define BONUS_ROOT "rom:/bonus4/"
#define BONUS_ROOM "ANGLES"
#define BONUS_NAME "Dragonfly"
enum { BONUS_TREASURE=107 };
#endif

#ifdef MR64_COLD_ALL_BONUSES
static const unsigned expected_perfect=(1u<<STAGE_COUNT)-1u;
#else
static const unsigned expected_perfect=1u<<BONUS_OWNER;
#endif
static unsigned step;
static joypad_inputs_t bonus_map_pad(frontend_t *m,unsigned ticks,const campaign_t *c,const actors_t *a) {
    (void)ticks;
    joypad_inputs_t pad={0};
    ++step;
    if (step>=20 && step<20+4*SAVED_STAGE) {
        pad.btn.d_down=(step-20)%4==0;
        return pad;
    }
    // Anchor the remaining menu inputs to the end of slot selection.
    unsigned menu_step=step>=20 ? step+16-4*SAVED_STAGE : step;
    switch (menu_step) {
    case 5: case 46: pad.btn.start=1;break;
    case 10: case 59: pad.btn.d_down=1;break;
    case 15: case 36: case 55: case 63: pad.btn.a=1;break;
    case 42:
        debugf("MR64 cold note stage=%d unlocked=%d bonus=%x perfect=%x best=%d\n",(int)m->stage,(int)m->unlocked,
               m->bonus_access,m->perfect_bonuses,(int)m->best_bonus_percent[BONUS_OWNER]);
#ifdef MR64_COLD_ALL_BONUSES
        if (m->bonus_access!=expected_perfect) harness_done("fail cold full bonus access");
        for (unsigned i=0;i<STAGE_COUNT;++i)
            if (m->best_bonus_percent[i]!=100) harness_done("fail cold full bonus history");
        debugf("MR64 cold perfect percent=100 stages=%d\n",STAGE_COUNT);
#endif
        // Earlier perfect normal stages can also have unlocked bonus access.
        if (m->screen!=MENU_PLAY || m->stage!=SAVED_STAGE || m->unlocked!=SAVED_STAGE ||
            !(m->bonus_access&(1u<<BONUS_OWNER)) || m->perfect_bonuses!=expected_perfect ||
            m->best_bonus_percent[BONUS_OWNER]!=100)
            harness_done("fail cold perfect " BONUS_NAME " note");
        break;
    case 50: pad.btn.d_up=1;break;
    case 68: pad.btn.d_up=SAVED_STAGE!=BONUS_OWNER;break;
    case 72:
        if (m->selected!=BONUS_OWNER || !frontend_bonus_available(m))
            harness_done("fail cold " BONUS_NAME " map replay");
        pad.btn.r=1;break;
    case 75:
        if (m->screen!=MENU_PLAY || !m->in_bonus || strcmp(stage_rom_root(),BONUS_ROOT) ||
            a->treasure || a->treasure_total!=BONUS_TREASURE || c->lives!=1 || c->seconds>=.1f ||
            m->perfect_bonuses!=expected_perfect)
            harness_done("fail cold " BONUS_ROOM " replay");
        debugf("MR64 cold " BONUS_ROOM " replay treasure=%d/%d hats=%d bonus=%x perfect=%x\n",
               a->treasure,a->treasure_total,c->lives,m->bonus_access,m->perfect_bonuses);
        harness_done("ok cold earned perfect " BONUS_NAME " bonus replay");
        break;
    }
    return pad;
}
#define MR64_BONUS_MAP_PROBE 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
