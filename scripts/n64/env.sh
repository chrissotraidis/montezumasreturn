# Shared paths for the N64 scripts. Source this file; do not run it.
mr64_repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
export N64_INST="${N64_INST:-$mr64_repo/local/n64/sdk}"
export T3D_INST="${T3D_INST:-$mr64_repo/ref/tiny3d}"
export PATH="$N64_INST/bin:$PATH"
mr64_ares="${MR64_ARES:-/Applications/ares.app/Contents/MacOS/ares}"
mr64_rom_dir="$mr64_repo/build/n64/rom"

# Reproducible private opening for the authored-death campaign fixtures.
mr64_opening_sha=463c6ff88f22acfe65ac4cb47e385c6e75d21f8de40302ad6302e021c8907947
mr64_campaign_opening() {
    local recording="${MR64_TEMPLE_OPENING:-$mr64_repo/build/n64/inputs/temple-opening.bin}"
    [[ $recording = /* ]] || recording="$mr64_repo/$recording"
    if [[ ! -f $recording ]]; then
        bash "$mr64_repo/scripts/n64/factory_opening.sh" "$recording" >&2 || return 1
    fi
    local digest
    digest="$(shasum -a 256 "$recording" | cut -d' ' -f1)"
    [[ $digest == "$mr64_opening_sha" ]] || { echo "Unexpected Temple opening hash: $digest" >&2; return 1; }
    printf '%s\n' "$recording"
}
