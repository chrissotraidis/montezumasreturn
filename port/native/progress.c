#include "adapters.h"

#include <stdatomic.h>

void fn_004a5958(X86 *c);
static atomic_uint saves;

void montezuma_observe_save(X86 *c) {
    // The original player writer: new players, settings, level completions
    // and Boss Start checkpoints all pass through it. Count each write so the
    // host can show that the game saved.
    fn_004a5958(c);
    atomic_fetch_add_explicit(&saves, 1, memory_order_relaxed);
}

unsigned montezuma_save_count(void) {
    return atomic_load_explicit(&saves, memory_order_relaxed);
}
