// Run twice with the same disposable Pak. A blank Cat slot exercises the
// normal failed-load return before the fixture seeds perfect Temple results.
#include <libdragon.h>
#include <string.h>
#include "../frontend.h"
#include "../harness.h"

static unsigned tick;
static joypad_inputs_t map_pak_pad(frontend_t *menu) {
    joypad_inputs_t pad={0};
    switch (++tick) {
    case 5: case 65: pad.btn.start=1;break;
    case 10: case 20: case 49: pad.btn.d_down=1;break;
    case 15: case 25: case 41: case 53: case 57: pad.btn.a=1;break;
    case 29:
        if (menu->stage==STAGE_CAT) {
            if (menu->screen!=MENU_PLAY || menu->unlocked!=STAGE_CAT ||
                menu->bonus_access!=1 || menu->map_score!=16500)
                harness_done("fail cold Cat map progress");
            debugf("MR64 cold Cat map unlocked=%d bonuses=%x score=%d\n",
                   menu->unlocked,menu->bonus_access,menu->map_score);
            harness_done("ok cold Cat retained Temple map progress");
        }
        if (menu->screen!=MENU_STAGE_SAVES || !menu->notice)
            harness_done("fail empty Cat slot");
        pad.btn.b=1;break;
    case 35: pad.btn.d_up=1;break;
    case 45:
        if (menu->screen!=MENU_PLAY || menu->stage!=STAGE_TEMPLE)
            harness_done("fail Temple new game");
        frontend_finish(menu,true,false,1,3);
        frontend_earned_exit(menu,1000,84,84);
        debugf("MR64 synthetic perfect Temple score=%d\n",menu->map_score);
        break;
    case 69: pad.btn.l=1;break;
    case 73:
        if (menu->stage!=STAGE_CAT || menu->screen!=MENU_PAUSE || !menu->notice ||
            strcmp(menu->notice,"Saved to Controller Pak") || menu->bonus_access!=1)
            harness_done("fail Cat map save");
        harness_done("ok saved Cat with Temple map progress");
        break;
    }
    return pad;
}
#define MR64_MAP_PAK_PROBE 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
