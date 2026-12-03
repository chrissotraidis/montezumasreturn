#!/usr/bin/env bash
set -euo pipefail
action=${1:?build or verify}
shift
exec "$(dirname -- "${BASH_SOURCE[0]}")/perfect_stage_cartridge.sh" "$action" cat "$@"
