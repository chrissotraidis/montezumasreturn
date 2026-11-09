/* Private fixture only. The production build never links this file. */
#include "adapters.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void fn_00443cbc(X86 *c);
void fn_0046b744(X86 *c);

static int run_finish_action(const X86 *game) {
    const uint32_t sp = game->r[4];
    if (sp < GUEST_NULL_LIMIT + 64 || sp >= GUEST_SIZE)
        return 0;
    const uint32_t scratch = sp - 64;
    uint8_t old[64];
    memcpy(old, g_mem + scratch, sizeof old);
    memset(g_mem + scratch, 0, sizeof old);

    // GAME without CONTENTS uses selector zero at action-record offset 0x0c.
    // Construct the stack call in scratch space and preserve the live CPU.
    const uint32_t test_return = 0xf17e0f00u;
    const uint32_t entry_sp = scratch + 16;
    wr32(entry_sp, test_return);
    wr32(entry_sp + 4, scratch + 32);
    X86 action = *game;
    action.r[4] = entry_sp;
    if (recomp_dynamic_return_push(&action, test_return) >= X86_DYNAMIC_RETURNS) {
        memcpy(g_mem + scratch, old, sizeof old);
        return 0;
    }
    fn_0046b744(&action);
    memcpy(g_mem + scratch, old, sizeof old);
    return action.eip == test_return && rd32(0x004efc04u) == 1;
}

void montezuma_trace_gameplay_tick(X86 *c) {
    static int attempted;
    const char *target = getenv("MONTE_DIAGNOSTIC_FINISH_STAGE");
    if (!attempted && target && (strcmp(target, "0") == 0 || strcmp(target, "8") == 0)
        && rd32(0x00791a84u) == (uint32_t)(target[0] - '0') // active stage
        && rd32(0x007920e8u) != 0 && rd32(0x00714d1cu) == 0 // campaign, no playback
        && rd32(0x0079210cu) == 9 && rd32(0x00794ba4u) == 0xbf800000u // normal stage
        && rd32(0x004efc04u) == 0 && rd32(0x00714b58u) >= 100) {
        attempted = 1;
        int success = run_finish_action(c);
        fprintf(stderr, "[completion-fixture] stage=%s tick=%u unlocked=%u finish_action=%s\n",
                target, rd32(0x00714b58u), rd32(0x00792120u), success ? "ok" : "failed");
    }
    fn_00443cbc(c);
}
