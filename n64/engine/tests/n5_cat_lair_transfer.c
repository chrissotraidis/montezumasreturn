// Cold-load a Cat note earned with normal controls, finish the battle and exit,
// then enter and drive Lair through the assembled cartridge frontend.
#include <libdragon.h>
#include <stdio.h>
#include <string.h>
#include "../actors.h"
#include "../campaign.h"
#include "../frontend.h"
#include "../harness.h"
#include "../input.h"
#include "../level.h"
#include "../music.h"
#include "../effects.h"
#include "../stage_paths.h"

static FILE *tail;
static uint32_t count, used;
static unsigned results_ticks, map_ticks;
static bool earned_results, entered_map;

static joypad_inputs_t cat_lair_pad(const frontend_t *m, unsigned tick) {
    joypad_inputs_t pad={0};
    if (m->stage==STAGE_TEMPLE) {
        // Cover -> Load Game -> Cat Caves. Enter through the regular Pak reader.
        if (tick==8) pad.btn.start=1;
        if (tick==16 || tick==32) pad.btn.d_down=1;
        if (tick==24 || tick==40) pad.btn.a=1;
        if (tick>45) harness_done("fail title Cat load");
    } else if (m->stage==STAGE_LAIR) {
        if (tick<2) pad.btn.start=1;
        if (tick>=2 && tick<24) pad.stick_x=80;
        if (tick>=25 && tick<55) pad.stick_y=80;
        if (tick==60 || tick==70) pad.btn.start=1;
    } else if (m->screen==MENU_COMPLETE) {
        if (++results_ticks==6) pad.btn.a=1;
    } else if (m->screen==MENU_STAGE_MAP) {
        if (++map_ticks==8) pad.btn.start=1;
    } else {
        if (!tail) {
            uint8_t magic[8];
            tail=fopen(STAGE_ROM("cat-tail.bin"),"rb");
            if (!tail || fread(magic,1,8,tail)!=8 || memcmp(magic,"MR64RP01",8) ||
                fread(&count,4,1,tail)!=1 || count!=799) harness_done("fail Cat tail recording");
        }
        float dt;
        uint16_t keys;
        if (used>=count || fread(&dt,4,1,tail)!=1 || dt!=.016f || fread(&keys,2,1,tail)!=1)
            harness_done("fail Cat did not exit on recorded inputs");
        ++used;
        pad.stick_x=80*((bool)(keys&ACT_RIGHT)-(bool)(keys&ACT_LEFT));
        pad.stick_y=80*((bool)(keys&ACT_FORWARD)-(bool)(keys&ACT_BACK));
        pad.btn.a=!!(keys&ACT_JUMP);pad.btn.b=!!(keys&ACT_KICK);pad.btn.z=!!(keys&ACT_PUNCH);
        pad.btn.c_left=!!(keys&ACT_SLIDE_LEFT);pad.btn.c_right=!!(keys&ACT_SLIDE_RIGHT);
        pad.btn.c_up=!!(keys&ACT_GLANCE_UP);pad.btn.c_down=!!(keys&ACT_GLANCE_DOWN);
    }
    return pad;
}

static bool capture(const char *name) {
    const unsigned frame=harness_frame_number();
    debugf("MR64 transfer image %s frame=%u\n",name,frame);
    harness_dump_at(frame);
    return true;
}

static bool cat_lair_check(const frontend_t *m,unsigned tick,const level_t *level,
                           const player_t *p,const events_t *events,const actors_t *actors,
                           const campaign_t *campaign) {
    if (m->stage==STAGE_TEMPLE) return false;
    const char *room=level->world.rooms[p->room].name;
    if (m->stage==STAGE_CAT && !tick &&
        (strcmp(room,"NEWJAG") || events->complete || events->points!=40900 || campaign->lives!=2))
        harness_done("fail earned Cat Pak state");
    if ((m->stage==STAGE_CAT && !earned_results) || m->stage==STAGE_LAIR)
        debugf("MR64 transfer %s %u %.8s %.6f %.6f %.6f %.6f %.6f %.4f %d %d %d\n",
               m->stage==STAGE_CAT ? "Cat" : "Lair",tick,room,
               p->p[0],p->p[1],p->p[2],p->yaw,campaign->seconds,p->health,
               events->points,campaign->lives,actors->treasure);
    if (m->stage==STAGE_CAT) {
        if (m->screen==MENU_COMPLETE && !earned_results) {
            if (!events->complete || used!=count || strcmp(room,"ENDIT") ||
                events->points!=45900 || actors->treasure!=29 || campaign->lives!=2 ||
                m->hat_points!=5000 || m->health_points!=5500 || strcmp(frontend_item(m,0),"Stage Map"))
                harness_done("fail first earned Cat results");
            fclose(tail);tail=NULL;earned_results=true;
            return capture("Cat-results");
        }
        if (m->screen==MENU_STAGE_MAP && !entered_map) {
            if (!earned_results || m->selected!=STAGE_LAIR || frontend_count(m)!=3)
                harness_done("fail Cat earned selection");
            entered_map=true;
            return capture("Lair-map");
        }
    } else {
        if (!entered_map || strcmp(room,"ASTARTT") || campaign->lives!=3 || events->points || actors->treasure)
            harness_done("fail Lair entry");
        if (tick==0) return capture("Lair-entry");
        if (tick==60) {
            if (m->screen!=MENU_PAUSE) harness_done("fail Lair pause");
            return capture("Lair-pause");
        }
        if (tick==78) return capture("Lair-HUD");
        if (tick==85) {
            music_report();effects_report();
            harness_done(m->screen==MENU_PLAY ? "ok earned Cat map to playable Lair" : "fail Lair resume");
        }
    }
    return false;
}

#define MR64_CAT_LAIR_TRANSFER 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
