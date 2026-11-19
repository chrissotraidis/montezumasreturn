// Draw cadence follows game time even when a replay's logic dt varies.
// The existing fixed 16 ms live loop retains its every-other-tick schedule.
#pragma once
#include <stdbool.h>
#include <math.h>

typedef struct { double pending; } render_clock_t;
static inline bool render_clock_step(render_clock_t *clock,float dt) {
    if (!isfinite(dt) || dt<=0) return false;
    clock->pending+=(double)dt;
    if (clock->pending<.032) return false;
    clock->pending-=.032;
    // Retain an occasional long tick's debt; subsequent fresh states catch
    // up, rather than drawing multiple copies of the same simulated state.
    return true;
}
