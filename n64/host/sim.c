// Host build of the N64 player physics for fast comparison with reference
// traces. Prints the same MR64T lines as the n3_replay ROM.
// Build: scripts/n64/sim.sh; run: build/n64/sim level.bin t1rec.bin
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "player.h"
#include "world.h"
#include "autopilot.h"
#include "bodies.h"
#include "events.h"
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

// Converts objects.bin to host order in place (the parts bodies.c reads).
static void swap_objects(uint8_t *data) {
    const int models = data[8] << 8 | data[9], instances = data[10] << 8 | data[11];
    object_model_t *m = (object_model_t *)(data + 16);
    for (int i = 0; i < models; ++i, ++m) {
        swap2(&m->node_count);
        swap4(&m->nodes), swap4(&m->tris), swap4(&m->tri_count);
        level_tri_t *t = (level_tri_t *)(data + m->tris);
        for (uint32_t k = 0; k < m->tri_count; ++k, ++t) {
            float *f = &t->v[0][0];
            for (int j = 0; j < 13; ++j) swap4(&f[j]);
            swap2(&t->texture);
        }
    }
    object_instance_t *in = (object_instance_t *)(data + 16 + 24 * models);
    for (int i = 0; i < instances; ++i, ++in) {
        swap2(&in->model), swap2(&in->room);
        uint8_t *p = (uint8_t *)in + 4;
        for (int j = 0; j < (240 - 4) / 4; ++j) swap4(p + 4 * j);
    }
}

