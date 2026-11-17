// Host build of the N64 player physics for fast comparison with reference
// traces. Prints the same MR64T lines as the n3_replay ROM.
// Build: scripts/n64/sim.sh; run: build/n64/sim level.bin t1rec.bin
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "player.h"
#include "world.h"
#include "autopilot.h"
#include <math.h>

static uint8_t *read_file(const char *path, int *size) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); exit(1); }
    fseek(f, 0, SEEK_END);
    *size = (int)ftell(f);
    fseek(f, 0, SEEK_SET);
    uint8_t *data = malloc(*size);
    if (fread(data, 1, *size, f) != (size_t)*size) { perror(path); exit(1); }
    fclose(f);
    return data;
}

static void swap2(void *p) { uint8_t *b = p, t = b[0]; b[0] = b[1]; b[1] = t; }
static void swap4(void *p) {
    uint8_t *b = p, t = b[0]; b[0] = b[3]; b[3] = t; t = b[1]; b[1] = b[2]; b[2] = t;
}

// Converts the big-endian level file to host order in place.
static void swap_level(uint8_t *data) {
    const int rooms = data[8] << 8 | data[9], textures = data[10] << 8 | data[11];
    level_room_t *r = (level_room_t *)(data + 12 + 12 * textures);
    for (int i = 0; i < rooms; ++i, ++r) {
        for (int k = 0; k < 3; ++k) swap4(&r->translation[k]);
        for (int k = 0; k < 6; ++k) swap2(&r->links[k]);
        for (int k = 0; k < 3; ++k) swap4(&r->min[k]), swap4(&r->max[k]);
        for (int k = 0; k < 6; ++k) swap4(&r->camera[k]);
        swap4(&r->scale);
        swap2(&r->batch_count);
        swap4(&r->offset), swap4(&r->collision), swap4(&r->collision_count);
        swap4(&r->zones), swap4(&r->zone_count);
        level_tri_t *t = (level_tri_t *)(data + r->collision);
        for (uint32_t k = 0; k < r->collision_count; ++k, ++t) {
            float *f = &t->v[0][0];
            for (int j = 0; j < 13; ++j) swap4(&f[j]);
            swap2(&t->texture);
        }
        float *z = (float *)(data + r->zones);
        for (uint32_t k = 0; k < r->zone_count * 11; ++k) swap4(&z[k]);
    }
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s level.bin replay.bin [from TICK x y z vx vy vz yaw yaw_rate COUNT | route FILE]\n", argv[0]);
        return 2;
    }
    int size, rsize;
    uint8_t *data = read_file(argv[1], &size);
    uint8_t *rec = read_file(argv[2], &rsize);
    swap_level(data);
    world_t world;
    if (!world_init(&world, data, size) || memcmp(rec, "MR64RP01", 8)) { fprintf(stderr, "bad input\n"); return 1; }
    const level_room_t *room = &world.rooms[world_find_room(&world, "CANNY")];
    player_t pl;
    player_spawn(&pl, &world, room->camera, room->camera[3], room->camera[4]);
    const uint32_t ticks = (uint32_t)rec[8] << 24 | rec[9] << 16 | rec[10] << 8 | rec[11];
    uint32_t first = 0, last = ticks;
    route_t route = {0};
    bool driving = false;
    if (argc >= 5 && !strcmp(argv[3], "route")) {
        int size;
        uint8_t *data = read_file(argv[4], &size);
        for (int i = 12; i + 4 <= size; i += 4) swap4(data + i);
        if (!route_init(&route, data, size)) { fprintf(stderr, "bad route\n"); return 1; }
        const float *a = &route.points[0], *b = &route.points[3 * 4];
        player_spawn(&pl, &world, a, atan2f(b[0] - a[0], -(b[2] - a[2])), 0);
        driving = true;
    }
    if (argc >= 14 && !strcmp(argv[3], "from")) {
        // Start from a reference state before tick TICK and run COUNT ticks.
        first = (uint32_t)atoi(argv[4]) - 1;
        const float p[3] = {strtof(argv[5], 0), strtof(argv[6], 0), strtof(argv[7], 0)};
        player_spawn(&pl, &world, p, strtof(argv[11], 0), 0);
        pl.v[0] = strtof(argv[8], 0), pl.v[1] = strtof(argv[9], 0), pl.v[2] = strtof(argv[10], 0);
        pl.yaw_rate = strtof(argv[12], 0);
        last = first + (uint32_t)atoi(argv[13]);
        if (last > ticks) last = ticks;
    }
    int last_room = -1;
    for (uint32_t t = first; t < last; ++t) {
        const uint8_t *p = rec + 12 + 6 * t;
        uint32_t bits = (uint32_t)p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3];
        input_t in;
        memcpy(&in.dt, &bits, 4);
        in.held = p[4] << 8 | p[5];
        in.move = (in.held & ACT_FORWARD ? 1.f : 0.f) - (in.held & ACT_BACK ? 1.f : 0.f);
        in.turn = (in.held & ACT_RIGHT ? 1.f : 0.f) - (in.held & ACT_LEFT ? 1.f : 0.f);
        if (driving) autopilot(&route, &pl, &in);
        player_tick(&pl, &world, &in);
        if (pl.room != last_room) {
            printf("MR64 room tick=%u %.8s\n", t + 1, world.rooms[pl.room].name);
            last_room = pl.room;
        }
        printf("MR64T %u %.4f %.4f %.4f %.4f %d %d %04x\n", t + 1, pl.p[0], pl.p[1], pl.p[2], pl.yaw,
               pl.grounded, pl.contact_count, in.held);
    }
    if (driving) printf("MR64 waypoint=%u/%u\n", route.next, route.count);
    return 0;
}
