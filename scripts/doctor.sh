#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-macos}" in
    ios|macos) target=${1:-macos} ;;
    *) echo "Usage: $0 [macos|ios]" >&2; exit 2 ;;
esac
[[ $(uname -s) == Darwin && $(uname -m) == arm64 ]] || { echo "Build on an Apple Silicon Mac." >&2; exit 1; }
uname -m
sw_vers
xcode-select -p
xcodebuild -version
xcrun --sdk macosx --show-sdk-path
if [[ "$target" == ios ]]; then
    xcrun --sdk iphoneos --show-sdk-path || { echo "Install the iOS platform in Xcode Settings." >&2; exit 1; }
    rustup which cargo || { echo "Install Rust with rustup.rs, then open a new Terminal." >&2; exit 1; }
fi
for tool in cmake ninja cargo 7zz git; do
    command -v "$tool" || { echo "Missing: $tool"; exit 1; }
done
if command -v brew >/dev/null; then
    bison_prefix="$(brew --prefix bison)"
    [[ ! -x "$bison_prefix/bin/bison" ]] || export PATH="$bison_prefix/bin:$PATH"
fi
bison_line=$(bison --version | sed -n '1p')
[[ ${bison_line##* } =~ ^([0-9]+) && ${BASH_REMATCH[1]} -ge 3 ]] || {
    echo "The Apple build needs Bison 3 or later. Run brew install bison." >&2; exit 1;
}
echo "$bison_line"
if [[ -n ${GHIDRA_JAVA_HOME:-} ]]; then javac="$GHIDRA_JAVA_HOME/bin/javac"
elif [[ -x /opt/homebrew/opt/openjdk@17/bin/javac ]]; then javac=/opt/homebrew/opt/openjdk@17/bin/javac
else javac=javac; fi
java_version=$("$javac" -version 2>&1) || java_version=
[[ "$java_version" =~ ^javac[[:space:]]+([0-9]+) && ${BASH_REMATCH[1]} -ge 17 ]] || {
    echo "Install openjdk@17 with Homebrew or set GHIDRA_JAVA_HOME to your JDK 17." >&2; exit 1;
}
echo "$java_version"
py=${MONTE_PYTHON:-python3}
if ! "$py" -c 'import tomllib' 2>/dev/null; then py=python3.13; fi
"$py" -c 'import tomllib' 2>/dev/null || { echo "Install python@3.13 with Homebrew." >&2; exit 1; }
cmake --version | sed -n '1p'
cargo --version
"$py" scripts/inventory_inputs.py
