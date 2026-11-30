// NTSC framebuffer control. The CPU draws four bars without RSP or RDP commands.
#include <stdint.h>

void _start(void) {
    volatile uint32_t *const vi = (volatile uint32_t *)0xa4400000;
    volatile uint32_t *const pixels = (volatile uint32_t *)0xa0300000;
    volatile uint32_t *const marker = (volatile uint32_t *)0xa0200000;
    for (unsigned y = 0; y < 240; ++y) {
        for (unsigned x = 0; x < 320; ++x) {
            pixels[y * 320 + x] = x < 80 ? 0xff0000ff : x < 160 ? 0x00ff00ff :
                                  x < 240 ? 0x0000ffff : 0xffffffff;
        }
    }
    vi[1] = 0x00300000;  // framebuffer address
    vi[2] = 320;         // source width
    vi[3] = 2;           // interrupt line
    vi[5] = 0x03e52239;  // NTSC timing and burst settings
    vi[6] = 525;
    vi[7] = 3093;
    vi[8] = 0x0c150c15;
    vi[9] = (108u << 16) | 748;
    vi[10] = (35u << 16) | 515;
    vi[11] = (14u << 16) | 516;
    vi[12] = 512;
    vi[13] = 1024;
    vi[0] = 0x303;       // enable RGBA32 output after the image is ready
    marker[0] = 0x4d523634;
    for (uint32_t i = 0;; ++i) marker[1] = i;
}
