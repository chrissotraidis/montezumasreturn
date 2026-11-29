// Resume a pre-boss Lair note and use the production results and map to
// enter Dragonfly. lair-tail.bin contains the remaining fixed-clock inputs.
#include <libdragon.h>
#include <stdio.h>
#include <string.h>
#include "../frontend.h"
#include "../input_n64.h"
#include "../harness.h"
#include "../stage_paths.h"
#include "../level.h"
#include "../actors.h"
#include "../campaign.h"
#include "../music.h"
#include "../effects.h"

static FILE *recording;
static uint32_t remaining;
static unsigned result_ticks,map_ticks;
static bool cleared,entered_water;
static float dragonfly_saved_at;

static joypad_inputs_t transfer_pad(const frontend_t *menu,unsigned tick) {
    joypad_inputs_t pad={0};
    if (menu->stage==STAGE_TEMPLE) {
        pad.btn.start=tick==8;
        pad.btn.d_down=tick==16 || tick==32 || tick==36;
        pad.btn.a=tick==24 || tick==40;
        if (tick>45) harness_done("fail title Lair load");
    } else if (menu->stage==STAGE_DRAGONFLY) {
        pad.stick_x=tick>=8 && tick<20 ? 80 : 0;
        pad.btn.start=tick==30 || tick==40 || tick==50;
        pad.btn.l=tick==37;
        pad.btn.r=tick==52;
        pad.btn.d_down=tick==55;
        pad.btn.a=tick==58;
    } else if (menu->screen==MENU_COMPLETE) {
        pad.btn.a=++result_ticks==6;
    } else if (menu->screen==MENU_STAGE_MAP) {
        pad.btn.start=++map_ticks==8;
    } else {
        if (!recording) {
            char magic[8];
            recording=fopen(STAGE_ROM("lair-tail.bin"),"rb");
            if (!recording || fread(magic,1,8,recording)!=8 || memcmp(magic,"MR64RP01",8) ||
                fread(&remaining,4,1,recording)!=1 || remaining!=1092)
                harness_done("fail Lair tail header");
        }
        float dt;
        uint16_t keys;
        if (!remaining || fread(&dt,4,1,recording)!=1 || dt!=.016f ||
            fread(&keys,2,1,recording)!=1 || (keys&~0x7ffu)) harness_done("fail Lair tail input");
        --remaining;
        pad=input_replay_pad(keys);
    }
    return pad;
}

static bool transfer_image(const char *name) {
    debugf("MR64 handoff image %s frame=%u\n",name,(unsigned)harness_frame_number());
    harness_dump_at(harness_frame_number());
    return true;
}

static bool transfer_check(const frontend_t *m,unsigned tick,const level_t *level,const player_t *player,
                           const events_t *events,const actors_t *actors,const campaign_t *campaign) {
    const char *room=level->world.rooms[player->room].name;
    if (m->stage==STAGE_LAIR && !cleared) {
        debugf("MR64 Lair tail %u %.8s %.6f %.6f %.6f %.6f %.6f %d %d %d\n",
               tick,room,player->p[0],player->p[1],player->p[2],player->yaw,campaign->seconds,
               events->points,actors->treasure,campaign->lives);
        if (!tick && (events->points!=14200 || strcmp(room,"HBOSS"))) harness_done("fail pre-boss Lair restore");
        if (m->screen==MENU_COMPLETE) {
            if (remaining || !events->complete || events->points!=19200 || actors->treasure!=17 ||
                campaign->lives!=3 || strcmp(room,"UNDONE")) harness_done("fail earned Lair clear");
            fclose(recording);cleared=true;
            return transfer_image("Lair-results");
        }
    }
    if (m->screen==MENU_STAGE_MAP && !entered_water) {
        if (!cleared || m->selected!=STAGE_DRAGONFLY || frontend_count(m)!=4)
            harness_done("fail fourth map selection");
        entered_water=true;
        return transfer_image("Dragonfly-map");
    }
    if (m->stage==STAGE_DRAGONFLY) {
        if (!entered_water) harness_done("fail Dragonfly map entry");
        if (!tick) {
            if (strcmp(room,"WENTER") || campaign->lives!=3 || events->points || actors->treasure)
                harness_done("fail Dragonfly entrance");
            return transfer_image("Dragonfly-entry");
        }
        if (tick==35) {
            if (m->screen!=MENU_PAUSE) harness_done("fail Dragonfly pause");
            return transfer_image("Dragonfly-pause");
        }
        if (tick==37) {
            if (!m->notice || strcmp(m->notice,"Saved to Controller Pak")) harness_done("fail Dragonfly Pak save");
            dragonfly_saved_at=campaign->seconds;
        }
        if (tick==58 && (m->screen!=MENU_PLAY || campaign->seconds!=dragonfly_saved_at))
            harness_done("fail Dragonfly Pak restore");
        if (tick==95) {
            music_report();effects_report();
            harness_done(m->screen==MENU_PLAY && campaign->seconds>1 ?
                         "ok earned Lair map to playable Dragonfly" : "fail Dragonfly resume");
        }
    }
    return false;
}
#define MR64_LAIR_DRAGONFLY_TRANSFER 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
