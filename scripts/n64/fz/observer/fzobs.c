// Observe a ROM running on the stock Mupen64Plus FZ core and RSP plugin.
// Usage: MR64_CPU=2 MR64_RSP=libmupen64plus-rsp-parallel.so MR64_SECONDS=12 \
//        MR64_WATCH=name:addr,... ./fzobs rom.z64
#include "m64p_frontend.h"
#include "m64p_common.h"
#include "m64p_config.h"
#include "m64p_debugger.h"
#include <dlfcn.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

static atomic_int ended;
static char names[32][48];
static uint32_t addrs[32];
static int nwatch;

static void print_watch(volatile uint32_t *ram) {
    for (int i = 0; ram && i < nwatch; i++)
        fprintf(stderr, " %s=%08x", names[i], ram[(addrs[i] & 0x7fffff) / 4]);
}

// MR64_TRAP=addr: poll one RDRAM word and report the first change.
static void *trap(void *unused) {
    (void)unused;
    uint32_t addr = (uint32_t)strtoul(getenv("MR64_TRAP"), NULL, 16) & 0x7ffffc;
    volatile uint32_t *ram = NULL;
    while (!atomic_load(&ended) && !(ram = DebugMemGetPointer(M64P_DBG_PTR_RDRAM))) usleep(1000);
    uint32_t first = 0; int armed = 0;
    while (!atomic_load(&ended)) {
        uint32_t v = ram[addr / 4];
        if (!armed && v) { first = v; armed = 1; fprintf(stderr, "trap armed %08x=%08x\n", addr, v); }
        else if (armed && v != first) {
            volatile uint32_t *pc = DebugGetCPUDataPtr(M64P_CPU_PC);
            fprintf(stderr, "trap hit %08x: %08x -> %08x pc=%08x", addr, first, v, pc ? *pc : 0);
            print_watch(ram);
            fputc('\n', stderr);
            for (int i = -8; i < 24; i += 4)
                fprintf(stderr, "  %08x: %08x %08x %08x %08x\n", 0x80000000 | (addr + i * 4),
                        ram[addr / 4 + i], ram[addr / 4 + i + 1], ram[addr / 4 + i + 2], ram[addr / 4 + i + 3]);
            break;
        }
        usleep(100);
    }
    return NULL;
}

static void parse_watch(void) {
    const char *w = getenv("MR64_WATCH");
    if (!w) return;
    char *copy = strdup(w), *save = NULL;
    for (char *tok = strtok_r(copy, ",", &save); tok && nwatch < 32; tok = strtok_r(NULL, ",", &save)) {
        char *colon = strchr(tok, ':');
        if (!colon) continue;
        *colon = 0;
        snprintf(names[nwatch], sizeof names[0], "%s", tok);
        addrs[nwatch++] = (uint32_t)strtoul(colon + 1, NULL, 16);
    }
    free(copy);
}

static void *observe(void *unused) {
    (void)unused;
    int seconds = getenv("MR64_SECONDS") ? atoi(getenv("MR64_SECONDS")) : 10;
    for (int tick = 0; tick < seconds * 4; tick++) {
        usleep(250000);
        if (atomic_load(&ended)) break;
        volatile uint32_t *ram = DebugMemGetPointer(M64P_DBG_PTR_RDRAM);
        volatile uint32_t *pc = DebugGetCPUDataPtr(M64P_CPU_PC);
        volatile uint32_t *cp0 = DebugGetCPUDataPtr(M64P_CPU_REG_COP0);
        fprintf(stderr, "t=%.2f pc=%08x", (tick + 1) / 4.0, pc ? *pc : 0);
        if (cp0) fprintf(stderr, " cause=%08x epc=%08x sr=%08x", cp0[13], cp0[14], cp0[12]);
        print_watch(ram);
        fputc('\n', stderr);
    }
    CoreDoCommand(M64CMD_STOP, 0, NULL);
    return NULL;
}

static void report(void *context, int level, const char *message) {
    (void)context;
    fprintf(stderr, "core %d %s\n", level, message);
}

