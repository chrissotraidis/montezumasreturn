// Load a Cat Caves recovery note through the assembled game's ordinary title.
#include <libdragon.h>
#include <string.h>
#include "../actors.h"
#include "../campaign.h"
#include "../effects.h"
#include "../frontend.h"
#include "../harness.h"
#include "../level.h"
#include "../music.h"

static joypad_inputs_t cat_lair_pad(const frontend_t *menu,unsigned tick) {
    joypad_inputs_t pad={0};
    if (menu->stage==STAGE_TEMPLE) {
        if (tick==8) pad.btn.start=1;
        if (tick==16 || tick==32) pad.btn.d_down=1;
        if (tick==24 || tick==40) pad.btn.a=1;
        if (tick>45) harness_done("fail cold landing title load");
    }
    return pad;
}

static bool cat_lair_check(const frontend_t *menu,unsigned tick,const level_t *level,
                           const player_t *p,const events_t *events,const actors_t *actors,
                           const campaign_t *campaign) {
    static unsigned recovered;
    if (menu->stage==STAGE_TEMPLE) return false;
    if (menu->stage!=STAGE_CAT || menu->screen!=MENU_PLAY ||
        memcmp(level->world.rooms[p->room].name,"LOWCAVEZ",sizeof level->world.rooms[p->room].name) || (!tick && !p->dizzy_elapsed))
        harness_done("fail cold landing entry");
    debugf("MR64 recovery %u %d %.6f %.6f %.6f %.6f %.6f %.6f %.4f %d %d %d\n",
           tick,PLAYER_LOCOMOTION(p),p->p[0],p->p[1],p->p[2],p->yaw,p->pitch,
           campaign->seconds,p->health,events->points,campaign->lives,actors->treasure);
    if (tick<20) {
        float yaw,pitch,roll;
        player_view_angles(p,&yaw,&pitch,&roll);
        debugf("MR64 displayed recovery %u %d %.7f %.7f %.7f\n",tick,p->view_settling,yaw,pitch,roll);
    }
    if (!p->dizzy_elapsed && ++recovered==16) {
        music_report();effects_report();harness_done("ok cold landing recovery");
    }
    if (tick>210) harness_done("fail recovery did not finish");
    if (tick==1 || recovered==1) {
        debugf("MR64 recovery image tick=%u frame=%u\n",tick,(unsigned)harness_frame_number());
        harness_dump_at(harness_frame_number());
        return true;
    }
    return false;
}

#define MR64_CAT_LAIR_TRANSFER 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
