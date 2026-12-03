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
#ifdef MR64_CHAIN_EARNED_BONUS
static bool bonus_finished;
#ifdef MR64_CHAIN_TEMPLE_BONUS
#define BONUS_ROOT "rom:/bonus1/"
#define BONUS_STAGE STAGE_TEMPLE
#define AFTER_BONUS STAGE_CAT
enum { NORMAL_COUNT=84,
       NORMAL_SCORE=61450, BONUS_COUNT=20, BONUS_SCORE=20000 };
#define BONUS_SAVED "ok earned Temple bonus perfect and map saved in Cat"
#elif defined(MR64_CHAIN_CAT_BONUS)
#define BONUS_ROOT "rom:/bonus2/"
#define BONUS_STAGE STAGE_CAT
#define AFTER_BONUS STAGE_LAIR
enum { NORMAL_COUNT=88,
       NORMAL_SCORE=80900, BONUS_COUNT=82, BONUS_SCORE=46500 };
#define BONUS_SAVED "ok earned Cat bonus perfect and map saved in Lair"
#elif defined(MR64_CHAIN_HALLS_BONUS)
#define BONUS_ROOT "rom:/bonus8/"
#define BONUS_STAGE STAGE_HALLS
#define AFTER_BONUS STAGE_HALLS
enum { NORMAL_COUNT=69, NORMAL_SCORE=71000, BONUS_COUNT=48, BONUS_SCORE=30000 };
#define BONUS_SAVED "ok earned Halls bonus perfect and map saved in Halls"
#elif defined(MR64_CHAIN_MONKEY_BONUS)
#define BONUS_ROOT "rom:/bonus5/"
#define BONUS_STAGE STAGE_MONKEY
#define AFTER_BONUS STAGE_CIRCUS
enum { NORMAL_COUNT=113, NORMAL_SCORE=72100, BONUS_COUNT=29, BONUS_SCORE=29000 };
#define BONUS_SAVED "ok earned Monkey bonus perfect and map saved in Circus"
#elif defined(MR64_CHAIN_LAIR_BONUS)
#define BONUS_ROOT "rom:/bonus3/"
#define BONUS_STAGE STAGE_LAIR
#define AFTER_BONUS STAGE_DRAGONFLY
enum { NORMAL_COUNT=129, NORMAL_SCORE=92700, BONUS_COUNT=58, BONUS_SCORE=33500 };
#define BONUS_SAVED "ok earned Lair bonus perfect and map saved in Dragonfly"
#elif defined(MR64_CHAIN_CIRCUS_BONUS)
#define BONUS_ROOT "rom:/bonus6/"
#define BONUS_STAGE STAGE_CIRCUS
#define AFTER_BONUS STAGE_SPIKES
enum { NORMAL_COUNT=99, NORMAL_SCORE=68000, BONUS_COUNT=58, BONUS_SCORE=37000 };
#define BONUS_SAVED "ok earned Circus bonus perfect and map saved in Spikes"
#elif defined(MR64_CHAIN_SPIKES_BONUS)
#define BONUS_ROOT "rom:/bonus7/"
#define BONUS_STAGE STAGE_SPIKES
#define AFTER_BONUS STAGE_RAT
enum { NORMAL_COUNT=109, NORMAL_SCORE=73500, BONUS_COUNT=32, BONUS_SCORE=22000 };
#define BONUS_SAVED "ok earned Spikes bonus perfect and map saved in Rat"
#elif defined(MR64_CHAIN_RAT_BONUS)
#define BONUS_ROOT "rom:/bonus9/"
#define BONUS_STAGE STAGE_RAT
#define AFTER_BONUS STAGE_HALLS
enum { NORMAL_COUNT=84, NORMAL_SCORE=58800, BONUS_COUNT=30, BONUS_SCORE=30000 };
#define BONUS_SAVED "ok earned Rat bonus perfect and map saved in Halls"
#else
#define BONUS_ROOT "rom:/bonus4/"
#define BONUS_STAGE STAGE_DRAGONFLY
#define AFTER_BONUS STAGE_MONKEY
enum { NORMAL_COUNT=60,
       NORMAL_SCORE=54500, BONUS_COUNT=107, BONUS_SCORE=60000 };
#define BONUS_SAVED "ok earned Dragonfly bonus perfect and map saved in Monkey"
#endif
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
#elif defined(MR64_CHAIN_EARNED_BONUS)
#ifdef MR64_CHAIN_HALLS_BONUS
#define CHAIN_DESTINATION STAGE_COUNT
#else
#define CHAIN_DESTINATION AFTER_BONUS
#endif
#else
#define CHAIN_DESTINATION STAGE_DRAGONFLY
#define CHAIN_ENTRY_ROOM "WENTER"
#define CHAIN_COMPLETE "ok live Temple Cat Lair chain"
#endif

#ifdef MR64_CHAIN_BOSS_START
#include "boss_start_probe.h"
#endif

#ifdef MR64_CHAIN_BOSS_MAP_TOUR
#include "boss_map_tour.h"
#endif

