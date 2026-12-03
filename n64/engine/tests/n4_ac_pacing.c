// Load the earned Temple note, then measure ordinary play through this room.
#include <libdragon.h>
#include <stdio.h>
#include <string.h>
#include "../frontend.h"
#include "../harness.h"
#include "../input_n64.h"
#include "../level.h"
#include "../player.h"
#ifdef MR64_PROFILE
#include "../profile.h"
#endif

enum { AC_MAX_INPUTS = 1152 };
static uint16_t ac_buttons[AC_MAX_INPUTS];
static unsigned ac_warm, ac_count;
static unsigned ac_used;
#ifdef MR64_PACING_SECTIONS
static profile_sections_t ac_section_start,ac_section_end;
#endif
static uint32_t ac_start, ac_first_frame;

static joypad_inputs_t ac_pad(menu_screen_t screen, unsigned tick) {
    joypad_inputs_t pad = {0};
    if (screen != MENU_PLAY) {
        if (tick == 8) pad.btn.start = 1;
        if (tick == 16) pad.btn.d_down = 1;
        // Start confirms Load without consuming a held A from the recorded swim or jump.
        if (tick == 24) pad.btn.start = 1;
        if (tick > 25) harness_done("fail AC title load");
        return pad;
    }
    if (!ac_used) {
        FILE *file = fopen("rom:/ac-buttons.bin", "rb");
        if (!file) harness_done("fail AC input file");
        size_t bytes = fread(ac_buttons, 1, sizeof(ac_buttons), file);
        if (bytes < 16 || bytes % 4 || ferror(file) || fgetc(file) != EOF)
            harness_done("fail AC input length");
        ac_count = bytes / sizeof(*ac_buttons);
        ac_warm = ac_count >= 512 ? 128 : (ac_count / 8) * 2;
        fclose(file);
    }
    if (ac_used >= ac_count) harness_done("fail AC input overrun");
    return input_replay_pad(ac_buttons[ac_used++]);
}

typedef struct {
    unsigned hits, misses;
    uint64_t shade_us, copy_us;
} ac_lighting_t;

// CPU submission intervals include any time waiting for the render queue.
static struct {
    unsigned visits, meshes;
    uint64_t mesh_us, objects_us;
} ac_room_cost[WORLD_MAX_RENDER_ROOMS];

static ac_lighting_t ac_warm_lighting[WORLD_MAX_RENDER_ROOMS];

static void ac_lighting(const level_t *level, bool warm) {
    if (!level->room_light_cache || level->world.room_count > WORLD_MAX_RENDER_ROOMS)
        harness_done("fail AC lighting data");
    for (int i = 0; i < level->world.room_count; ++i) {
        const room_light_cache_t *cache = &level->room_light_cache[i];
        ac_lighting_t *base = &ac_warm_lighting[i];
        if (!warm && ac_room_cost[i].visits) {
            debugf("MR64 AC submit room=%.8s visits=%u meshes=%u mesh_us=%llu objects_us=%llu\n",
                   level->world.rooms[i].name, ac_room_cost[i].visits, ac_room_cost[i].meshes,
                   (unsigned long long)ac_room_cost[i].mesh_us,
                   (unsigned long long)ac_room_cost[i].objects_us);
        }
        if (warm) {
            *base = (ac_lighting_t){cache->hits, cache->misses, cache->shade_us, cache->copy_us};
        } else if (cache->hits != base->hits || cache->misses != base->misses) {
            debugf("MR64 AC light room=%.8s hits=%u misses=%u shade_us=%llu copy_us=%llu\n",
                   level->world.rooms[i].name, cache->hits - base->hits, cache->misses - base->misses,
                   (unsigned long long)(cache->shade_us - base->shade_us),
                   (unsigned long long)(cache->copy_us - base->copy_us));
        }
    }
}

static void ac_after_draw(const level_t *level, const player_t *player, float seconds, const surface_t *image) {
    if (!ac_used) return;
    static int measured_room = -1;
    if (measured_room < 0) {
        measured_room = player->room;
        debugf("MR64 pacing room=%.8s\n", level->world.rooms[measured_room].name);
    }
    if (player->room != measured_room) harness_done("fail pacing replay left room");
    if (ac_used != 1 && ac_used != ac_warm && ac_used != ac_count) return;
    if (ac_used != 1) rspq_wait();
    const uint32_t now = (uint32_t)get_ticks_us();
#ifdef MR64_PACING_SECTIONS
    if (ac_used == 1) profile_start();
    if (ac_used == ac_count) profile_sections_read(&ac_section_end);
#endif
#ifdef MR64_PLAYER_OPENING
    debugf("MR64 pacing pose input=%u jump=%.9f walking=%u gait=%u frame=%.9f strike=%u\n",
           ac_used, player->jump_pose_seconds, player->walking, player->walk_variant,
           player->walking || player->walk_variant>=GAIT_RIGHT_REST ? player->walk_frame : 0.0f,
           player->strike_pose);
#endif
    if (ac_used == 1) return;
    const uint32_t frame = harness_frame_number();
    debugf("MR64 AC input=%u pos=%.6f,%.6f,%.6f yaw=%.6f stage=%.6f\n",
           ac_used, player->p[0], player->p[1], player->p[2], player->yaw, seconds);
    if (ac_used == ac_warm) {
        ac_lighting(level, true);
#ifdef MR64_PACING_SECTIONS
        profile_sections_read(&ac_section_start);
#endif
        ac_first_frame = frame;
        ac_start = (uint32_t)get_ticks_us();
        return;
    }
    const uint32_t frames = frame - ac_first_frame, elapsed = now - ac_start;
#ifdef MR64_PACING_SECTIONS
    profile_sections_report(&ac_section_start,&ac_section_end);
#endif
    debugf("MR64 AC frames=%lu elapsed_us=%lu fps=%.6f\n",
           (unsigned long)frames, (unsigned long)elapsed, frames * 1000000.0f / elapsed);
    ac_lighting(level, false);
    if (!image) harness_done("fail AC final frame");
    debugf("MR64 AC final_frame=%lu\n", (unsigned long)(frame - 1));
#ifdef MR64_PROFILE
    profile_report();
    debugf("MR64 physics bodies_us=%lu sweep_us=%lu jump_us=%lu\n", (unsigned long)player_time_bodies,
           (unsigned long)player_time_sweep, (unsigned long)player_time_jump);
#endif
    harness_dump_saved(image, frame - 1);
    harness_done(frames == (ac_count - ac_warm) / 2 ? "ok AC pacing sample" : "fail AC frame count");
}

#define MR64_AC_PACING 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
