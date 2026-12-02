#pragma once
// Mupen64Plus FZ builds only. FZ's GlideN64, Glide64, Gln64 and Rice profiles
// draw with the host GPU and never write the game's RDP output back to RDRAM,
// so this game's frames stay black (its RSP work still runs through FZ's LLE
// fallback). At startup, fill a small surface through the RDP and read it
// back. If the RSP never answers or the fill never reaches RDRAM, draw a plain
// setup message with the CPU alone and stay there; such plugins still show
// CPU-written framebuffers.
#include <libdragon.h>

#ifdef LIBDRAGON_MR64_FZ_COMPAT
static inline bool fz_rdp_reaches_rdram(void) {
    rspq_init();
    rspq_syncpoint_t sync = rspq_syncpoint_new();
    rspq_flush();
    uint32_t start = get_ticks_ms();
    while (!rspq_syncpoint_check(sync)) {
        if (get_ticks_ms() - start > 500) return false;
        rspq_flush();
    }
    rdpq_init();
    surface_t probe = surface_alloc(FMT_RGBA16, 16, 4);
    uint16_t *px = (uint16_t *)UncachedAddr(probe.buffer);
    for (int i = 0; i < 16 * 4; ++i) px[i] = 0;
    data_cache_hit_writeback_invalidate(probe.buffer, 16 * 4 * 2);
    rdpq_attach(&probe, NULL);
    rdpq_set_mode_fill(color_from_packed16(0xF83F));
    rdpq_fill_rectangle(0, 0, 16, 4);
    rdpq_detach();
    sync = rspq_syncpoint_new();
    rspq_flush();
    start = get_ticks_ms();
    while (!rspq_syncpoint_check(sync)) {
        if (get_ticks_ms() - start > 500) break;
        rspq_flush();
    }
    wait_ms(20);
    bool ok = px[0] == 0xF83F && px[16 * 4 - 1] == 0xF83F;
    surface_free(&probe);
    return ok;
}

static inline void fz_profile_hint(void) {
    if (fz_rdp_reaches_rdram()) return;
    static const char *lines[] = {
        "MONTEZUMA'S RETURN!",
        "",
        "This emulator profile cannot",
        "run this game.",
        "",
        "In Mupen64Plus FZ:",
        "1. Exit (Android Back > Exit)",
        "2. Tap the game > Settings >",
        "   Emulation profile >",
        "   Software-Renderer",
        "3. Tap the game > Start",
        "",
        "GlideN64, Glide64, Gln64 and",
        "Rice cannot draw new N64",
        "homebrew games.",
    };
    const uint32_t bg = graphics_make_color(24, 16, 8, 255);
    const uint32_t gold = graphics_make_color(255, 200, 80, 255);
    const uint32_t white = graphics_make_color(240, 240, 240, 255);
    for (;;) {
        surface_t *fb = display_get();
        graphics_fill_screen(fb, bg);
        for (unsigned i = 0; i < sizeof lines / sizeof lines[0]; ++i) {
            graphics_set_color(i == 0 ? gold : white, 0);
            graphics_draw_text(fb, 40, 40 + 10 * (int)i, lines[i]);
        }
        display_show(fb);
    }
}
#else
static inline void fz_profile_hint(void) {}
#endif
