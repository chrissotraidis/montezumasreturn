# N4 animation playback

Playback/sampler slice passed on implementation `5b0faf2`; N4 remains
partial. Hypothesis: loading original KIP cubic position keys and
quaternion control keys into the node renderer will animate the existing
meshes without changing simulation outcomes. Pass checks: compare C
sampling against the independent Python decoder, capture live poses in
ares, and retain host/ROM parity plus native event order for Temple.

The first converter output contains 68 clips, 18 instance bindings and
597,452 bytes of key data. The C sampler matched 5,289 sampled poses from
the Python decoder within 3.5e-7 per matrix/position component (limit 1e-4).
The first ares run (`build/n64/campaign/kip-first`) completed the same
25,458 state rows with native event ordering. Heap: 3,115,640 bytes;
average logic 6,191 µs; average draw 8,696 µs, worst draw 29,023 µs.

## Visual diagnosis

The first KIP capture moved Gog's arms but left George inverted. VRX and
KIP render bases need row-to-column conversion. Applying that conversion
globally also changed the existing rest-mesh collision approximation:
the host route failed first at the eagle fight, then at HOLLY after a
controller experiment (`kip-row-vectors`, `kip-row-vectors-2`).

The next experiment applies the basis conversion in the node renderer's
input and quaternion output. The existing collision approximation retains
its separately traced behavior. Run: `build/n64/campaign/kip-render-bases`.
That run passed the complete 25,458-row parity and native event-order
checks. George is upright in frame 5,390, and Gog has a KIP hurt pose in
frame 11,844. The existing collision approximation was unchanged.
Heap: 3,115,640 bytes; logic average 6,240 µs / worst 17,329 µs; draw
average 8,698 µs / worst 28,879 µs. The sampler comparison again passed
all 5,289 samples within 3.5e-7 after the render-basis correction.

The campaign driver now records that sampler check in `animation.json`.
The baseline check compares all six binary bundles for repeatability,
including animation keys. `bash scripts/n64/check.sh kip-playback`
passed all baseline ROMs, five N3 routes and 63/125 host segments. The ten
format tests passed. To reproduce, use the environment in N64_RESUME and
run `bash scripts/n64/temple.sh <fresh-label>`; the driver writes sampler,
parity and native event results alongside captures, hashes and logs.

## Limits to check before the N4 audit

Actor clip roles are inferred from script clip names and current movement,
attack and stun states. Eagle FPS values come from its default-animation
script; 49 other clip rates currently use an explicit 30 FPS estimate.
The manifest lists these rates. GOG's UL skin binds to matching GL skeleton
suffixes. TGEORGE's 17 CLUB tracks have no corresponding model node and
are reported as unmatched rather than silently assigned to another part.
Exact AI animation selection/rates and the collision-basis difference
still need native comparison; sampler parity alone does not prove them.

All inputs, converted keys, ROMs, traces and captures remain ignored.
