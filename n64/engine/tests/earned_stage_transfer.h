// Replay an earned Pak tail through the production map and save the next stage.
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
static bool cleared,entered_next;
static float target_saved_at;

static joypad_inputs_t transfer_pad(const frontend_t *menu,unsigned tick) {
    joypad_inputs_t pad={0};
    if (menu->stage==STAGE_TEMPLE) {
        unsigned select_tick=32+4*source_stage;
        pad.btn.start=tick==8;
        pad.btn.d_down=tick==16 || (tick>=32 && tick<select_tick && (tick-32)%4==0);
        pad.btn.a=tick==24 || tick==select_tick;
        if (tick>select_tick+5) harness_done("fail title stage load");
    } else if (menu->stage==target_stage) {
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
            recording=fopen(STAGE_ROM(tail_file),"rb");
            if (!recording || fread(magic,1,8,recording)!=8 || memcmp(magic,"MR64RP01",8) ||
                fread(&remaining,4,1,recording)!=1 || remaining!=tail_count)
                harness_done("fail stage tail header");
        }
        float dt;
        uint16_t keys;
        if (!remaining || fread(&dt,4,1,recording)!=1 || dt!=.016f ||
            fread(&keys,2,1,recording)!=1 || (keys&~0x7ffu)) harness_done("fail stage tail input");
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
    if (m->stage==source_stage && !cleared) {
        debugf("MR64 %s tail %u %.8s %.6f %.6f %.6f %.6f %.6f %d %d %d\n",
               source_label,tick,room,player->p[0],player->p[1],player->p[2],player->yaw,campaign->seconds,
               events->points,actors->treasure,campaign->lives);
        if (!tick && (events->points!=saved_score || strncmp(room,saved_room,sizeof level->world.rooms[0].name))) harness_done("fail earned stage restore");
        if (m->screen==MENU_COMPLETE) {
            if (remaining || !events->complete || events->points!=clear_score || actors->treasure!=clear_treasure ||
                campaign->lives!=clear_lives || strncmp(room,exit_room,sizeof level->world.rooms[0].name)) harness_done("fail earned stage clear");
            fclose(recording);cleared=true;
            return transfer_image(results_image);
        }
    }
    if (m->screen==MENU_STAGE_MAP && !entered_next) {
        if (!cleared || m->selected!=target_stage || frontend_count(m)!=(unsigned)target_stage+1)
            harness_done("fail earned map selection");
        entered_next=true;
        return transfer_image(map_image);
    }
    if (m->stage==target_stage) {
        if (!entered_next) harness_done("fail target stage map entry");
        if (!tick) {
            if (strncmp(room,entry_room,sizeof level->world.rooms[0].name) || campaign->lives!=3 || events->points || actors->treasure)
                harness_done("fail target stage entrance");
            return transfer_image(entry_image);
        }
        if (tick==35) {
            if (m->screen!=MENU_PAUSE) harness_done("fail target stage pause");
            return transfer_image(pause_image);
        }
        if (tick==37) {
            if (!m->notice || strcmp(m->notice,"Saved to Controller Pak")) harness_done("fail target stage Pak save");
            target_saved_at=campaign->seconds;
        }
        if (tick==58 && (m->screen!=MENU_PLAY || campaign->seconds!=target_saved_at))
            harness_done("fail target stage Pak restore");
        if (tick==95) {
            music_report();effects_report();
            harness_done(m->screen==MENU_PLAY && campaign->seconds>1 ?
                         success : "fail target stage resume");
        }
    }
    return false;
}
#define MR64_EARNED_STAGE_TRANSFER 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
