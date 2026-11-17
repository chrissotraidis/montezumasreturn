#!/usr/bin/env bash
# Decompile original functions for study: scripts/n64/decompile.sh <name> <hex>...
# or list string references: MR64_GHIDRA_SCRIPT=FindStringRefs.java scripts/n64/decompile.sh <name> <word>...
# Writes local/n64/decomp/<name>.c (game-derived; stays in local/).
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
name="$1"; shift
ghidra="$mr64_repo/local/audit-tools/ghidra_11.1.2_PUBLIC"
project="$mr64_repo/local/audit-ghidra/wmonte-map-v3.project"
out="$mr64_repo/local/n64/decomp"
mkdir -p "$out"
export JAVA_HOME="${JAVA_HOME:-/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home}"
"$ghidra/support/analyzeHeadless" "$project" Montezuma -process -noanalysis -readOnly \
    -scriptPath "$mr64_repo/scripts/n64/ghidra" \
    -postScript "${MR64_GHIDRA_SCRIPT:-DecompileFunctions.java}" "$out/$name.c" "$@" >"$out/$name.log" 2>&1 ||
    { tail -20 "$out/$name.log" >&2; exit 1; }
wc -l "$out/$name.c"
