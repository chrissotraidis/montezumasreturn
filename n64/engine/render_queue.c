#include "render_queue.h"

static uint32_t issued;
static volatile uint32_t completed;

static void complete(void *sequence) {
    completed=(uint32_t)(uintptr_t)sequence;
}

render_fence_t render_fence_new(void) {
    uint32_t sequence=++issued;
    rdpq_sync_full(complete,(void *)(uintptr_t)sequence);
    return sequence;
}

void render_fence_wait(render_fence_t sequence) {
    if ((int32_t)(sequence-completed)<=0) return;
    rspq_flush();
    uint32_t start=(uint32_t)get_ticks_us();
    while ((int32_t)(sequence-completed)>0) {
#ifdef LIBDRAGON_MR64_FZ_COMPAT
        // Mupen64Plus FZ can ignore the first wake-up; repeat it while waiting.
        rspq_flush();
#endif
        assertf((uint32_t)get_ticks_us()-start<250000,"RDP render fence %lu stalled at %lu",
                (unsigned long)sequence,(unsigned long)completed);
    }
}

// Clear the same 16-bit depth surface through the RDP. The software core
// leaves horizontal bands when the SDK clears it with the chained RSP DMA.
void render_clear_depth(void) {
    surface_t *depth=display_get_zbuf();
    rdpq_attach(depth,NULL);
    rdpq_mode_push();
    rdpq_set_mode_fill(color_from_packed16(0xfffc));
    rdpq_fill_rectangle(0,0,depth->width,depth->height);
    rdpq_mode_pop();
    rdpq_detach();
}
