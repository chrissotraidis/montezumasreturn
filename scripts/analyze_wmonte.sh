#!/usr/bin/env bash
# Analyze the original retail PE and export private recomp-toolkit metadata.
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd -P)
ghidra=${GHIDRA_HOME:-"$repo/local/audit-tools/ghidra_11.1.2_PUBLIC"}
program=${1:-"$repo/local/retail-us/DATA/wmonte.exe"}
destination=${2:-"$repo/local/audit-ghidra/wmonte-map-v3"}
expected=14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b
test "$#" -le 2 || { echo "Usage: $0 [wmonte.exe [new map directory]]" >&2; exit 2; }
[[ -f "$program" ]] || { echo "Missing original executable: $program" >&2; exit 1; }
actual=$(shasum -a 256 < "$program" | cut -d ' ' -f 1)
[[ "$actual" == "$expected" ]] || { echo "Unsupported executable SHA-256: $actual" >&2; exit 1; }

destination=$(python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).resolve())' "$destination")
case "$destination" in
    "$repo"/local/*|"$repo"/build/*) ;;
    *) echo "Code maps must stay in local/ or build/" >&2; exit 2 ;;
esac
if [[ -e "$destination" || -e "${destination}.project" ]]; then
    echo "Select a new map directory: $destination" >&2
    exit 2
fi

if [[ -n ${GHIDRA_JAVA_HOME:-} ]]; then
    export PATH="$GHIDRA_JAVA_HOME/bin:$PATH"
elif [[ -x /opt/homebrew/opt/openjdk@17/bin/javac ]]; then
    export PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH"
elif ! javac -version >/dev/null 2>&1; then
    echo "Install an ARM64 JDK 17 and set GHIDRA_JAVA_HOME to it" >&2
    exit 2
fi

if [[ ! -x "$ghidra/support/analyzeHeadless" ]]; then
    if [[ -n ${GHIDRA_HOME:-} || -e "$ghidra" ]]; then
        echo "No analyzeHeadless at $ghidra/support/analyzeHeadless" >&2
        exit 2
    fi
    mkdir -p "$(dirname "$ghidra")"
    staging=$(mktemp -d "$(dirname "$ghidra")/ghidra-install.XXXXXX")
    trap 'rm -rf "$staging"' EXIT
    pin="$repo/third_party/deps.lock.json"
    archive_url=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["ghidra"]["archive_url"])' "$pin")
    archive_hash=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["ghidra"]["archive_sha256"])' "$pin")
    curl -fL --retry 2 "$archive_url" -o "$staging/archive.zip"
    printf '%s  %s\n' "$archive_hash" "$staging/archive.zip" | shasum -a 256 -c -
    bsdtar -xf "$staging/archive.zip" -C "$staging"
    mv "$staging/$(basename "$ghidra")" "$ghidra"
    rm -rf "$staging"
    trap - EXIT
fi

mkdir -p "${destination}.project"
"$ghidra/support/analyzeHeadless" "${destination}.project" Montezuma \
    -import "$program" -analysisTimeoutPerFile 180 -scriptPath "$repo/scripts/ghidra" \
    -postScript ExportMontezumaCodeMap.java "$destination" "$expected" \
    > "${destination}.project/headless.log" 2>&1
if [[ ! -f "$destination/metadata.txt" ]] || ! rg -Fxq 'status=complete' "$destination/metadata.txt"; then
    echo "Code-map export failed; see ${destination}.project/headless.log" >&2
    exit 1
fi
printf '%s\n' "$destination"
