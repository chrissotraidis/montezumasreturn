// Minimal input plugin: one standard controller with a Controller Pak.
// MR64_BUTTONS (hex) holds a constant button mask; default is none.
#include "m64p_plugin.h"
#include "m64p_common.h"
#include <stdlib.h>
#define EXPORT __attribute__((visibility("default")))
EXPORT m64p_error PluginStartup(m64p_dynlib_handle h, void *ctx, void (*cb)(void *, int, const char *)) { (void)h; (void)ctx; (void)cb; return M64ERR_SUCCESS; }
EXPORT m64p_error PluginShutdown(void) { return M64ERR_SUCCESS; }
EXPORT m64p_error PluginGetVersion(m64p_plugin_type *type, int *version, int *api, const char **name, int *caps) {
    if (type) *type = M64PLUGIN_INPUT;
    if (version) *version = 0x010000;
    if (api) *api = 0x020100;
    if (name) *name = "MR64 fixed input";
    if (caps) *caps = 0;
    return M64ERR_SUCCESS;
}
EXPORT void InitiateControllers(CONTROL_INFO info) {
    for (int i = 0; i < 4; i++) { info.Controls[i].Present = i == 0; info.Controls[i].RawData = 0; info.Controls[i].Plugin = PLUGIN_MEMPAK; }
}
// MR64_SCRIPT="start:len:mask,..." holds mask for len polls starting at poll
// number "start" (polls counted per GetKeys call on controller 0).
static unsigned long polls;
EXPORT void GetKeys(int control, BUTTONS *keys) {
    keys->Value = getenv("MR64_BUTTONS") ? (unsigned)strtoul(getenv("MR64_BUTTONS"), NULL, 16) : 0;
    if (control != 0) return;
    const char *s = getenv("MR64_SCRIPT");
    while (s && *s) {
        char *end;
        unsigned long start = strtoul(s, &end, 10); if (*end != ':') break;
        unsigned long len = strtoul(end + 1, &end, 10); if (*end != ':') break;
        unsigned long mask = strtoul(end + 1, &end, 16);
        if (polls >= start && polls < start + len) keys->Value |= (unsigned)mask;
        s = *end == ',' ? end + 1 : NULL;
    }
    polls++;
}
EXPORT void ControllerCommand(int control, unsigned char *command) { (void)control; (void)command; }
EXPORT void ReadController(int control, unsigned char *command) { (void)control; (void)command; }
EXPORT int RomOpen(void) { return 1; }
EXPORT void RomClosed(void) {}
EXPORT void SDL_KeyDown(int mod, int sym) { (void)mod; (void)sym; }
EXPORT void SDL_KeyUp(int mod, int sym) { (void)mod; (void)sym; }
