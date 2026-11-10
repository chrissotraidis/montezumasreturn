#include "adapters.h"

#if defined(TARGET_OS_IOS) && TARGET_OS_IOS
#include <stdatomic.h>

void fn_004a5e88(X86 *c);
void fn_0048a0e0(X86 *c);
void fn_004a6f10(X86 *c);
void fn_0048bdc0(X86 *c);
void fn_0048cb14(X86 *c);
void fn_004bb6c0(X86 *c);
static atomic_uint prompt_depth;
static unsigned menu_loop_depth; // Only read by the retail code under the guest baton.
static atomic_uint menu_active;
enum { CURSOR_READY, CURSOR_QUEUED, CURSOR_PLACED };
static atomic_uint menu_cursor;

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

int montezuma_retail_menu_active(void) {
    return !montezuma_name_prompt_active() &&
           atomic_load_explicit(&menu_active, memory_order_relaxed) != 0;
}

static void leave_menu_touch(void) {
    atomic_store_explicit(&menu_active, 0, memory_order_relaxed);
    atomic_store_explicit(&menu_cursor, CURSOR_READY, memory_order_relaxed);
}

void montezuma_observe_retail_menu(X86 *c) {
    // The map, main menu, Options and original Pause share this loop.
    // Touch mode begins at the first hover test, once the menu is drawn.
    ++menu_loop_depth;
    leave_menu_touch();
    fn_0048a0e0(c);
    --menu_loop_depth;
    leave_menu_touch();
}

void montezuma_observe_menu_dispatch(X86 *c) {
    // This input reset also runs immediately before the common menu invokes
    // its selected action. A nested menu can re-enable touch at its own
    // first hover test; credits and other callbacks keep their regular input.
    if (menu_loop_depth && rd32(c->r[R_ESP]) == 0x0048b40au)
        leave_menu_touch();
    fn_004a6f10(c);
}

void montezuma_observe_menu_dialog(X86 *c) {
    // The standalone confirmation dialog has its own cursor loop.
    leave_menu_touch();
    fn_0048bdc0(c);
    leave_menu_touch();
}

void montezuma_queue_menu_cursor(void) {
    atomic_store_explicit(&menu_cursor, CURSOR_QUEUED, memory_order_relaxed);
}

int montezuma_waiting_for_menu_cursor(void) {
    return montezuma_retail_menu_active() &&
           atomic_load_explicit(&menu_cursor, memory_order_relaxed) != CURSOR_READY;
}

static void menu_cursor_polled(void) {
    atomic_store_explicit(&menu_active, 1, memory_order_relaxed);
    // A completed presentation may still show an older cursor. Allow the
    // touch press only after the retail menu has tested the placed cursor.
    unsigned placed = CURSOR_PLACED;
    atomic_compare_exchange_strong_explicit(&menu_cursor, &placed, CURSOR_READY,
                                            memory_order_relaxed, memory_order_relaxed);
}

void montezuma_observe_menu_hit_test(X86 *c) {
    fn_0048cb14(c);
    if (menu_loop_depth)
        menu_cursor_polled();
}

void montezuma_observe_dialog_cursor(X86 *c) {
    // The dialog also reads the cursor while setting it up. Only the read
    // in the choice loop can acknowledge placement for a tap.
    const int choosing = rd32(c->r[R_ESP]) == 0x0048c760u;
    fn_004bb6c0(c);
    if (choosing)
        menu_cursor_polled();
}

void montezuma_place_menu_cursor(int x, int y) {
    // The original menu integrates its own cursor instead of using the
    // Win32 pointer. Align both its pixel position and normalized origin
    // when the host places a touch in the game scene under the guest baton.
    if (x < 0 || y < 0 || !montezuma_retail_menu_active() ||
        !rd32(0x007c8130) || !rd32(0x007d3e10)) {
        atomic_store_explicit(&menu_cursor, CURSOR_READY, memory_order_relaxed);
        return;
    }
    const int width = (int)rd32(0x007c8134), height = (int)rd32(0x007c8138);
    if (width < 2 || height < 2) {
        atomic_store_explicit(&menu_cursor, CURSOR_READY, memory_order_relaxed);
        return;
    }
    x = x >= width ? width - 1 : x;
    y = y >= height ? height - 1 : y;
    wrf32(0x004f8b0c, (float)x / (float)(width - 1));
    wrf32(0x004f8b10, (float)y / (float)(height - 1));
    wr32(0x007d3e08, (uint32_t)x);
    wr32(0x007d3e04, (uint32_t)y);
    atomic_store_explicit(&menu_cursor, CURSOR_PLACED, memory_order_relaxed);
}
#endif
