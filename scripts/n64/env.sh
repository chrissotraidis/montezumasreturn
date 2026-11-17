# Shared paths for the N64 scripts. Source this file; do not run it.
mr64_repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
export N64_INST="${N64_INST:-$mr64_repo/local/n64/sdk}"
export T3D_INST="${T3D_INST:-$mr64_repo/ref/tiny3d}"
export PATH="$N64_INST/bin:$PATH"
mr64_ares="${MR64_ARES:-/Applications/ares.app/Contents/MacOS/ares}"
mr64_rom_dir="$mr64_repo/build/n64/rom"
