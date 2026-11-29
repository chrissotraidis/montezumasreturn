// Start with a private copy of the earned Rat-to-Halls transfer Pak.
#include <libdragon.h>
#include <string.h>
#include "../frontend.h"
#include "../actors.h"
#include "../harness.h"

static unsigned input_tick;
static float start_position[3];
static joypad_inputs_t cleared_boss_pad(const frontend_t *m,const player_t *p,const events_t *e,
                                        const actors_t *a,const campaign_t *c,const char *room) {
    joypad_inputs_t pad={0};
    switch (++input_tick) {
        case 5:case 32:case 85:pad.btn.start=1;break;
        case 10:case 47:case 60:case 64:pad.btn.d_down=1;break;
        case 15:case 25:case 42:case 52:pad.btn.a=1;break;
        case 20:case 37:pad.btn.d_up=1;break;
        case 29:
            if (m->stage!=STAGE_HALLS || m->screen!=MENU_PLAY || m->unlocked!=STAGE_HALLS)
                harness_done("fail legacy Halls title restore");
            break;
        case 68:
            if (m->selected!=STAGE_CAT || !frontend_boss_available(m) || m->boss[STAGE_CAT].treasure)
                harness_done("fail cleared Cat map");
            pad.btn.l=1;break;
        case 71:
            if (!m->in_boss || m->stage!=STAGE_CAT || strncmp(room,"ZX",8) || e->points ||
                a->treasure || a->treasure_total || c->lives!=1 || c->seconds>.1f)
                harness_done("fail empty Cat Boss Start");
            memcpy(start_position,p->p,sizeof start_position);
            debugf("MR64 cleared Cat room=%.8s score=%d treasure=%d/%d hats=%d stage=%.6f\n",
                   room,e->points,a->treasure,a->treasure_total,c->lives,c->seconds);
            break;
        case 90:pad.btn.l=1;break;
        case 95:
            if (!memcmp(start_position,p->p,sizeof start_position) || m->screen!=MENU_PAUSE ||
                !m->notice || strcmp(m->notice,"Saved to Controller Pak"))
                harness_done("fail cleared Cat movement or Pak save");
            harness_done("ok cleared Cat Boss Start from legacy Halls note");
            break;
    }
    if (input_tick>=73 && input_tick<82) pad.stick_y=60;
    return pad;
}
#define MR64_CLEARED_BOSS_PROBE 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
