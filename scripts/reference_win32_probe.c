/* Read-only telemetry for the original V1.29W process in the reference bottle.
 * Build as a Win32 console EXE; no Windows SDK or game code is linked.
 */
#include <stddef.h>
#include <stdint.h>

#define IMPORT __declspec(dllimport)
#define WINAPI __stdcall
typedef void *handle_t;
typedef int32_t bool_t;

typedef struct {
    uint32_t size, usage, pid;
    uintptr_t heap;
    uint32_t module, threads, parent;
    int32_t priority;
    uint32_t flags;
    uint16_t exe[260];
} process_entry_t;

IMPORT handle_t WINAPI CreateToolhelp32Snapshot(uint32_t, uint32_t);
IMPORT bool_t WINAPI Process32FirstW(handle_t, process_entry_t *);
IMPORT bool_t WINAPI Process32NextW(handle_t, process_entry_t *);
IMPORT handle_t WINAPI OpenProcess(uint32_t, bool_t, uint32_t);
IMPORT bool_t WINAPI ReadProcessMemory(handle_t, const void *, void *, size_t, size_t *);
IMPORT bool_t WINAPI CloseHandle(handle_t);
IMPORT uint32_t WINAPI GetLastError(void);
IMPORT uint32_t WINAPI GetEnvironmentVariableA(const char *, char *, uint32_t);
IMPORT uint64_t WINAPI GetTickCount64(void);
IMPORT void WINAPI Sleep(uint32_t);
IMPORT void WINAPI ExitProcess(uint32_t);
IMPORT int __cdecl printf(const char *, ...);
IMPORT int __cdecl fflush(void *);

/* Freestanding COFF metadata normally provided by the C runtime startup. */
int _fltused;

static int is_game(const uint16_t *name) {
    static const char expected[] = "wmonte.exe";
    for (unsigned i = 0; i < sizeof(expected); ++i) {
        unsigned ch = name[i];
        if (ch >= 'A' && ch <= 'Z')
            ch += 'a' - 'A';
        if (ch != (unsigned char)expected[i])
            return 0;
    }
    return 1;
}

static uint32_t find_game(void) {
    handle_t snap = CreateToolhelp32Snapshot(2, 0); /* TH32CS_SNAPPROCESS */
    if (snap == (handle_t)(intptr_t)-1)
        return 0;
    process_entry_t entry;
    entry.size = sizeof(entry);
    uint32_t found = 0;
    if (Process32FirstW(snap, &entry)) {
        do {
            if (is_game(entry.exe)) {
                if (found != 0) {
                    found = 0; /* Don't read an ambiguous process. */
                    break;
                }
                found = entry.pid;
            }
        } while (Process32NextW(snap, &entry));
    }
    CloseHandle(snap);
    return found;
}

static int read_exact(handle_t game, uint32_t address, void *dst, size_t size) {
    size_t got;
    return ReadProcessMemory(game, (const void *)(uintptr_t)address, dst, size, &got) &&
           got == size;
}

static unsigned capture_ms(void) {
    char value[16];
    const unsigned n = GetEnvironmentVariableA("MR_REFERENCE_SAMPLE_MS", value, sizeof(value));
    if (!n || n >= sizeof(value))
        return 5000;
    unsigned duration = 0;
    for (unsigned i = 0; i < n; ++i) {
        if (value[i] < '0' || value[i] > '9' || duration > 60000)
            return 5000;
        duration = duration * 10 + (unsigned)(value[i] - '0');
    }
    return duration >= 100 && duration <= 60000 ? duration : 5000;
}

void __cdecl mainCRTStartup(void) {
    const uint32_t pid = find_game();
    if (!pid) {
        printf("Expected one original wmonte.exe in this bottle.\n");
        ExitProcess(1);
    }
    handle_t game = OpenProcess(0x0010u | 0x1000u, 0, pid); /* VM_READ | QUERY_LIMITED_INFORMATION */
    if (!game) {
        printf("OpenProcess failed for Win32 PID %u: %u\n", pid, GetLastError());
        ExitProcess(1);
    }
    const unsigned duration = capture_ms();
    const uint64_t origin = GetTickCount64();
    unsigned rows = 0;
    printf("elapsed_ms,tick,stage_seconds,sim_dt,next_dt,player_x,player_y,player_z,yaw,pitch,locomotion\n");
    do {
        uint32_t tick, check, player;
        float xyz[3], yaw, pitch, seconds, dt, next_dt;
        uint8_t locomotion;
        if (read_exact(game, 0x00714b58u, &tick, sizeof(tick)) &&
            read_exact(game, 0x00714ebcu, &player, sizeof(player)) &&
            player >= 0x10000u && player <= 0xfffff000u &&
            read_exact(game, player + 0x2f1u, xyz, sizeof(xyz)) &&
            read_exact(game, player + 0x168u, &locomotion, sizeof(locomotion)) &&
            read_exact(game, 0x006fdc88u, &yaw, sizeof(yaw)) &&
            read_exact(game, 0x006fdc84u, &pitch, sizeof(pitch)) &&
            read_exact(game, 0x00794ab0u, &seconds, sizeof(seconds)) &&
            read_exact(game, 0x00714b9cu, &dt, sizeof(dt)) &&
            read_exact(game, 0x00714b4cu, &next_dt, sizeof(next_dt)) &&
            read_exact(game, 0x00714b58u, &check, sizeof(check)) && tick == check) {
            printf("%llu,%u,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%u\n",
                   (unsigned long long)(GetTickCount64() - origin), tick, seconds,
                   dt, next_dt, xyz[0], xyz[1], xyz[2], yaw, pitch, (unsigned)locomotion);
            ++rows;
        }
        fflush(0);
        Sleep(20);
    } while (GetTickCount64() - origin < duration);
    CloseHandle(game);
    ExitProcess(rows ? 0 : 2);
}
