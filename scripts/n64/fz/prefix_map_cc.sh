#!/usr/bin/env bash
# Compiler prefix (libdragon's CCACHE hook) for the FZ cartridges. The FZ SDK
# is built inside each checkout, so its include paths would otherwise reach
# the cartridge's backtrace symbols and make builds differ by checkout path.
set -euo pipefail
compiler="$1"; shift
exec "$compiler" -ffile-prefix-map="${MR64_FZ_SDK:?}"=fz-sdk -ffile-prefix-map="${MR64_FZ_REPO:?}"=. "$@"
