// Exercise the production title, fixed 16 ms controller loop and earned results.
// Stream inputs so the recording doesn't change the live session's RAM budget.
#include <libdragon.h>
#include <stdio.h>
#include <string.h>
#include "../frontend.h"
#include "../harness.h"
#include "../input_n64.h"
#include "../stage_paths.h"

#if defined(MR64_TEMPLE_PERFECT)
enum { FINISH_POINTS=61450, FINISH_TREASURE=84, FINISH_HATS=1 };
#elif defined(MR64_TEMPLE_LIFT_GEMS)
enum { FINISH_POINTS=43450, FINISH_TREASURE=52, FINISH_HATS=1 };
#elif defined(MR64_TEMPLE_JAMES_HANDLE)
enum { FINISH_POINTS=39950, FINISH_TREASURE=48, FINISH_HATS=1 };
#elif defined(MR64_TEMPLE_ENTRANCE_TREASURE)
enum { FINISH_POINTS=25700, FINISH_TREASURE=30, FINISH_HATS=2 };
#elif defined(MR64_TEMPLE_TREASURE_ROOM)
enum { FINISH_POINTS=20700, FINISH_TREASURE=22, FINISH_HATS=2 };
#else
enum { FINISH_POINTS=12700, FINISH_TREASURE=8, FINISH_HATS=2 };
#endif

static FILE *route;
static unsigned route_count, route_used, result_ticks;
static bool restarting;
#ifndef MR64_ASSEMBLED
// Keep serial screenshot output outside the measured results-to-restart interval.
static surface_t earned_results;
static uint32_t earned_frame;
static bool retain_results;
#endif

static void live_finish_open(void) {
    char magic[8];
    route=fopen(STAGE_ROM("temple.bin"),"rb");
    if(!route || fread(magic,1,8,route)!=8 || memcmp(magic,"MR64RP01",8) ||
       fread(&route_count,4,1,route)!=1 || !route_count)
        harness_done("fail live finish recording");
}

static joypad_inputs_t live_finish_pad(menu_screen_t screen,unsigned tick) {
    joypad_inputs_t pad={0};
#ifdef MR64_ASSEMBLED
    if (!strcmp(stage_rom_root(),"rom:/rec/")) {
        if (tick<2) pad.btn.start=1; // Keep the map confirmation held across the stage load.
        if (tick>=2 && tick<24) pad.stick_x=80;
        if (tick>=25 && tick<55) pad.stick_y=80;
        if (tick==60 || tick==70) pad.btn.start=1;
        return pad;
    }
    if (screen==MENU_STAGE_MAP) {
        static unsigned map_ticks;
        if (++map_ticks==4) {harness_dump_at(harness_frame_number());pad.btn.d_up=1;}
        if (map_ticks==8) {harness_dump_at(harness_frame_number());pad.btn.d_down=1;}
        if (map_ticks==14) {fclose(route);route=NULL;pad.btn.start=1;}
        return pad;
    }
#endif
    if(tick==10 || tick==20){pad.btn.start=1;return pad;}
    if(screen==MENU_COMPLETE){
        if(++result_ticks==8){pad.btn.a=1;restarting=true;}
        return pad;
    }
    if(screen==MENU_GAME_OVER)harness_done("fail live finish lost all hats");
    if(screen!=MENU_PLAY || restarting)return pad;
    float dt;
    uint16_t keys;
    if(route_used>=route_count || fread(&dt,4,1,route)!=1 || dt!=.016f ||
       fread(&keys,2,1,route)!=1 || (keys & ~0x7ffu))
        harness_done("fail live finish inputs");
    ++route_used;
    pad=input_replay_pad(keys);
    return pad;
}
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#define MR64_LIVE_FINISH_PROBE 1
#include "n4_temple.c"
