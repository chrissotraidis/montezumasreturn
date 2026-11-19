# Earned T2 body appearances

Status: **PASS — both observed T2 appearance profiles, normal entry and ROM
restore; horizontal bull-ring rope and full T2/N5 remain open.** Based on
`3753680`, branch `codex/n64-t2-body-fade`, 19 November 2026.

## Supported behavior

The converter previously dropped BODY_FADEAWAY, leaving SKINKEY and BULLRING
disabled after their earned inventory gates. The two observed zero-delay
profiles now compile to the existing ENABLE action. Their authored
FADE_ATTRIBUTES triples are `(0, -.15, 0)` and `(0, -.5, 0)` respectively;
the authoring comment identifies the fields as delay, speed and unused.
Only these profiles are accepted. Positive speeds, nonzero delay/unused,
unobserved rates, malformed values and nonfinite values stay explicitly
reported as unhandled actions. This is bounded appearance support, not a
general opacity/tween implementation.

No production C engine behavior or save layout changes. Existing enabled
flags and path state carry the appearances through SV05. T2's asset ID
changes from `a5d6f6b7` to **`672c3cfd`**, rejecting incompatible old assets.
Only `events.bin` (two action-kind bytes, 0→2) and `saveid.bin` differ.
Seventeen bundles match byte-for-byte in a second fresh conversion.

Enabling SKINKEY also restores its authored collision, changing route timing.
The portable route now observes each return MCWEST hammer's position and
direction before crossing. A first host attempt without that observation was
swept off the walkway; it remains in
`build/n64/diagnostics/t2-body-appearance-full-20261119-1`. Controller waits
implement the crossing, not the appearance action. The public complete route
shares these hooks; the native fixture retains its existing behavior.

## Native reference

Fresh original native captures:

- `build/n64/ref/t2-native-body-fade-20261119-2`: ordinary native progression
  through ring consumption, rope capture and the opened bull door at tick
  28,078, stage 674.108032. This is a component reference, not a full campaign.
- `t2-native-body-fade-20261119-4` in the same directory: stops three game
  seconds after consumption. SKINKEY first active at 18,719; BULLRING at
  27,482. Both change immediately to active at their existing position/scale.
  The existing draw observer records 743 SKINKEY and 240 BULLRING callbacks:
  all pulse/depth 0/threshold 1 with draw scale `(1,1,1)`. Body scale remains
  1 for SKINKEY and .5 for BULLRING. No animated opacity or generic fade rule
  is inferred from these observations. Native `active` also reflects visibility;
  later offscreen inactivity does not establish a disable action.

Authored field audit: `build/n64/inventory/t2-body-fade-authored-20261119-2.json`.
Native summary: `t2-body-appearance-native-20261119-1.json` in that directory.
Activation-position comparison: `t2-body-appearance-activation-parity-20261119-1.json`;
maximum errors are **0.0000461 SKINKEY / 0.0000495 BULLRING** (host telemetry
has four decimal places). This compares activation positions, not complete
player trajectories. Independent native/portable score, damage and timing differ.
The first fresh native attempt used an incorrect anonymous-room observer
setting and failed the BEACH platform check; retain `t2-native-body-fade-20261119-1`.

## Actual cartridge evidence

Reproduce after the documented private SDK/environment setup:

```sh
bash scripts/n64/appearance.sh <fresh-label>
```

Final private run:
`build/n64/level-runs/t2-body-appearance-final-20261119-1`.

- **26,624 exact player states**; matching angular/vitals states;
  **186,368 inventory counts** and **159,744 target rows**. Six targets:
  SKINKEY, BULLRING, APPROACH, WATWHEEL, BULLMASK and BULLDOOR. All poses
  match within 0.000051, with exact enabled flags and complete tick coverage.
- SKEY 0→1 at 7,680→0 at **18,063**, enabling SKINKEY that same tick.
  HDKEY1 0→1→2→1→0; RING acquired at 19,391 and consumed at **26,598**,
  enabling BULLRING and setting the boss checkpoint. WATKEY is acquired at
  22,172 and consumed at 25,895 before reaching lower ENDOR.
- Actual **17,672-byte ROM save/reset/load/rewrite** on each activation tick.
  Both rewrites are byte-identical and the target remains enabled. Six host
  restores also pass. This is not a Controller Pak capacity proof: these
  T2 snapshots still exceed the unchanged 14,336-byte Pak limit.
- Ending ENDOR, stage 641.952393, checkpoint 1, 13,500 points, fifteen
  treasures, two lives/one death and health 0.9189. One normal return-maze
  death and BEACH recovery remain in the ordinary route.
- **All 45 captures inspected** in four contact sheets, including the
  inserted key/raised maze passage, both hammer crossings, ENDOR approach,
  newly visible bull ring and boss checkpoint. This probe ends before rope
  capture; it cannot establish an opened bull door.
- Audio: **13,460,480 frames**, peak 17,568, RMS 1441.5099, no clipping or
  underruns; 92,160 cached samples audited with zero mismatches.
- ROM **4,423,680 bytes**, SHA-256
  `973a8c3dadab2917b407362f2a4a8c87b48c600d4cc91f89043fab34946263ea`.
  Captured integration timings are diagnostic, not a completed-frame
  performance gate for T2.

## Regression and next requirement

**68 tests pass** (`build/n64/t2-body-appearance-tests-20261119-1.log`), including
synthetic full event compilation/target resolution and unsupported fade controls.
The appearance checker passes its unchanged capture and rejects six intentional
faults: missing/duplicate target, disabled earned ring, nonfinite pose, missing
snapshot and missing inventory row. Report:
`build/n64/diagnostics/t2-body-appearance-checker-faults-20261119-1/report.json`.

Fresh Temple's fifteen bundles match the accepted AV run's recorded hashes;
T2X's fourteen bundles match its accepted export. Their save IDs remain
`73e7bfc3` / `6fd90909`. Audit:
`build/n64/inventory/t2-body-appearance-assets-20261119-1.json`.
Production C/save code is unchanged, so Temple's accepted 26,529-state AV,
30.3650486 completed fps / 5,638,144-byte footprint, Pak writer/fresh reader
and controls/media proofs from the swimming slice are reused at that scope.

The canonical full host attempt `t2-body-appearance-public-full-20261119-1`
shares the component's complete input/state prefix (audit
`t2-body-appearance-full-prefix-20261119-1.json` under the inventory directory).
It now consumes RING,
activates APPROACH/BULLRING and reaches the bull nose, but misses rope capture
at 26,858 fixture ticks. The converter currently emits its child rope at
local coordinates as though it were a fixed vertical world-space rope.
Native uses a parented **horizontal** segment, gravity and separate across/
along damping; the current Temple rope controller does not represent it.
Continue that normal rope requirement using native capture 2's successful
capture window (first locomotion 5 at tick 27,921). Portable rope locomotion
is 4; the fixture now has a default-native/portable hook for this distinction.

Full T2, inventory UI, other fades, moving bumper activation, texture triggers,
FUNNEL/CONVOY, full fluid/contact fidelity, T2 Pak capacity, assembled campaign,
full-game size/memory/performance, secondary emulator and hardware gates remain
open. No full-game completion or physical-device result is claimed.
