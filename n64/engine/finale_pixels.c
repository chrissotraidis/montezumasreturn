// The ending is encoded at 320x192. The RSP fetches entire motion
// compensation blocks before replacing samples outside the picture edges.
#include <libdragon.h>

enum {
    FINALE_PITCH = 320,
    // A 16-pixel block, five fractional-pixel filter taps and DMA alignment.
    FINALE_GUARD = 21 * FINALE_PITCH + 32
};

void *finale_alloc_pixels(size_t bytes) {
    if (bytes > SIZE_MAX - 2 * FINALE_GUARD) return NULL;
    uint8_t *base = malloc_uncached(bytes + 2 * FINALE_GUARD);
    return base ? base + FINALE_GUARD : NULL;
}

void finale_free_pixels(void *pixels) {
    if (pixels) free_uncached((uint8_t *)pixels - FINALE_GUARD);
}
