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
// The last two bonus assets occur in the opposite order to their owners.
typedef struct {
    const char *root;
    int normal_count, normal_score, bonus_count, bonus_score;
} stage_expectation_t;
static const stage_expectation_t earned_stage[STAGE_COUNT]={
    [STAGE_TEMPLE]={"rom:/bonus1/",84,61450,20,20000},
    [STAGE_CAT]={"rom:/bonus2/",88,80900,82,46500},
    [STAGE_LAIR]={"rom:/bonus3/",129,92700,58,33500},
    [STAGE_DRAGONFLY]={"rom:/bonus4/",60,54500,107,60000},
    [STAGE_MONKEY]={"rom:/bonus5/",113,72100,29,29000},
    [STAGE_CIRCUS]={"rom:/bonus6/",99,68000,58,37000},
    [STAGE_SPIKES]={"rom:/bonus7/",109,73500,32,22000},
    [STAGE_RAT]={"rom:/bonus9/",84,58800,30,30000},
    [STAGE_HALLS]={"rom:/bonus8/",69,71000,48,30000}
};
#ifdef MR64_CHAIN_ALL_BONUSES
#define BONUS_STAGE clears
#define BONUS_SAVED "ok all nine earned bonuses perfect and map saved in Halls"
#elif defined(MR64_CHAIN_TEMPLE_BONUS)
#define BONUS_STAGE STAGE_TEMPLE
#define BONUS_SAVED "ok earned Temple bonus perfect and map saved in Cat"
#elif defined(MR64_CHAIN_CAT_BONUS)
#define BONUS_STAGE STAGE_CAT
#define BONUS_SAVED "ok earned Cat bonus perfect and map saved in Lair"
#elif defined(MR64_CHAIN_HALLS_BONUS)
#define BONUS_STAGE STAGE_HALLS
#define BONUS_SAVED "ok earned Halls bonus perfect and map saved in Halls"
#elif defined(MR64_CHAIN_MONKEY_BONUS)
#define BONUS_STAGE STAGE_MONKEY
#define BONUS_SAVED "ok earned Monkey bonus perfect and map saved in Circus"
#elif defined(MR64_CHAIN_LAIR_BONUS)
#define BONUS_STAGE STAGE_LAIR
#define BONUS_SAVED "ok earned Lair bonus perfect and map saved in Dragonfly"
#elif defined(MR64_CHAIN_CIRCUS_BONUS)
#define BONUS_STAGE STAGE_CIRCUS
#define BONUS_SAVED "ok earned Circus bonus perfect and map saved in Spikes"
#elif defined(MR64_CHAIN_SPIKES_BONUS)
#define BONUS_STAGE STAGE_SPIKES
#define BONUS_SAVED "ok earned Spikes bonus perfect and map saved in Rat"
#elif defined(MR64_CHAIN_RAT_BONUS)
#define BONUS_STAGE STAGE_RAT
#define BONUS_SAVED "ok earned Rat bonus perfect and map saved in Halls"
#else
#define BONUS_STAGE STAGE_DRAGONFLY
#define BONUS_SAVED "ok earned Dragonfly bonus perfect and map saved in Monkey"
#endif
#define AFTER_BONUS (BONUS_STAGE==STAGE_HALLS ? STAGE_HALLS : BONUS_STAGE+1)
#ifdef MR64_CHAIN_ALL_BONUSES
#define PERFECT_MASK ((2u<<BONUS_STAGE)-1u)
#else
#define PERFECT_MASK (1u<<BONUS_STAGE)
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
                m->perfect_bonuses!=PERFECT_MASK) harness_done("fail earned bonus Pak");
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
                !frontend_bonus_available(m) || m->in_bonus || m->perfect_bonuses!=PERFECT_MASK))
                harness_done("fail earned bonus map");
#ifdef MR64_CHAIN_ALL_BONUSES
            if (map_ticks==2) {
                if (m->bonus_access!=PERFECT_MASK || m->best_bonus_percent[BONUS_STAGE]!=100)
                    harness_done("fail continuous perfect bonus history");
                debugf("MR64 earned map stage=%u access=%u perfect=%u best=%u\n",
                       clears,m->bonus_access,m->perfect_bonuses,m->best_bonus_percent[BONUS_STAGE]);
            }
#endif
            pad.btn.d_down=map_ticks==6 && BONUS_STAGE!=AFTER_BONUS;
#ifdef MR64_CHAIN_ALL_BONUSES
            // Leave A released when the next route starts with a jump.
            pad.btn.start=map_ticks==10;
            if (pad.btn.start && clears<STAGE_HALLS) {
                ++clears;
                bonus_finished=false;
            }
#else
            pad.btn.a=map_ticks==10;
#endif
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
        const stage_expectation_t *expected=&earned_stage[BONUS_STAGE];
        if (m->in_bonus) {
            if (strcmp(stage_rom_root(),expected->root) || !c->bonus_perfect || c->deaths ||
                c->lives!=1 || c->remaining<=0 || a->treasure!=expected->bonus_count || a->treasure_total!=expected->bonus_count ||
                e->points!=expected->bonus_score || strcmp(frontend_item(m,0),"No, stage map"))
                harness_done("fail earned bonus result");
            bonus_finished=true;
        } else if (m->stage==BONUS_STAGE) {
            if (!e->complete || !m->perfect_stage || a->treasure!=expected->normal_count || a->treasure_total!=expected->normal_count ||
                e->points!=expected->normal_score || strcmp(frontend_item(m,0),"Bonus Round"))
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
