#include "adapters.h"

#if defined(TARGET_OS_IOS) && TARGET_OS_IOS
#include <stdatomic.h>

void fn_004a5e88(X86 *c);
static atomic_uint prompt_depth;

int montezuma_name_prompt_active(void) {
    return atomic_load_explicit(&prompt_depth, memory_order_relaxed) != 0;
}

void montezuma_observe_name_prompt(X86 *c) {
    // This retail routine owns the name prompt and validates and saves the
    // result. Publish its lifetime to the touch UI without changing its input.
    atomic_fetch_add_explicit(&prompt_depth, 1, memory_order_relaxed);
    fn_004a5e88(c);
    atomic_fetch_sub_explicit(&prompt_depth, 1, memory_order_relaxed);
}
#endif
