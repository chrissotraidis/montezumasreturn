// Exercise the actual Lair KIP and controller timelines on the target CPU.
#include <libdragon.h>
#include <math.h>
#include <string.h>
#include "../animation.h"
#include "../harness.h"

int main(void) {
    harness_init("n5_lair_timeline");
    dfs_init(DFS_DEFAULT_LOCATION);
    int raw_size, program_size, id_size;
    const uint8_t *raw = asset_load("rom:/animations.bin", &raw_size);
    const uint8_t *program = asset_load("rom:/animprog.bin", &program_size);
    const uint16_t *id = asset_load("rom:/instance.bin", &id_size);
    animations_t animations;
    if (!id || id_size != 2 ||
        !animations_init(&animations, raw, raw_size, 4096) ||
        !animations_program(&animations, program, program_size) ||
        !animations_bound(&animations, *id)) harness_done("fail asset load");
    const animation_state_t *state = &animations.states[animations.binding_of[*id]];
    const char *names[] = {"HOTCOME", "HOTBRE", "HOTTOSS"};
    const float durations[] = {4.f, 8.f, 115.f / 30.f};
    int visits[3] = {0}, prior = -1, selected_at = 0;
    uint32_t revision = 0;
    const float step = .016f;
    for (int tick = 0; tick < 50000; ++tick) {
        animations_step(&animations, *id, ANIM_IDLE, step);
        if (revision == state->revision) continue;
        revision = state->revision;
        int choice = state->choice;
        if (choice >= 3 || choice == prior || state->frame != 0 ||
            strncmp((const char *)raw + 16 + 20 * state->clip, names[choice], 8))
            harness_done("fail default selection");
        if (prior >= 0 && fabsf((tick - selected_at) * step - durations[prior]) > 2.01f * step)
            harness_done("fail finite playback time");
        visits[choice]++;
        prior = choice;
        selected_at = tick;
    }
    debugf("MR64 weighted timeline come=%d breathe=%d throw=%d revisions=%lu\n",
           visits[0], visits[1], visits[2], (unsigned long)revision);
    if (!visits[0] || !visits[1] || visits[2] <= visits[0] || visits[2] <= visits[1])
        harness_done("fail weighted coverage");
    harness_done("ok");
}
