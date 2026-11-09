#define _POSIX_C_SOURCE 200809L
#include "adapters.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

void fn_00443cbc(X86 *c);

static float guest_float(uint32_t address) {
    const uint32_t bits = rd32(address);
    float result;
    memcpy(&result, &bits, sizeof(result));
    return result;
}

static FILE *trace_file(void) {
    static int tried;
    static FILE *file;
    if (!tried) {
        tried = 1;
        const char *path = getenv("MONTE_GAMEPLAY_TRACE");
        if (path && *path) {
            file = fopen(path, "w");
            if (file)
                fputs("tick,elapsed_ms,player_x,player_y,player_z,camera_x,camera_y,camera_z,yaw,pitch\n",
                      file);
            else
                perror(path);
        }
    }
    return file;
}

// The original state-3 update runs first. This diagnostic reads the resulting
// original player and camera globals; it never writes to game state.
void montezuma_trace_gameplay_tick(X86 *c) {
    fn_00443cbc(c);
    FILE *out = trace_file();
    if (!out)
        return;
    const uint32_t tick = rd32(0x00714b58u);
    const uint32_t player = rd32(0x00714ebcu);
    if (player < GUEST_NULL_LIMIT || player > GUEST_SIZE - 0x2fdu)
        return;
    struct timespec time;
    if (clock_gettime(CLOCK_MONOTONIC, &time))
        return;
    const uint64_t now = (uint64_t)time.tv_sec * 1000u + (uint64_t)time.tv_nsec / 1000000u;
    static uint64_t origin;
    if (!origin)
        origin = now;
    fprintf(out, "%u,%llu,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g\n", tick,
            (unsigned long long)(now - origin), guest_float(player + 0x2f1u),
            guest_float(player + 0x2f5u), guest_float(player + 0x2f9u),
            guest_float(0x006fdc78u), guest_float(0x006fdc7cu), guest_float(0x006fdc80u),
            guest_float(0x006fdc88u), guest_float(0x006fdc84u));
    if (tick % 32 == 0)
        fflush(out);
}
