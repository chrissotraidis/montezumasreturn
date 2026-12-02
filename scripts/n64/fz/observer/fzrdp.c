// Headless RDP stand-in for diagnosing ROMs on the stock FZ core.
// It walks each submitted RDP command list and raises the DP interrupt on
// SYNC_FULL, as a real graphics plugin would. Nothing is rendered.
#include "m64p_plugin.h"
#include "m64p_common.h"
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static GFX_INFO gfx;
static unsigned long syncfulls;
static uint32_t seen[64];
static int nseen;
static uint32_t color_addr = 0xFFFFFFFF;
static unsigned long detached_draws;
static uint32_t som_hi, som_lo;
static unsigned long bad_fills;

static void note(uint32_t op, uint32_t w0, uint32_t w1) {
    uint32_t key = (op << 24) | (w1 & 0xFFFFFF);
    for (int i = 0; i < nseen; i++) if (seen[i] == key) return;
    if (nseen < 64) seen[nseen++] = key;
    fprintf(stderr, "rdp %s w0=%08x w1=%08x\n", op == 0x3F ? "color_image" : "z_image", w0, w1);
}

#define EXPORT __attribute__((visibility("default")))
EXPORT m64p_error PluginStartup(m64p_dynlib_handle h, void *ctx, void (*cb)(void *, int, const char *)) { (void)h; (void)ctx; (void)cb; return M64ERR_SUCCESS; }
EXPORT m64p_error PluginShutdown(void) { return M64ERR_SUCCESS; }
EXPORT m64p_error PluginGetVersion(m64p_plugin_type *type, int *version, int *api, const char **name, int *caps) {
    if (type) *type = M64PLUGIN_GFX;
    if (version) *version = 0x010000;
    if (api) *api = 0x020200;
    if (name) *name = "MR64 headless RDP";
    if (caps) *caps = 0;
    return M64ERR_SUCCESS;
}
EXPORT int InitiateGFX(GFX_INFO info) { gfx = info; return 1; }
EXPORT int RomOpen(void) { return 1; }
static unsigned long split_lists;
EXPORT void RomClosed(void) { fprintf(stderr, "headless rdp syncfulls=%lu detached_draws=%lu bad_fills=%lu split_lists=%lu\n", syncfulls, detached_draws, bad_fills, split_lists); }
EXPORT void ProcessDList(void) {}
static uint32_t cmd[44];
static uint32_t cmd_pos, cmd_len;

static uint32_t cmd_length(uint32_t op) {
    if (op >= 0x08 && op <= 0x0F)
        return 32 + ((op & 4) ? 64 : 0) + ((op & 2) ? 64 : 0) + ((op & 1) ? 16 : 0);
    if (op == 0x24 || op == 0x25) return 16;
    return 8;
}

static void handle(uint32_t *sync) {
    uint32_t w0 = cmd[0], w1 = cmd[1];
    uint32_t op = (w0 >> 24) & 0x3F;
    if (op == 0x3F || op == 0x3E) note(op, w0, w1);
    if (op == 0x3F) color_addr = w1 & 0xFFFFFF;
    if (op == 0x2F) {
        som_hi = w0; som_lo = w1;
        static uint32_t soms[32][2]; static int nsom;
        int found = 0;
        for (int i = 0; i < nsom; i++) if (soms[i][0] == w0 && soms[i][1] == w1) found = 1;
        if (!found && nsom < 32) { soms[nsom][0] = w0; soms[nsom][1] = w1; nsom++;
            fprintf(stderr, "rdp som %08x%08x cycle=%u zcmp=%u zupd=%u\n", w0, w1, (w0 >> 20) & 3, (w1 >> 4) & 1, (w1 >> 5) & 1); }
    }
    if ((op == 0x36 || (op >= 0x08 && op <= 0x0F)) && ((som_hi >> 20) & 3) == 3 && (som_lo & 0x30)) {
        if (bad_fills++ < 12)
            fprintf(stderr, "rdp fill-mode draw with z op=%02x som=%08x%08x w=%08x %08x color_image=%06x\n",
                    op, som_hi, som_lo, w0, w1, color_addr);
    }
    if (color_addr >= 0x800000 && ((op >= 0x08 && op <= 0x0F) || op == 0x24 || op == 0x25 || op == 0x36)) {
        if (detached_draws++ < 8) fprintf(stderr, "rdp draw while detached op=%02x w0=%08x w1=%08x\n", op, w0, w1);
    }
    if (op == 0x29) *sync = 1;
}

