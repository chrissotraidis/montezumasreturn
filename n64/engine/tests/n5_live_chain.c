// Stream ordinary controls across earned stage exits and maps.
#include <libdragon.h>
#include <stdio.h>
#include <string.h>
#include "../actors.h"
#include "../campaign.h"
#include "../frontend.h"
#include "../harness.h"
#include "../input_n64.h"
#include "../level.h"
#include "../music.h"
#include "../effects.h"
#include "../stage_paths.h"

static FILE *recording;
static unsigned count,used,results_ticks,map_ticks;
#if defined(MR64_CHAIN_MONKEY_TAIL)
#define CHAIN_START STAGE_MONKEY
#elif defined(MR64_CHAIN_RAT_TAIL)
#define CHAIN_START STAGE_RAT
#elif defined(MR64_CHAIN_CIRCUS_TAIL)
#define CHAIN_START STAGE_CIRCUS
#endif
#ifdef CHAIN_START
static unsigned clears=CHAIN_START;
#else
static unsigned clears;
#endif
static bool sample_pending;
static unsigned entry_ticks;
#ifdef MR64_CHAIN_ENDING
#define CHAIN_DESTINATION STAGE_COUNT
#define CHAIN_ENTRY_ROOM ""
#ifdef MR64_CHAIN_MONKEY_TAIL
#define CHAIN_COMPLETE "ok live Monkey tail Circus Spikes Rat Halls ending chain"
#elif defined(MR64_CHAIN_RAT_TAIL)
#define CHAIN_COMPLETE "ok live Rat tail Halls ending chain"
#else
#define CHAIN_COMPLETE "ok live full campaign ending chain"
#endif
#elif defined(MR64_CHAIN_CIRCUS_TAIL)
#define CHAIN_DESTINATION STAGE_HALLS
#define CHAIN_ENTRY_ROOM "DROPIN"
#define CHAIN_COMPLETE "ok live Circus tail Spikes Rat chain"
#elif defined(MR64_CHAIN_DRAGONFLY)
#define CHAIN_DESTINATION STAGE_MONKEY
#define CHAIN_ENTRY_ROOM "INAPE"
#define CHAIN_COMPLETE "ok live Temple Cat Lair Dragonfly chain"
#else
#define CHAIN_DESTINATION STAGE_DRAGONFLY
#define CHAIN_ENTRY_ROOM "WENTER"
#define CHAIN_COMPLETE "ok live Temple Cat Lair chain"
#endif

static joypad_inputs_t chain_pad(const frontend_t *m,unsigned tick) {
    joypad_inputs_t pad={0};
#ifdef CHAIN_START
    if (m->stage==STAGE_TEMPLE) {
        const unsigned select_tick=32+4*CHAIN_START;
        pad.btn.start=tick==8;
        pad.btn.d_down=tick==16 || (tick>=32 && tick<select_tick && (tick-32)%4==0);
        pad.btn.a=tick==24 || tick==select_tick;
        if (tick>select_tick+5) harness_done("fail chain title load");
        return pad;
    }
#endif
#ifdef MR64_CHAIN_BOSS_START
#ifdef MR64_COLD_BOSS_START
    if (!m->in_boss) {
        pad.btn.start=tick==8;
        pad.btn.d_down=tick==16;
        pad.btn.a=tick==24;
        pad.btn.l=tick==32;
        if (tick>40) harness_done("fail cold Boss Start selector");
        return pad;
    }
#endif
    if (m->screen==MENU_STAGE_MAP) {
        ++map_ticks;
        if (map_ticks==2 && (m->selected!=STAGE_CAT || frontend_boss_available(m)))
            harness_done("fail wrong unlocked Boss Start");
        pad.btn.d_up=map_ticks==4;
        if (map_ticks==7 && !frontend_boss_available(m)) harness_done("fail missing earned Temple Boss Start");
        pad.btn.l=map_ticks==8;
        if (map_ticks>15) harness_done("fail Boss Start map selection");
        return pad;
    }
    if (m->in_boss) {
        ++entry_ticks;
#ifdef MR64_COLD_BOSS_START
        if (entry_ticks>2) pad.stick_y=60;
#else
        pad.stick_y=entry_ticks>2 && entry_ticks<=24 ? 60 : 0;
        pad.btn.start=entry_ticks==25;
        pad.btn.l=entry_ticks==28;
        if (entry_ticks==32) {
            if (m->screen!=MENU_PAUSE || !m->notice || strcmp(m->notice,"Saved to Controller Pak"))
                harness_done("fail earned Boss Start pause save");
            harness_done("ok earned Temple map Boss Start and saved alternate");
        }
#endif
        return pad;
    }
#endif
    if (m->screen==MENU_COMPLETE) {
        pad.btn.a=++results_ticks==6;
    } else if (m->screen==MENU_STAGE_MAP) {
#ifdef MR64_CHAIN_ENDING
        if (clears==STAGE_COUNT) {
            if (m->selected!=STAGE_HALLS || m->unlocked!=STAGE_HALLS) harness_done("fail Halls final map");
            if (++map_ticks==6) {
                music_report();
                effects_report();
                harness_done(CHAIN_COMPLETE);
            }
            return pad;
        }
#endif
        if (m->selected!=clears || frontend_count(m)!=clears+1) harness_done("fail earned map focus");
        pad.btn.start=++map_ticks==8;
    } else if (m->screen==MENU_ATTRACT || m->screen==MENU_TITLE) {
        pad.btn.start=tick==10 || tick==20;
    } else if (m->screen!=MENU_PLAY || m->stage!=clears) {
        harness_done("fail live campaign progression");
    } else if (m->stage==CHAIN_DESTINATION) {
        ++entry_ticks;
        pad.stick_y=entry_ticks>2 ? 60 : 0;
    } else {
        if (!recording) {
            char magic[8];
            recording=fopen(STAGE_ROM("live-route.bin"),"rb");
            if (!recording || fread(magic,1,8,recording)!=8 || memcmp(magic,"MR64RP01",8) ||
                fread(&count,4,1,recording)!=1 || !count) harness_done("fail live campaign recording");
            used=results_ticks=map_ticks=0;
        }
        float dt;
        uint16_t keys;
        if (used>=count || fread(&dt,4,1,recording)!=1 || dt!=.016f ||
            fread(&keys,2,1,recording)!=1 || (keys&~0x7ffu)) harness_done("fail live campaign inputs");
        pad=input_replay_pad(keys);
        ++used;sample_pending=true;
    }
    return pad;
}

