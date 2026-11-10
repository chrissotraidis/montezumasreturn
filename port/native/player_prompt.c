#include "adapters.h"

#if defined(TARGET_OS_IOS) && TARGET_OS_IOS
#include <stdatomic.h>

void fn_004a5e88(X86 *c);
void fn_004a4950(X86 *c);
void fn_0048cb14(X86 *c);
static atomic_uint prompt_depth;
static atomic_uint campaign_menu_depth;
enum { CURSOR_READY, CURSOR_QUEUED, CURSOR_PLACED };
static atomic_uint campaign_cursor;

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

int montezuma_campaign_menu_active(void) {
    return atomic_load_explicit(&campaign_menu_depth, memory_order_relaxed) != 0;
}

void montezuma_observe_campaign_menu(X86 *c) {
    // The retail map and its Level Start/Boss Start/Bonus Round submenu
    // share this routine. It returns before the caller starts a stage.
    atomic_fetch_add_explicit(&campaign_menu_depth, 1, memory_order_relaxed);
    fn_004a4950(c);
    if (atomic_fetch_sub_explicit(&campaign_menu_depth, 1, memory_order_relaxed) == 1)
        atomic_store_explicit(&campaign_cursor, CURSOR_READY, memory_order_relaxed);
}

void montezuma_queue_campaign_cursor(void) {
    atomic_store_explicit(&campaign_cursor, CURSOR_QUEUED, memory_order_relaxed);
}

int montezuma_waiting_for_campaign_cursor(void) {
    return montezuma_campaign_menu_active() &&
           atomic_load_explicit(&campaign_cursor, memory_order_relaxed) != CURSOR_READY;
}

void montezuma_observe_menu_hit_test(X86 *c) {
    fn_0048cb14(c);
    // A completed presentation may still show an older cursor. Allow the
    // touch press only after the retail menu has tested the placed cursor.
    unsigned placed = CURSOR_PLACED;
    atomic_compare_exchange_strong_explicit(&campaign_cursor, &placed, CURSOR_READY,
                                            memory_order_relaxed, memory_order_relaxed);
}

void montezuma_place_campaign_cursor(int x, int y) {
    // The original menu integrates its own cursor instead of using the
    // Win32 pointer. Align both its pixel position and normalized origin
    // when the host places a touch in the game scene under the guest baton.
    if (x < 0 || y < 0 || !montezuma_campaign_menu_active() ||
        !rd32(0x007c8130) || !rd32(0x007d3e10)) {
        atomic_store_explicit(&campaign_cursor, CURSOR_READY, memory_order_relaxed);
        return;
    }
    const int width = (int)rd32(0x007c8134), height = (int)rd32(0x007c8138);
    if (width < 2 || height < 2) {
        atomic_store_explicit(&campaign_cursor, CURSOR_READY, memory_order_relaxed);
        return;
    }
    x = x >= width ? width - 1 : x;
    y = y >= height ? height - 1 : y;
    wrf32(0x004f8b0c, (float)x / (float)(width - 1));
    wrf32(0x004f8b10, (float)y / (float)(height - 1));
    wr32(0x007d3e08, (uint32_t)x);
    wr32(0x007d3e04, (uint32_t)y);
    atomic_store_explicit(&campaign_cursor, CURSOR_PLACED, memory_order_relaxed);
}
#endif
