#include "adapters.h"
#include <math.h>
#include <stdatomic.h>
#include <string.h>

void fn_004442a8(X86 *c);
void fn_00456a00(X86 *c);
void fn_004baad4(X86 *c);
void fn_004ba9d4(X86 *c);

static atomic_bool playing;
// Mouse deltas and these adapters all run under the guest baton. Retain a
// bounded remainder so fast swipes do not exceed the original turn rate.
static double mouse_x, mouse_y;
static double turn_step, pitch_step;

static double clamp(double value, double limit) {
    return fmax(-limit, fmin(limit, value));
}

int montezuma_playing(void) {
    return atomic_load_explicit(&playing, memory_order_relaxed) &&
           !montezuma_retail_menu_active() && !montezuma_name_prompt_active();
}

void montezuma_clear_mouse_look(void) {
    mouse_x = mouse_y = turn_step = pitch_step = 0;
}

void montezuma_observe_level_step(X86 *c) {
    // The original level dispatcher selects state 3 for live simulation.
    const int live = rd8(0x004efc08u) == 3 && !rd32(0x00714d1cu);
    atomic_store_explicit(&playing, live != 0, memory_order_relaxed);
    if (live) {
        // Physics and rendering can read one command several times during a
        // level step. Consume the mouse once, and reuse that sample on reads.
        turn_step = clamp(mouse_x, 14);
        pitch_step = clamp(mouse_y, 14);
        mouse_x -= turn_step;
        mouse_y -= pitch_step;
    } else {
        montezuma_clear_mouse_look();
    }
    fn_004442a8(c);
    if (rd8(0x004efc08u) != 3) {
        atomic_store_explicit(&playing, 0, memory_order_relaxed);
        montezuma_clear_mouse_look();
    }
}

void montezuma_mouse_look(double dx, double dy) {
    if (!montezuma_playing() || !isfinite(dx) || !isfinite(dy))
        return;
    mouse_x = clamp(mouse_x + dx, 100);
    mouse_y = clamp(mouse_y + dy, 100);
}

void montezuma_turn_command(X86 *c) {
    // The original clamp receives the finished input command. Apply mouse
    // turning there once, after either of the retail input builders.
    if (turn_step && montezuma_playing()) {
        const uint32_t command = rd32(c->r[R_ESP] + 4);
        wrf32(command + 4, (float)(rdf32(command + 4) + turn_step / 14.0));
    }
    fn_00456a00(c);
}

void montezuma_mouse_pitch_enabled(X86 *c) {
    fn_004baad4(c);
    // Enable the retail mouse-pitch path while a host delta is pending. The
    // original camera still owns pitch limits, cooldowns, and recentering.
    if (pitch_step && montezuma_playing())
        c->r[R_EAX] = 1;
}

void montezuma_mouse_pitch(X86 *c) {
    fn_004ba9d4(c);
    if (!pitch_step || !montezuma_playing())
        return;
    const float pitch = (float)(-pitch_step / 14.0);
    memcpy(&c->r[R_EAX], &pitch, sizeof pitch);
}