static bool chain_check(const frontend_t *m,const level_t *level,const player_t *p,const events_t *e,
                        const actors_t *a,const campaign_t *c) {
    const char *room=level->world.rooms[p->room].name;
#ifdef MR64_CHAIN_BOSS_START
#ifdef MR64_COLD_BOSS_START
    if (m->in_boss && entry_ticks==1) {
        debugf("MR64 cold Boss Start room=%.8s score=%d treasure=%d/%d hats=%d stage=%.6f pos=%.6f,%.6f,%.6f\n",
               room,e->points,a->treasure,a->treasure_total,c->lives,c->seconds,p->p[0],p->p[1],p->p[2]);
        if (m->stage!=STAGE_TEMPLE || strncmp(room,"PLACEX",8) || e->points!=6700 || a->treasure!=7 ||
            a->treasure_total!=84 || c->lives!=1 || c->seconds<391.35f || c->seconds>391.45f)
            harness_done("fail cold Boss Start restore");
    }
    if (m->in_boss && entry_ticks==24) harness_done("ok cold Temple Boss Start and ordinary controls");
#else
    if (m->in_boss && entry_ticks==24) {
        const boss_checkpoint_t saved=m->boss[STAGE_TEMPLE];
        debugf("MR64 earned Boss Start room=%.8s score=%d treasure=%d/%d hats=%d checkpoint=%lu stage=%.6f\n",
               room,e->points,a->treasure,a->treasure_total,c->lives,(unsigned long)saved.seconds,c->seconds);
        if (strcmp(stage_rom_root(),"rom:/t1x/") || strncmp(room,"PLACEX",8) || e->points!=6700 ||
            a->treasure!=7 || a->treasure_total!=84 || c->lives!=1 || saved.seconds!=391 ||
            c->seconds<=391.3f || c->seconds>=391.5f) harness_done("fail earned Temple Boss Start restoration");
        return true;
    }
#endif
#endif
    if (entry_ticks==24) {
        music_report();effects_report();
        harness_done(clears==CHAIN_DESTINATION && !strncmp(room,CHAIN_ENTRY_ROOM,8) && c->seconds>.35f ?
                     CHAIN_COMPLETE : "fail next campaign entrance");
    }
    if (!sample_pending) return false;
    sample_pending=false;
    if (used==1 || used%250==0 || used==count)
        debugf("MR64 chain %s %u %.8s %.6f %.6f %.6f %.6f %.6f %.4f %d %d %d\n",
               frontend_stage_directory(m->stage),used,room,p->p[0],p->p[1],p->p[2],p->yaw,c->seconds,
               p->health,e->points,c->lives,a->treasure);
    if (m->screen==MENU_COMPLETE) {
        if (used!=count || !e->complete || strcmp(frontend_item(m,0),"Stage Map"))
            harness_done("fail live campaign exit");
        fclose(recording);recording=NULL;++clears;
    }
    if (used==1 || m->screen==MENU_COMPLETE) {
#ifdef MR64_CHAIN_ENDING
        debugf("MR64 chain audio stage=%u input=%u frames=%llu\n",m->stage,used,
               (unsigned long long)music_frames());
#endif
        debugf("MR64 chain image stage=%u input=%u frame=%u\n",m->stage,used,(unsigned)harness_frame_number());
        harness_dump_at(harness_frame_number());return true;
    }
    return false;
}
#define MR64_CHAIN_ROUTE 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
