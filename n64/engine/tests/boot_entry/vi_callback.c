// Exercise the SDK interrupt dispatcher with a CPU-drawn framebuffer.
#include <libdragon.h>
#include "bars.h"

static volatile unsigned callbacks;
#ifdef MR64_FLOAT_CALLBACK
static volatile float sum;
#else
static volatile unsigned sum;
#endif

static void on_vi(void) {
    ++sum;
    ++callbacks;
}

int main(void) {
    debug_init_emulog();
    show_vi_color_bars();
    debugf("MR64 BEGIN VI callback\n");
    register_VI_handler(on_vi);
    set_VI_interrupt(1, 2);
    while (callbacks < 120) {}
    set_VI_interrupt(0, 2);
    unregister_VI_handler(on_vi);
    const unsigned count = callbacks;
    debugf("MR64 VI callbacks=%u sum=%u\n", count, (unsigned)sum);
    debugf("MR64 DONE %s VI callback\n", sum == count ? "ok" : "fail");
    for (;;) {}
}