// Mirrors Angrylion Plus: a command may continue across DP_END updates.
EXPORT void ProcessRDPList(void) {
    uint32_t cur = (*gfx.DPC_CURRENT_REG & ~7u) >> 2, end = (*gfx.DPC_END_REG & ~7u) >> 2;
    int xbus = (*gfx.DPC_STATUS_REG & 1) != 0;
    uint32_t sync = 0;
    static uint32_t last_end; static int report_next;
    static int nlists;
    nlists++;
    uint32_t list_start = cur;
    if (report_next) { fprintf(stderr, "rdp   next list start=%06x end=%06x (prev end %06x) status=%08x\n", cur << 2, end << 2, last_end << 2, *gfx.DPC_STATUS_REG); report_next = 0; }
    if (end <= cur) {
        static int backwards;
        if (backwards++ < 6)
            fprintf(stderr, "rdp list end<=current: start=%06x current=%06x end=%06x status=%08x\n",
                    *gfx.DPC_START_REG, cur << 2, end << 2, *gfx.DPC_STATUS_REG);
        return;
    }
    while (cur < end) {
        uint32_t word = xbus ? ((uint32_t *)gfx.DMEM)[cur & 0x3ff] : ((uint32_t *)gfx.RDRAM)[cur & 0x1fffff];
        cur++;
        if (cmd_pos == 0) cmd_len = cmd_length((word >> 24) & 0x3F) / 4;
        cmd[cmd_pos++] = word;
        if (cmd_pos == cmd_len) {
            static int reported;
            if (!reported && ((cmd[0] >> 24) & 0x3F) == 0x3F && (cmd[1] & 0xFF000000)) {
                reported = 1;
                uint32_t at = cur - cmd_len;
                fprintf(stderr, "rdp FIRST GARBAGE list#%d start=%06x end=%06x cmd_at=%06x status=%08x\n",
                        nlists, list_start << 2, end << 2, at << 2, *gfx.DPC_STATUS_REG);
                for (uint32_t k = (at > list_start + 8 ? at - 8 : list_start); k < at + 4 && k < end; k += 2)
                    fprintf(stderr, "rdp   %06x: %08x %08x\n", k << 2, ((uint32_t *)gfx.RDRAM)[k & 0x1fffff], ((uint32_t *)gfx.RDRAM)[(k + 1) & 0x1fffff]);
            }
            handle(&sync); cmd_pos = 0;
        }
    }
    if (cmd_pos) {
        if (split_lists++ < 6) {
            fprintf(stderr, "rdp list ended mid-command at %06x op=%02x have=%u/%u words w0=%08x status=%08x\n",
                    end << 2, (cmd[0] >> 24) & 0x3F, cmd_pos, cmd_len, cmd[0], *gfx.DPC_STATUS_REG);
            report_next = 1;
        }
    }
    last_end = end;
    *gfx.DPC_START_REG = *gfx.DPC_CURRENT_REG = *gfx.DPC_END_REG;
    if (sync) {
        syncfulls++;
        *gfx.MI_INTR_REG |= 0x20;
        gfx.CheckInterrupts();
    }
}
EXPORT void ShowCFB(void) {}
EXPORT void UpdateScreen(void) {}
EXPORT void ViStatusChanged(void) {}
EXPORT void ViWidthChanged(void) {}
EXPORT void ChangeWindow(void) {}
EXPORT void MoveScreen(int x, int y) { (void)x; (void)y; }
EXPORT void ReadScreen2(void *dest, int *w, int *h, int front) { (void)dest; (void)front; if (w) *w = 0; if (h) *h = 0; }
EXPORT void SetRenderingCallback(void (*cb)(int)) { (void)cb; }
EXPORT void ResizeVideoOutput(int w, int h) { (void)w; (void)h; }
EXPORT void FBRead(unsigned int addr) { (void)addr; }
EXPORT void FBWrite(unsigned int addr, unsigned int size) { (void)addr; (void)size; }
EXPORT void FBGetFrameBufferInfo(void *p) { memset(p, 0, 6 * sizeof(int) * 4); }