int main(int argc, char **argv) {
    if (argc < 2) return 1;
    parse_watch();
    void *core = dlopen("libmupen64plus-core.so", RTLD_NOW | RTLD_GLOBAL);
    if (!core) { fprintf(stderr, "core: %s\n", dlerror()); return 8; }
    ptr_CoreStartup startup_core = (ptr_CoreStartup)dlsym(core, "CoreStartup");
    ptr_CoreDoCommand docmd = (ptr_CoreDoCommand)dlsym(core, "CoreDoCommand");
    ptr_CoreAttachPlugin attach = (ptr_CoreAttachPlugin)dlsym(core, "CoreAttachPlugin");
    ptr_ConfigOpenSection opensec = (ptr_ConfigOpenSection)dlsym(core, "ConfigOpenSection");
    ptr_ConfigSetParameter setpar = (ptr_ConfigSetParameter)dlsym(core, "ConfigSetParameter");
    if (!startup_core || !docmd || !attach || !opensec || !setpar) return 10;
    if (startup_core(0x020104, ".", ".", NULL, report, NULL, NULL)) return 1;
    FILE *file = fopen(argv[1], "rb");
    struct stat st;
    if (!file || fstat(fileno(file), &st)) return 2;
    unsigned char *rom = malloc(st.st_size);
    if (!rom || fread(rom, 1, st.st_size, file) != (size_t)st.st_size) return 3;
    fclose(file);
    if (docmd(M64CMD_ROM_OPEN, st.st_size, rom)) return 4;
    free(rom);
    m64p_handle config;
    int mode = getenv("MR64_CPU") ? atoi(getenv("MR64_CPU")) : 2;
    if (opensec("Core", &config) || setpar(config, "R4300Emulator", M64TYPE_INT, &mode)) return 6;
    if (getenv("MR64_GFX")) {
        void *gfxlib = dlopen(getenv("MR64_GFX"), RTLD_NOW);
        if (!gfxlib) { fprintf(stderr, "gfx: %s\n", dlerror()); return 8; }
        ptr_PluginStartup gstart = (ptr_PluginStartup)dlsym(gfxlib, "PluginStartup");
        if (!gstart || gstart(core, NULL, report) || attach(M64PLUGIN_GFX, gfxlib)) return 11;
        fprintf(stderr, "attached gfx %s\n", getenv("MR64_GFX"));
    }
    if (getenv("MR64_INPUT")) {
        void *inlib = dlopen(getenv("MR64_INPUT"), RTLD_NOW);
        if (!inlib) { fprintf(stderr, "input: %s\n", dlerror()); return 8; }
        ptr_PluginStartup istart = (ptr_PluginStartup)dlsym(inlib, "PluginStartup");
        if (!istart || istart(core, NULL, report) || attach(M64PLUGIN_INPUT, inlib)) return 12;
        fprintf(stderr, "attached input %s\n", getenv("MR64_INPUT"));
    }
    if (getenv("MR64_AUDIO")) {
        void *alib = dlopen(getenv("MR64_AUDIO"), RTLD_NOW);
        if (!alib) { fprintf(stderr, "audio: %s\n", dlerror()); return 8; }
        ptr_PluginStartup astart = (ptr_PluginStartup)dlsym(alib, "PluginStartup");
        if (!astart || astart(core, NULL, report) || attach(M64PLUGIN_AUDIO, alib)) return 13;
        fprintf(stderr, "attached audio %s\n", getenv("MR64_AUDIO"));
    }
    const char *rspname = getenv("MR64_RSP") ? getenv("MR64_RSP") : "libmupen64plus-rsp-parallel.so";
    void *rsp = dlopen(rspname, RTLD_NOW);
    if (!rsp) { fprintf(stderr, "rsp: %s\n", dlerror()); return 8; }
    ptr_PluginStartup startup = (ptr_PluginStartup)dlsym(rsp, "PluginStartup");
    if (!startup || startup(core, NULL, report) || attach(M64PLUGIN_RSP, rsp)) return 9;
    fprintf(stderr, "attached %s cpu=%d\n", rspname, mode);
    pthread_t clock;
    if (pthread_create(&clock, NULL, observe, NULL)) return 7;
    pthread_t trapper;
    int trapping = getenv("MR64_TRAP") && !pthread_create(&trapper, NULL, trap, NULL);
    int result = docmd(M64CMD_EXECUTE, 0, NULL);
    atomic_store(&ended, 1);
    fprintf(stderr, "execute returned %d\n", result);
    pthread_join(clock, NULL);
    if (trapping) pthread_join(trapper, NULL);
    return 0;
}
