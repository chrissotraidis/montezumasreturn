#include "bars.h"

void _start(void) {
    volatile uint32_t *const marker = (volatile uint32_t *)0xa0200000;
    show_vi_color_bars();
    marker[0] = 0x4d523634;
    for (uint32_t i = 0;; ++i) marker[1] = i;
}
