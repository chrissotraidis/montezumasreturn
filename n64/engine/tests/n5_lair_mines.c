// Scoped boss encounter using converted normal Lair data and production updates.
#include <libdragon.h>
#include <math.h>
#include <string.h>
#include "../snapshot.h"
#include "../objects.h"
#include "../factories.h"
#include "../harness.h"

static objects_t objects;
static actors_t actors;
static events_t events;
static factories_t factories;
static level_t level;
static player_t player;

static void check_restore(snapshot_state_t *state) {
    static uint8_t original[SNAPSHOT_MAX], restored[SNAPSHOT_MAX];
    size_t size = snapshot_write(state, 7, original, sizeof original);
    if (!size) harness_done("fail snapshot write");
    events_reset(&events);
    actors_reset(&actors, &level.world);
    animations_reset(&objects.animations);
    uint32_t generation = 0;
    if (!snapshot_read(state, original, size, &generation) || generation != 7 ||
        snapshot_write(state, generation, restored, sizeof restored) != size ||
        memcmp(original, restored, size)) harness_done("fail snapshot restore");
    debugf("MR64 mine snapshot bytes=%u pending=%d\n", (unsigned)size, events.pending_count);
}

int main(void) {
    harness_init("n5_lair_mines");
    dfs_init(DFS_DEFAULT_LOCATION);
    if (!level_load(&level, "rom:/level.bin") || !objects_load(&objects, &level.world, "rom:/objects.bin"))
        harness_done("fail world");
    int size;
    uint8_t *data = asset_load("rom:/events.bin", &size);
    if (!events_init(&events, data, size, objects.bodies)) harness_done("fail events");
    events_bind_world(&events, &level.world);
    data = asset_load("rom:/actors.bin", &size);
    if (!actors_init(&actors, data, size, &level.world)) harness_done("fail actors");
    objects_bind_actors(&objects, &actors, &events);
    if (!objects_load_animations(&objects, "rom:/animations.bin")) harness_done("fail animations");
    data = asset_load("rom:/factories.bin", &size);
    if (!factories_init(&factories, data, size, &level.world, &events, &actors, &objects.animations))
        harness_done("fail factories");
    free(data);
    data = asset_load("rom:/clip-actions.bin", &size);
    if (!factories_bind_clips(&factories, data, size)) harness_done("fail clip actions");
    uint16_t *instance = asset_load("rom:/instance.bin", &size);
    if (size != 2 || !animations_bound(&objects.animations, *instance)) harness_done("fail boss");
    const animation_state_t *boss = &objects.animations.states[objects.animations.binding_of[*instance]];
    const int room = world_find_room(&level.world, "HBOSS");
    if (room < 0 || factories.count < 2) harness_done("fail encounter setup");
    // Isolate the mine lifecycle from campaign triggers and room culling.
    player.p[1] = 10000;
    player.room = room;
    player.rope = -1;
    player.health = 1;
    player.seen[0] = room;
    player.seen_count = 1;
    campaign_t campaign = {.lives=3};
    snapshot_state_t state = {&level.world, &events, &actors, &objects.animations, &campaign, &player, 1};
    bool restored_pending = false, restored_pair = false;
    int *born = calloc(actors.count, sizeof(int));
    int peak = 0, retired = 0, toss_tick = -1;
    uint32_t revision = 0;
    const float dt = .016f;
    for (int tick = 1; tick <= 6000; ++tick) {
        player.seen_count = 1;
        for (int i = 0; i < actors.count; ++i) {
            const actor_t *actor = &actors.list[i];
            if ((actor->def->flags & ACTOR_FINITE_LIFE) && actor->alive && actor->room != room)
                player.seen[player.seen_count++] = actor->room;
        }
        events_tick(&events, dt, player.p);
        actors_tick(&actors, &level.world, &player, &events, dt);
        objects_step_animations(&objects, dt, &room, 1);
        if (revision != boss->revision) {
            revision = boss->revision;
            if (boss->choice == 2) toss_tick = tick;
        }
        if (!factories_tick(&factories)) harness_done("fail occupied factory");
        int living = 0;
        for (int i = 0; i < actors.count; ++i) {
            const actor_t *actor = &actors.list[i];
            if (!(actor->def->flags & ACTOR_FINITE_LIFE)) continue;
            if (actor->alive) {
                ++living;
                if (!born[i]) {
                    if (toss_tick < 0 || fabsf((tick-toss_tick)*dt - 3.25f) > dt ||
                        actor->death_remaining != 8 || actor->generation < 1)
                        harness_done("fail mine birth");
                    born[i] = tick;
                }
            } else if (born[i]) {
                if (fabsf((tick-born[i])*dt - 8.f) > 1.01f * dt) harness_done("fail retirement time");
                born[i] = 0;
                ++retired;
            }
        }
        if (!restored_pending && toss_tick >= 0 && events.pending_count && tick == toss_tick + 50) {
            check_restore(&state);
            restored_pending = true;
        }
        if (!restored_pair && living == 2) {
            check_restore(&state);
            restored_pair = true;
        }
        if (living > peak) peak = living;
        if (retired >= 3 && peak >= 2) break;
    }
    debugf("MR64 mines produced=%lu retired=%d peak=%d rejected=%lu\n",
           (unsigned long)factories.produced, retired, peak, (unsigned long)factories.rejected);
    if (!restored_pending || !restored_pair || retired < 3 || peak < 2 || factories.rejected) harness_done("fail overlapping mines");
    harness_done("ok");
}