// Converts events.bin to host order in place.
static void swap_events(uint8_t *data) {
    const int objects = data[8] << 8 | data[9], actions = data[10] << 8 | data[11];
    const int targets = data[12] << 8 | data[13];
    event_object_t *o = (event_object_t *)(data + 16);
    for (int i = 0; i < objects; ++i, ++o) {
        swap4(&o->id), swap2(&o->room), swap2(&o->parent), swap2(&o->instance);
        for (int k = 0; k < 3; ++k) swap4(&o->pos[k]);
        for (int k = 0; k < 6; ++k) swap4(&o->box[k]);
        swap4(&o->counter);
        for (int k = 0; k < EV_LISTS; ++k) swap2(&o->lists[k][0]), swap2(&o->lists[k][1]);
    }
    event_action_t *a = (event_action_t *)o;
    for (int i = 0; i < actions; ++i, ++a) {
        swap4(&a->delay), swap4(&a->condition), swap4(&a->value);
        swap2(&a->first_target), swap2(&a->target_count);
    }
    uint16_t *t = (uint16_t *)a;
    for (int i = 0; i < targets; ++i) swap2(&t[i]);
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
    if (!getenv("MR64_NO_GRID")) world_build_grids(&world);
    // Bodies from objects.bin beside the level, unless MR64_NO_BODIES is set.
    static bodies_t bodies;
    char objects_path[1024];
    snprintf(objects_path, sizeof objects_path, "%.*sobjects.bin",
             (int)(strrchr(argv[1], '/') ? strrchr(argv[1], '/') - argv[1] + 1 : 0), argv[1]);
    FILE *probe = getenv("MR64_NO_BODIES") ? NULL : fopen(objects_path, "rb");
    if (probe) {
        fclose(probe);
        int osize;
        uint8_t *objects = read_file(objects_path, &osize);
        swap_objects(objects);
        if (bodies_init(&bodies, objects, osize, world.room_count)) world.bodies = &bodies;
    }
    static events_t events;
    bool have_events = false;
    char events_path[1024];
    snprintf(events_path, sizeof events_path, "%.*sevents.bin",
             (int)(strrchr(argv[1], '/') ? strrchr(argv[1], '/') - argv[1] + 1 : 0), argv[1]);
    probe = world.bodies ? fopen(events_path, "rb") : NULL;
    if (probe) {
        fclose(probe);
        int esize;
        uint8_t *ev = read_file(events_path, &esize);
        swap_events(ev);
        have_events = events_init(&events, ev, esize, world.bodies);
    }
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
        // MR64_ROOM_SCHEDULE="tick:ROOM,..." gives the reference's room changes;
        // bodies are stepped through every earlier tick so their clocks match.
        const char *schedule = getenv("MR64_ROOM_SCHEDULE");
        if (schedule && world.bodies) {
            int room = world_find_room(&world, "CANNY");
            const char *next = schedule;
            for (uint32_t t = 0; t < first; ++t) {
                while (next && *next && (uint32_t)atoi(next) <= t + 1) {
                    const char *colon = strchr(next, ':');
                    char name[9] = {0};
                    const char *comma = strchr(next, ',');
                    size_t len = (size_t)((comma ? comma : next + strlen(next)) - colon - 1);
                    memcpy(name, colon + 1, len < 8 ? len : 8);
                    const int r = world_find_room(&world, name);
                    if (r >= 0) room = r;
                    next = comma ? comma + 1 : NULL;
                }
                const uint8_t *p = rec + 12 + 6 * t;
                uint32_t bits = (uint32_t)p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3];
                float dt;
                memcpy(&dt, &bits, 4);
                int rooms[7] = {room}, count = 1;
                for (int l = 0; l < 6; ++l)
                    if (world.rooms[room].links[l] >= 0) rooms[count++] = world.rooms[room].links[l];
                bodies_step(world.bodies, dt, rooms, count);
            }
        }
    }
    // Feedback mode: a campaign row per tick on stdout, held keys (hex mask
    // of up down left right ctrl shift space z x pageup pagedown) and the
    // tick's dt on stdin, as n64/tools/sim_feedback.py drives the native
    // route fixtures.
    if (argc >= 4 && !strcmp(argv[3], "feedback")) {
        static const uint16_t key_actions[11] = {ACT_FORWARD, ACT_BACK, ACT_LEFT, ACT_RIGHT, ACT_JUMP,
                                                 ACT_PUNCH, ACT_KICK, ACT_SLIDE_LEFT, ACT_SLIDE_RIGHT,
                                                 ACT_GLANCE_UP, ACT_GLANCE_DOWN};
        setvbuf(stdout, NULL, _IOLBF, 0);
        printf("tick,player_x,player_y,player_z,yaw,pitch,level,room,campaign_index,campaign_enabled,"
               "replay,checkpoint,lives,score,treasure,health,stage_seconds,state,exit_flag,vx,vy,vz\n");
        float stage = 0;
        for (uint32_t t = 1;; ++t) {
            printf("%u,%.6f,%.6f,%.6f,%.6f,0,t1,%.8s,0,1,0,0,3,%d,0,1,%.6f,3,0,%.6f,%.6f,%.6f\n", t, pl.p[0],
                   pl.p[1], pl.p[2], pl.yaw, world.rooms[pl.room].name, have_events ? events.points : 0,
                   stage, pl.v[0], pl.v[1], pl.v[2]);
            char line[64];
            if (!fgets(line, sizeof line, stdin) || !strncmp(line, "STOP", 4)) break;
            unsigned mask = 0;
            float dt = 0.016f;
            sscanf(line, "%x %f", &mask, &dt);
            input_t in = {.dt = dt};
            for (int k = 0; k < 11; ++k) if (mask >> k & 1) in.held |= key_actions[k];
            in.move = (in.held & ACT_FORWARD ? 1.f : 0.f) - (in.held & ACT_BACK ? 1.f : 0.f);
            in.turn = (in.held & ACT_RIGHT ? 1.f : 0.f) - (in.held & ACT_LEFT ? 1.f : 0.f);
            player_tick(&pl, &world, &in);
            if (have_events) events_tick(&events, in.dt, pl.p);
            stage += dt;
        }
        return 0;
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
        if (have_events) events_tick(&events, in.dt, pl.p);
        if (pl.room != last_room) {
            printf("MR64 room tick=%u %.8s\n", t + 1, world.rooms[pl.room].name);
            last_room = pl.room;
        }
        printf("MR64T %u %.4f %.4f %.4f %.4f %d %d %04x\n", t + 1, pl.p[0], pl.p[1], pl.p[2], pl.yaw,
               pl.grounded, pl.contact_count, in.held);
    }
    if (driving) printf("MR64 waypoint=%u/%u\n", route.next, route.count);
    if (have_events) printf("MR64 events fired=%u points=%d\n", events.fired, events.points);
    return 0;
}
