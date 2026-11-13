#define _POSIX_C_SOURCE 200809L
#include "adapters.h"
#if defined(TARGET_OS_IOS) && TARGET_OS_IOS
#include "platform/os.h"
#endif
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

void fn_00443cbc(X86 *c);
int montezuma_entity_trace_enabled(void);
void montezuma_trace_entities(uint32_t tick, uint64_t elapsed_ms);

static uint64_t monotonic_ns(void) {
    struct timespec time;
    if (clock_gettime(CLOCK_MONOTONIC, &time))
        return 0;
    return (uint64_t)time.tv_sec * 1000000000u + (uint64_t)time.tv_nsec;
}

static void pace_live_tick(void) {
    // The retail engine clamps each live physics delta to at least 1/120 s.
    // A fast ARM64 host can finish the whole frame in less time, which
    // otherwise advances the simulation faster than the wall clock.
    static uint64_t earliest;
    static int checked, pinned;
    if (!checked) {
        const char *clock = getenv("RECOMP_PIN_CLOCK");
        pinned = clock && *clock && strcmp(clock, "0");
        checked = 1;
    }
    // Playback consumes the original recording's timing. Test runs that
    // pin the guest clock already have a separate deterministic time source.
    if (pinned || rd32(0x00714d1cu)) {
        earliest = 0;
        return;
    }
    uint64_t now = monotonic_ns();
    if (!now)
        return;
    if (now < earliest) {
        const uint64_t delay = earliest - now;
        struct timespec remaining = { (time_t)(delay / 1000000000u),
                                      (long)(delay % 1000000000u) };
        while (nanosleep(&remaining, &remaining) && errno == EINTR) {}
        now = monotonic_ns();
    }
    // Skip a missed deadline after a stall or pause. Never run a burst
    // of extra ticks to catch up.
    earliest = now + 16666667u;
}

static float guest_float(uint32_t address) {
    const uint32_t bits = rd32(address);
    float result;
    memcpy(&result, &bits, sizeof(result));
    return result;
}

static FILE *open_trace(const char *path) {
    if (!path || !*path)
        return NULL;
    FILE *file = fopen(path, "w");
    if (!file)
        perror(path);
    return file;
}

static void write_motion(FILE *out, uint32_t tick, uint64_t elapsed, uint32_t player) {
    fprintf(out, "%u,%llu,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g", tick,
            (unsigned long long)elapsed, guest_float(player + 0x2f1u),
            guest_float(player + 0x2f5u), guest_float(player + 0x2f9u),
            guest_float(0x006fdc78u), guest_float(0x006fdc7cu), guest_float(0x006fdc80u),
            guest_float(0x006fdc88u), guest_float(0x006fdc84u));
}

// The room record and current level start with inline DOS resource stems.
static void guest_stem(uint32_t address, char value[9]) {
    size_t i = 0;
    if (address >= GUEST_NULL_LIMIT && address <= GUEST_SIZE - 9u) {
        for (; i < 8; ++i) {
            const unsigned ch = rd8(address + (uint32_t)i);
            if (!ch)
                break;
            value[i] = ch >= 0x21 && ch <= 0x7e && ch != ',' && ch != '"' ? (char)ch : '?';
        }
    }
    value[i] = '\0';
}

static void write_scans(FILE *out, unsigned mask) {
    int separator = 0;
    for (unsigned scan = 0; scan < 256; ++scan) {
        if (rd8(0x00796750u + scan) & mask) {
            fprintf(out, "%s%02x", separator ? ":" : "", scan);
            separator = 1;
        }
    }
}

#if defined(TARGET_OS_IOS) && TARGET_OS_IOS
#include "../ios/mobile-hud.h"
#include <pthread.h>

static pthread_mutex_t hud_mutex = PTHREAD_MUTEX_INITIALIZER;
static MonteMobileHud mobile_hud;

static void sample_mobile_hud(void) {
    const MonteMobileHud sample = {
        .health = guest_float(0x00794a9cu), .air = guest_float(0x00794aa0u),
        .time_left = guest_float(0x00794ba4u), .lives = rd32(0x00794aa4u),
        .score = rd32(0x00794a90u), .treasure = rd32(0x00794ab4u),
        .treasure_total = rd32(0x00794ba8u)
    };
    pthread_mutex_lock(&hud_mutex);
    mobile_hud = sample;
    pthread_mutex_unlock(&hud_mutex);
}

MonteMobileHud montezuma_mobile_hud_snapshot(void) {
    pthread_mutex_lock(&hud_mutex);
    const MonteMobileHud sample = mobile_hud;
    pthread_mutex_unlock(&hud_mutex);
    return sample;
}
#endif

