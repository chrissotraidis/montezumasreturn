# Prepared point-light source inputs

Status: **Verified on full Temple, Cat and Spikes.** Full N5 remains open
with 3/9 verified normal default-level exits. Candidate 23 is unchanged.

## Implementation and lifetime

Point shading repeated source-field checks for every vertex even after room
selection had validated the sources. A checked `light_batch_t` now borrows the
selected source array for the duration of the CPU draw. Preparation validates
count, kind, finite source fields and nonnegative intensity, committing the
context only on success. Callers keep the array immutable and alive until the
last shader call returns, and prepare it again after source changes.

The room renderer uses its local selected-source snapshot, with one preparation
when it needs to update cached contributions. Queued GPU commands reference
fenced output vertices; they do not retain the borrowed context. The batch adds
stack storage and uses the existing contribution cache and asset/snapshot formats.

The shader still checks each vertex, normal, material and response. Point sources
use a shared arithmetic core with the checked public API: finite deltas, facing,
early zero, distance-bit quantization, multiplication order and result checks.
Other source kinds retain their checked path. Existing public checked entry
points retain their input checks. Shader failures preserve cached contributions
and RGBA output when execution returns normally.

## Current evidence

Private artifacts are under `build/n64/diagnostics/cat-lava-20261122-1/`.

- All 178 host tests pass (`prepared-point-all-tests-1.log`). The batch probe
  covers 2,000 samples across five source kinds, cache masks, ordering/count,
  signed responses, invalid constructors, late shader rejection and the lazy
  zero-intensity/quantized-distance singularity.
- Actual MIPS `prepared-point-probe-ares-2` passes the normal batch probe.
- A separately compiled PR #104 shader from commit
  `2108347ac02de7f9b73a4d2b5e27b717d7f1f5e2` matches 10,000 seeded cases in
  success and RGBA (`prepared-point-differential-1.json`).
- Short A/B runs use the same 6,000 ordinary Temple inputs and byte-identical
  DFS payloads. Each retains **6,001 exact states / 3,099 completed frames**,
  passing audio counters, residency and the four fixed AV windows. All eight
  raw PNGs were inspected; four candidate images exactly match the baseline.
- Average scene CPU time improves **8,341.686 → 7,589.313 microseconds**,
  and draw submission **10,292.748 → 9,478.527 microseconds**. Worst draw
  increases slightly, **38,424 → 38,858 microseconds**. Both runs already pace
  near 31.256 fps; this comparison establishes CPU headroom, not a frame-rate gain.
  Measured footprint is 6,371,328 → 6,334,464 bytes. These short diagnostics
  fail the unchanged full-route frame-count and sampling-duration gates.

- Full Temple retains **26,526 exact states / 13,484 completed frames**,
  with all profile/audio/residency/strict AV and native event-order checks
  passing. Frame rate improves **30.308880 → 30.755802 fps**, worst draw
  **41.725 → 39.185 ms**, with the same **7,493,632-byte** measured footprint.
  All four raw PNGs were inspected and match the accepted PR #104 images.
  Average scene CPU time falls from 8,204.448 to 7,755.986 microseconds.

- Full Cat retains **35,886 exact states / 22,119 completed frames**, with
  passing profile/audio/residency and all 199 health receipts. Frame rate improves
  **30.716262 → 31.181213 fps**, worst draw **55.575 → 43.861 ms**, with the same
  **7,546,880-byte** measured footprint. All four inspected raw PNGs match PR #104.
  Its strict silent-opening AV failure remains. Comparable full-run windows
  improve 20.061132 → 21.612373 fps and 21.811369 → 23.773735 fps; both stay
  below 30 fps. These are full-Cat windows, distinct from the earlier prefix.

## Platform edge case and remaining work

An added extreme finite-coordinate test exposed a pre-existing N64 FPU trap:
subtracting negative FLT_MAX from positive FLT_MAX overflows before `isfinite`.
Both the candidate's checked API and the unmodified PR #104 checked shader trap,
including with zero intensity. The host instead returns failure. The extreme
rejection checks remain in the host probe; a separate original-shader ROM
records the N64 exception (`prepared-point-extreme-overflow-1.json`). The regular
ROM probe covers the bounded cases and constructor/shader rejection paths.
The implementation preserves the existing exception configuration.

Full Spikes retains **34,836 exact states / 24,394 completed frames**, with
passing profile/audio/residency/strict AV and 54 health receipts (49 required).
Its frame rate improves **30.923829 → 30.978328 fps**, with unchanged
**6,408,192-byte** measured footprint. All four inspected PNGs match PR #104.

Sustained/local-hitch performance,
whole-scene native fidelity, remaining campaign coverage and full N5 stay open.
