#!/usr/bin/env bash
# Recreate the private PR #31 controller recording from source and the disc.
# This uses an isolated source archive, never the active checkout's asset/sim files.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
destination="${1:?new private replay filename}"
[[ $destination = /* ]] || destination="$mr64_repo/$destination"
[[ ! -e $destination ]] || { echo "Destination already exists: $destination" >&2; exit 1; }
scratch="$mr64_repo/build/n64/factory-opening-source-$(date +%Y%m%d-%H%M%S)"
[[ ! -e $scratch ]] || { echo "Scratch already exists: $scratch" >&2; exit 1; }
mkdir -p "$scratch"
git archive b64749e | tar -xf - -C "$scratch"
ln -s "$mr64_repo/local" "$scratch/local"
ln -s "$mr64_repo/ref" "$scratch/ref"
mkdir -p "$scratch/build/n64"
for name in ref music-cache effects-cache; do
    if [[ -d $mr64_repo/build/n64/$name ]]; then
        ln -s "$mr64_repo/build/n64/$name" "$scratch/build/n64/$name"
    fi
done
(
    export N64_INST="$scratch/local/n64/sdk"
    cd "$scratch"
    bash scripts/n64/assets.sh t1 > build/n64/assets.log
    bash scripts/n64/sim.sh build/n64/sim.log > build/n64/sim-build.log
    MR64_ENTITY_NAMES=SOUTHBRIDGE,NORTHBRIDGE MR64_EVENT_TRACE=1 \
        python3 n64/tools/sim_feedback.py fixtures.temple_n64 build/n64/temple.bin \
        --trace build/n64/host.csv --entities build/n64/host-entities.csv \
        --dt-from build/n64/ref/temple-complete-1/campaign.csv > build/n64/host.log 2>&1
    python3 n64/tools/check_campaign.py build/n64/ref/temple-full-2/campaign.csv build/n64/host.csv \
        --reference-entities build/n64/ref/temple-full-2/entities.csv \
        --actual-entities build/n64/host-entities.csv > build/n64/order.json
)
expected="$mr64_opening_sha"
actual="$(shasum -a 256 "$scratch/build/n64/temple.bin" | cut -d' ' -f1)"
[[ $actual == "$expected" ]] || {
    echo "FAIL historical controller recording differs ($actual); inspect $scratch/build/n64" >&2
    exit 1
}
mkdir -p "$(dirname -- "$destination")"
cp "$scratch/build/n64/temple.bin" "$destination"
echo "ok      regenerated private opening: $destination ($actual); source $scratch"