static joypad_inputs_t chain_pad(const frontend_t *m,unsigned tick) {
    joypad_inputs_t pad={0};
#ifdef MR64_CHAIN_BOSS_MAP_TOUR
    if (tour_started || (clears==STAGE_COUNT && m->screen==MENU_STAGE_MAP)) return tour_pad(m);
#endif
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
    if (boss_probe_pad(m,tick,&pad)) return pad;
#endif
#ifdef MR64_CHAIN_EARNED_BONUS
    if (bonus_finished && map_ticks>=10 && m->stage==AFTER_BONUS &&
        (m->screen==MENU_PLAY || m->screen==MENU_PAUSE)) {
        ++entry_ticks;
        pad.stick_y=entry_ticks>2 && entry_ticks<20 ? 60 : 0;
        pad.btn.start=entry_ticks==21;
        pad.btn.l=entry_ticks==24;
        if (entry_ticks==28) {
            if (m->screen!=MENU_PAUSE || !m->notice || strcmp(m->notice,"Saved to Controller Pak") ||
                m->perfect_bonuses!=(1u<<BONUS_STAGE)) harness_done("fail earned bonus Pak");
            debugf("MR64 saved bonus access=%u perfect=%u stage=%u\n",m->bonus_access,m->perfect_bonuses,m->stage);
            music_report();effects_report();
            harness_done(BONUS_SAVED);
        }
        return pad;
    }
#endif
    if (m->screen==MENU_COMPLETE) {
        const bool confirm=++results_ticks==6;
#ifdef MR64_CHAIN_EARNED_BONUS
        // A Bonus Round can open with a fresh jump. Use Start for this menu choice
        // so the production frontend can recognize the new A press.
        if (m->stage==BONUS_STAGE && !m->in_bonus) pad.btn.start=confirm;
        else
#endif
        {
            // A perfect normal exit offers Bonus Round first and Stage Map second.
            if (!m->in_bonus && m->perfect_stage) pad.btn.d_down=results_ticks==3;
            pad.btn.a=confirm;
        }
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
#ifdef MR64_CHAIN_EARNED_BONUS
        if (bonus_finished) {
            ++map_ticks;
            if (map_ticks==2 && (m->selected!=BONUS_STAGE || m->unlocked!=AFTER_BONUS ||
                !frontend_bonus_available(m) || m->in_bonus || m->perfect_bonuses!=(1u<<BONUS_STAGE)))
                harness_done("fail earned bonus map");
            pad.btn.d_down=map_ticks==6 && BONUS_STAGE!=AFTER_BONUS;
            pad.btn.a=map_ticks==10;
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
#ifdef MR64_CHAIN_BOSS_MAP_TOUR
    if (tour_started) return m->in_boss && tour_check(m,room,e,a,c);
#endif
#ifdef MR64_CHAIN_BOSS_START
    if (m->in_boss) return boss_probe_check(m,room,p,e,a,c);
#endif
#ifndef MR64_CHAIN_EARNED_BONUS
    if (entry_ticks==24) {
        music_report();effects_report();
        harness_done(clears==CHAIN_DESTINATION && !strncmp(room,CHAIN_ENTRY_ROOM,8) && c->seconds>.35f ?
                     CHAIN_COMPLETE : "fail next campaign entrance");
    }
#endif
    if (!sample_pending) return false;
    sample_pending=false;
    if (used==1 || used%250==0 || used==count)
        debugf("MR64 chain %s %u %.8s %.6f %.6f %.6f %.6f %.6f %.4f %d %d %d\n",
               m->in_bonus ? frontend_bonus_directory(m->stage) : frontend_stage_directory(m->stage),used,room,p->p[0],p->p[1],p->p[2],p->yaw,c->seconds,
               p->health,e->points,c->lives,a->treasure);
    if (m->screen==MENU_COMPLETE) {
        if (used!=count) harness_done("fail live campaign exit input count");
#ifdef MR64_CHAIN_EARNED_BONUS
        if (m->in_bonus) {
            if (strcmp(stage_rom_root(),BONUS_ROOT) || !c->bonus_perfect || c->deaths ||
                c->lives!=1 || c->remaining<=0 || a->treasure!=BONUS_COUNT || a->treasure_total!=BONUS_COUNT ||
                e->points!=BONUS_SCORE || strcmp(frontend_item(m,0),"No, stage map"))
                harness_done("fail earned bonus result");
            bonus_finished=true;
        } else if (m->stage==BONUS_STAGE) {
            if (!e->complete || !m->perfect_stage || a->treasure!=NORMAL_COUNT || a->treasure_total!=NORMAL_COUNT ||
                e->points!=NORMAL_SCORE || strcmp(frontend_item(m,0),"Bonus Round"))
                harness_done("fail perfect stage exit");
        } else
#endif
        {
            if (!e->complete || strcmp(frontend_item(m,m->perfect_stage ? 1 : 0),"Stage Map")) harness_done("fail live campaign exit");
            ++clears;
        }
        fclose(recording);recording=NULL;
    }
    if (used==1 || m->screen==MENU_COMPLETE) {
#ifdef MR64_CHAIN_ENDING
        debugf("MR64 chain audio stage=%u input=%u frames=%llu\n",m->stage,used,
               (unsigned long long)music_frames());
#endif
        // Preserve the forced draw cadence when measuring audio without serial dumps.
#ifndef MR64_CHAIN_AUDIO_ONLY
        debugf("MR64 chain image stage=%u input=%u frame=%u\n",m->stage,used,(unsigned)harness_frame_number());
        harness_dump_at(harness_frame_number());
#endif
        return true;
    }
    return false;
}
#define MR64_CHAIN_ROUTE 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
