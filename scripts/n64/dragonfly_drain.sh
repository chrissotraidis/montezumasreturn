#!/usr/bin/env bash
# Keep the original six-room probe entry point.
exec bash "$(dirname -- "${BASH_SOURCE[0]}")/dragonfly_water.sh" drain "$@"
