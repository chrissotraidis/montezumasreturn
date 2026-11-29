// Load the earned Temple AC note, then measure ordinary play through this room.
#include <libdragon.h>
#include <stdio.h>
#include <string.h>
#include "../frontend.h"
#include "../harness.h"
#include "../input_n64.h"
#include "../player.h"

enum { AC_WARM = 128, AC_MEASURE = 1024 };
static uint16_t ac_buttons[AC_WARM + AC_MEASURE];
static unsigned ac_used;
static uint32_t ac_start, ac_first_frame;

static joypad_inputs_t ac_pad(menu_screen_t screen, unsigned tick) {
    joypad_inputs_t pad = {0};
    if (screen != MENU_PLAY) {
        if (tick == 8) pad.btn.start = 1;
        if (tick == 16) pad.btn.d_down = 1;
        if (tick == 24) pad.btn.a = 1;
        if (tick > 25) harness_done("fail AC title load");
        return pad;
    }
    if (!ac_used) {
        FILE *file = fopen("rom:/ac-buttons.bin", "rb");
        if (!file || fread(ac_buttons, sizeof(*ac_buttons), AC_WARM + AC_MEASURE, file) != AC_WARM + AC_MEASURE ||
            fgetc(file) != EOF) harness_done("fail AC input length");
        fclose(file);
    }
    if (ac_used >= AC_WARM + AC_MEASURE) harness_done("fail AC input overrun");
    return input_replay_pad(ac_buttons[ac_used++]);
}

static void ac_after_draw(const char *room, const player_t *player, float seconds) {
    if (!ac_used) return;
    if (strcmp(room, "AC")) harness_done("fail AC replay left room");
    if (ac_used != AC_WARM && ac_used != AC_WARM + AC_MEASURE) return;
    rspq_wait();
    const uint32_t now = (uint32_t)get_ticks_us();
    const uint32_t frame = harness_frame_number();
    debugf("MR64 AC input=%u pos=%.6f,%.6f,%.6f yaw=%.6f stage=%.6f\n",
           ac_used, player->p[0], player->p[1], player->p[2], player->yaw, seconds);
    if (ac_used == AC_WARM) {
        ac_first_frame = frame;
        ac_start = (uint32_t)get_ticks_us();
        return;
    }
    const uint32_t frames = frame - ac_first_frame, elapsed = now - ac_start;
    debugf("MR64 AC frames=%lu elapsed_us=%lu fps=%.6f\n",
           (unsigned long)frames, (unsigned long)elapsed, frames * 1000000.0f / elapsed);
    harness_done(frames == AC_MEASURE / 2 ? "ok AC pacing sample" : "fail AC frame count");
}

#define MR64_AC_PACING 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
