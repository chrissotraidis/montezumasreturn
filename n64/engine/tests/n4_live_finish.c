// Exercise the production title, fixed 16 ms controller loop and earned results.
// Stream inputs so the recording doesn't change the live session's RAM budget.
#include <libdragon.h>
#include <stdio.h>
#include <string.h>
#include "../frontend.h"
#include "../harness.h"
#include "../input.h"

static FILE *route;
static unsigned route_count, route_used, result_ticks;
static bool restarting;

static void live_finish_open(void) {
    char magic[8];
    route=fopen("rom:/temple.bin","rb");
    if(!route || fread(magic,1,8,route)!=8 || memcmp(magic,"MR64RP01",8) ||
       fread(&route_count,4,1,route)!=1 || !route_count)
        harness_done("fail live finish recording");
}

static joypad_inputs_t live_finish_pad(menu_screen_t screen,unsigned tick) {
    joypad_inputs_t pad={0};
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
    pad.stick_x=80*((bool)(keys&ACT_RIGHT)-(bool)(keys&ACT_LEFT));
    pad.stick_y=80*((bool)(keys&ACT_FORWARD)-(bool)(keys&ACT_BACK));
    pad.btn.a=!!(keys&ACT_JUMP);pad.btn.b=!!(keys&ACT_KICK);pad.btn.z=!!(keys&ACT_PUNCH);
    pad.btn.c_left=!!(keys&ACT_SLIDE_LEFT);pad.btn.c_right=!!(keys&ACT_SLIDE_RIGHT);
    pad.btn.c_up=!!(keys&ACT_GLANCE_UP);pad.btn.c_down=!!(keys&ACT_GLANCE_DOWN);
    return pad;
}
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#define MR64_LIVE_FINISH_PROBE 1
#include "n4_temple.c"