static void write_campaign(FILE *out, uint32_t player) {
    char level[9], room[9];
    guest_stem(0x00794b04u, level);
    guest_stem(rd32(0x00714de0u), room);
    const uint32_t index = rd32(0x00791a84u);
    const unsigned checkpoint = index < 9u ? rd8(0x007928c6u + 0x19u * index) & 1u : 0u;
    const int completed = index < 9u && rd32(0x00792158u + 0x51u * index) != 0;
    fprintf(out, ",%s,%s,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,"
            "%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%u,%u,%u,",
            level, room, index, (unsigned)(rd32(0x007920e8u) != 0), rd32(0x0079211cu),
            (unsigned)rd8(0x004efc08u), rd32(0x004efc04u),
            (unsigned)(rd32(0x00714d1cu) != 0), checkpoint, (unsigned)completed,
            rd32(0x00794aa4u), rd32(0x00794a90u), rd32(0x00794ab4u), rd32(0x00794ba8u),
            guest_float(0x00794a9cu), guest_float(0x00794aa0u), guest_float(0x00794ba4u),
            guest_float(0x00794ab0u), guest_float(0x00714b9cu), guest_float(0x00714b4cu),
            (unsigned)rd8(player + 0x168u), (unsigned)rd8(0x00714ec0u),
            (unsigned)rd8(0x00714ec6u));
    write_scans(out, 3u);
    fputc(',', out);
    write_scans(out, 2u);
}

// Pace and run the original state-3 update, then sample it if requested.
// The extended trace is line buffered for a live reader.
void montezuma_trace_gameplay_tick(X86 *c) {
    pace_live_tick();
    fn_00443cbc(c);
    static int tried;
    static FILE *motion, *campaign;
#if defined(TARGET_OS_IOS) && TARGET_OS_IOS
    sample_mobile_hud();
    static int probe_clock;
#endif
    if (!tried) {
        const char *columns = "tick,elapsed_ms,player_x,player_y,player_z,camera_x,camera_y,camera_z,yaw,pitch";
        const char *motion_path = getenv("MONTE_GAMEPLAY_TRACE");
        const char *campaign_path = getenv("MONTE_CAMPAIGN_TRACE");
        tried = 1;
        motion = open_trace(motion_path);
        if (motion)
            fprintf(motion, "%s\n", columns);
        if (motion && campaign_path && !strcmp(motion_path, campaign_path)) {
            fputs("MONTE_CAMPAIGN_TRACE needs a different path from MONTE_GAMEPLAY_TRACE\n", stderr);
        } else if ((campaign = open_trace(campaign_path))) {
            const char *probe_columns = "";
#if defined(TARGET_OS_IOS) && TARGET_OS_IOS
            probe_clock = getenv("MONTE_CAMPAIGN_HOST_UPTIME") != NULL;
            if (probe_clock)
                probe_columns = ",host_uptime_ns";
#endif
            setvbuf(campaign, NULL, _IOLBF, 0);
            fprintf(campaign, "%s,level,room,campaign_index,campaign_enabled,level_mode,state,exit_flag,"
                    "replay,checkpoint,best_time_recorded,lives,score,treasure,treasure_total,health,air,"
                    "timer,stage_seconds,sim_dt,next_dt,locomotion,combat_phase,combat_type,active_scans,"
                    "pressed_scans%s\n", columns, probe_columns);
        }
    }
    const int entities = montezuma_entity_trace_enabled();
    if (!motion && !campaign && !entities)
        return;
    const uint32_t tick = rd32(0x00714b58u);
    const uint32_t player = rd32(0x00714ebcu);
    if (player < GUEST_NULL_LIMIT || player > GUEST_SIZE - 0x2fdu)
        return;
    const uint64_t now = monotonic_ns() / 1000000u;
    if (!now)
        return;
    static uint64_t origin;
    if (!origin)
        origin = now;
    if (motion) {
        write_motion(motion, tick, now - origin, player);
        fputc('\n', motion);
        if (tick % 32 == 0)
            fflush(motion);
    }
    if (campaign) {
        write_motion(campaign, tick, now - origin, player);
        write_campaign(campaign, player);
#if defined(TARGET_OS_IOS) && TARGET_OS_IOS
        // The Apple presenter uses this same raw uptime clock for its frames.
        if (probe_clock)
            fprintf(campaign, ",%llu", (unsigned long long)os_monotonic_ns());
#endif
        fputc('\n', campaign);
    }
    if (entities)
        montezuma_trace_entities(tick, now - origin);
}
