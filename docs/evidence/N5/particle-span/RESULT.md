# Temple sparse particle traversal

20 November 2026. Branch `codex/n64-temple-particle-span` from `feaea22`.
**Final verification passes.** This improves one local slowdown; FLEX remains
below 30 fps and owner/full-game N5 acceptance remains open.

## Cause and change

The FLEX burst repeatedly scanned all 1,024 particle slots during ten physics
substeps and during drawing/model membership. Retained subsystem windows
identified approximately 6.085 ms/tick of particle work in the slow interval.
The previous profiler did not attribute particles and factories separately.

A derived `extent` records one past the highest occupied slot. Births retain
the original lowest-free-slot selection, RNG and order. Expiry trims only the
empty tail after integration; holes keep their original positions. Physics
still performs all ten substeps with the same forces/collision functions.
Simulation, tracing, drawing and model membership use the bound. Capacity,
allocation/matrix stride, asset identity and SV05 bytes are unchanged. Clear,
restart and snapshot restore reset the derived bound.

Profile schema 2 adds named particle/factory sections. The gate requires both;
legacy fourteen-section reports remain identified as schema 1. Unknown schemas
and missing current sections fail. Frame-rate/completion/memory gates are unchanged.

## Verified results

- All 97 host tests pass. Sparse-pool tests exercise holes, expiry, reuse,
  clear/restart and snapshot clearing of the bound. Profiler tests cover
  current/legacy schema and missing/unknown sections.
- A private old/new host differential compares 6,000 synthetic ticks at capacity
  1,024: every particle slot, emitter clock/RNG, counter and callback order
  matches. It exercises 4,544 holes, 743 tail shrinks, 1,226 empty states and
  peak 10. Callback hash: 748755218255299419.
- The bounded N64 experiment has 6,001 identical route states. Expanded timing
  records particle average 6,084.994 to 3,457.974 us/tick over FLEX inputs
  4,000–5,000; its approximate interval rate improves 22.15 to 25.73 fps.
- The final full AV route has **26,529 byte-identical states** to candidate 7,
  zero position error, and matching native room/score/kill/life order/recovery.
  **All 13,483 submitted frames complete at 30.661359 fps**, with four retained
  waits. Footprint is **5,937,152 / 8,388,608 bytes**, including 65,536 reserved
  stack bytes. All sixteen CPU sections pass.
- Actual AI counters: 14,145,536 frames, peak 19,080, RMS 1,690.691, zero clips
  and underruns, and zero mismatches in 30,720 cached-PCM audit samples.
  Opening/enemy/boss/exit images were inspected and are pixel-identical.
- The final full-build FLEX submitted-frame window improves **21.561085 to
  24.502497 fps**. Use this figure for the final source, rather than the shorter
  diagnostic's 25.73 fps. Up to three frames can be in flight at boundaries;
  these interval rates are approximate. Later pacing catches up, so the
  whole-route average changes only from 30.655668 to 30.661359 fps.
- All seven baseline ROMs complete. N2/N2b/N2c have no falls and worst frames
  **31.100 / 30.577 / 29.481 ms**, below the unchanged 33.430-ms gate. N3 accepted
  routes pass 5/5; whole-recording host 63/125 remains diagnostic.
- The first legacy object walk reached its 240-second host wall allowance while
  advancing: its 4,113-state prefix matches. The identical ROM completes under
  a 600-second allowance in 291.26 seconds, with all **5,013 states identical**.
  No falls; average 27.869 ms / worst **54.940 ms** retains its diagnostic status.
  The original timeout and recovery hash are preserved.
- Deterministic conversion passes. Synthetic rendering passes 8 clipping/range,
  6 model-pose, 36 HUD and 24 adjacent-room cases. Allocation pulse passes.
  Ordinary live early/steady rates are **30.523508 / 31.259675 fps**, queues drained.
- Pause/restart/save/load and private media/failure fixtures pass. An older
  earned Pak restores in a fresh process and completes **2,529 matching states**;
  its copied bytes remain identical to the untouched source checkpoint.
- The wider ordinary-input replay completes with matching states and **502
  identical captured poses**. Every complete 320x240 RGB buffer is pixel-identical
  to the prior inspected rendering slice. Direct whole-frame audit finds **zero
  exposed magenta pixels**, including viewport borders. No camera/player placement
  or extra simulation/draw ticks supply this evidence. Capture timing is not
  used as performance evidence.

Draw worst is **61.213 ms** at input 17,058 (previous slice 58.531 ms); scene
worst is 46.508 ms. This slice does not establish a worst-frame improvement.
Particle worst remains **20.113 ms** at input 4,633. Local bursts, transitions,
AI/contact approximations, owner controls/listening and wider exploration remain
polishing work. Secondary emulators/hardware and full N5 retain their own status.

## Reproduction and provenance

`bash scripts/n64/temple.sh <fresh-label> n4_av_pipeline` exercises the final
normal route and new timing schema. Use `check.sh`, `controls.sh` and `pak.sh`
for their documented gates. Private final diagnostics are in
`build/n64/diagnostics/temple-particle-span-20261120-1/`; aggregate logs are
`build/n64/temple-particle-span-validation.log` and
`build/n64/temple-particle-span-resume.log`. Queue 84190 is terminal 1 solely
for the host timeout; continuation 49398 is terminal 0. `baseline-audit.json`
records all recovered cases. `source.json` verifies **608 unchanged code/tool/
test files**, and the private capture engine's original files also match.
`image-comparison.json`, `whole-frame-coverage.json` and
`final-verification.json` record the final 502-view proof. Full replay/Pak/media
artifacts are separate from the earlier bounded experiments.

The private capture run allows 1,800 host seconds; its prior baseline took
593.45 seconds and the host was under heavier load during this continuation.
This changes the harness's waiting allowance, not gameplay duration or any
emulated timing, frame-rate, memory or completion gate.

## Rejected controls

Private `temple-flex-profile-20261120-*` runs 1/6 establish attribution; run 7
uses the bound. Run 2 removes the post-draw audio call: 22.02 to 22.28 fps is
insufficient, so it was not adopted. Run 4 retains warm payloads: lower I/O but
21.49 fps does not improve FLEX, so it was not adopted. Run 3 stops on an old
prune assertion; run 5 is stopped after an instrumentation preparation guard
rejects ambiguous replacement. Neither supplies a pass. No source disc or
audited extraction was changed; builds/traces/captures remain ignored.


## Packaged candidate

Candidate 8 is built from clean source `b7c9f13` and recorded in PR #64.
All 573 package source hashes match the validated source. Its 4,915,200-byte
ROM SHA-256 is `cba53505ee339f277b6600b34426b0ac3c003350836c82e3eccbbe0171594609`.
The actual GUI renders NGCAVE at 0:14 after a reload; first automated observation
was black, so startup/focus remains a rough edge. The owned process exits
normally. Physical controls/listening and owner acceptance remain open.
No test/emulator process remains running. Candidates 7/6 are preserved.
