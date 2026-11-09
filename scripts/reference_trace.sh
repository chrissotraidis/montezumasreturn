#!/usr/bin/env bash
# Sample the original game process without attaching a debugger or sending input.
set -euo pipefail

repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
work="$repo/local/reference"
export CX_BOTTLE_PATH="$work/bottles"
export MR_REFERENCE_SAMPLE_MS="${MR_REFERENCE_SAMPLE_MS:-5000}"
cx="${MR_CROSSOVER_APP:-/Applications/CrossOver.app}/Contents/SharedSupport/CrossOver/bin"
llvm="${MR_REFERENCE_LLVM:-/opt/homebrew/opt/llvm@18}/bin"
stage="$CX_BOTTLE_PATH/monte-us-reference/drive_c/Montezuma/wmonte.exe"

if [[ "${1:-}" == --help ]]; then
    cat <<'USAGE'
Usage: scripts/reference_trace.sh > local/reference/live.csv

Requires a running original US game in the project CrossOver bottle and
LLVM with clang, llvm-dlltool and lld-link. MR_REFERENCE_SAMPLE_MS selects
100–60000 milliseconds (default 5000). MR_REFERENCE_LLVM selects LLVM root.
USAGE
    exit 0
fi
[[ $# == 0 ]] || { echo "Unexpected argument: $1" >&2; exit 2; }
for tool in "$cx/wine" "$llvm/clang" "$llvm/llvm-dlltool" "$llvm/lld-link"; do
    [[ -x "$tool" ]] || { echo "Missing tool: $tool" >&2; exit 1; }
done
[[ -f "$stage" ]] || { echo "Start the reference with scripts/reference_crossover.sh" >&2; exit 1; }
hash="$(shasum -a 256 <"$stage")"
[[ "${hash%% *}" == 14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b ]] ||
    { echo "Unknown reference EXE; the telemetry addresses are version-specific" >&2; exit 1; }

tmp="$(mktemp -d "$work/trace-probe.XXXXXX")"
trap 'rm -rf -- "$tmp"' EXIT
cat >"$tmp/kernel32.def" <<'DEF'
LIBRARY kernel32.dll
EXPORTS
CreateToolhelp32Snapshot@8
Process32FirstW@8
Process32NextW@8
OpenProcess@12
ReadProcessMemory@20
CloseHandle@4
GetLastError@0
GetEnvironmentVariableA@12
GetTickCount64@0
Sleep@4
ExitProcess@4
DEF
cat >"$tmp/msvcrt.def" <<'DEF'
LIBRARY msvcrt.dll
EXPORTS
printf
fflush
DEF
"$llvm/llvm-dlltool" -m i386 -k -d "$tmp/kernel32.def" -l "$tmp/kernel32.lib"
"$llvm/llvm-dlltool" -m i386 -d "$tmp/msvcrt.def" -l "$tmp/msvcrt.lib"
"$llvm/clang" -target i686-pc-windows-msvc -ffreestanding -fno-stack-protector \
    -O2 -Wall -Wextra -Werror -c "$repo/scripts/reference_win32_probe.c" -o "$tmp/probe.obj"
"$llvm/lld-link" /entry:mainCRTStartup /subsystem:console /safeseh:no /nodefaultlib \
    "/out:$tmp/reference-probe.exe" "$tmp/probe.obj" "$tmp/kernel32.lib" "$tmp/msvcrt.lib"
win_exe="Z:$(printf '%s' "$tmp/reference-probe.exe" | tr / '\\')"
"$cx/wine" --bottle monte-us-reference --no-gui --cx-app "$win_exe"
