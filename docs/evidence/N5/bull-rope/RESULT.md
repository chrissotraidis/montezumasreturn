# Earned moving bull-ring rope

Status: **PASS — normal-start earned rope/door component, final-kernel Temple
AV and Pak continuation; complete T2/full N5 remain open.**
Based on `7f13a4d`, branch `codex/n64-t2-bull-rope`, 19 November 2026.

## Implementation and compatibility

AC06 binds rope geometry to its event and direct body parent, preserving the
rope's own placement and stripping the parent's visual scale. Capture checks
every enabled ancestor. Bound enter/exit actions disable BULLMASK, lower/raise
the ring and open/close BULLDOOR. A fresh jump releases after one attached
substep with one unit/second added away from the rope, retaining its velocity.
Capture uses the ordinary physics/input path, with the recapture cooldown.

The horizontal controller retains gravity and uses independently measured
radial feedback, tangential/axis damping and radial passive-force compensation.
The accepted vertical climbing controller remains separate. AC05 stays
supported; AC06 appends event/flags/two damping floats to each rope's former
36-byte definition. No SV05 field/layout extension is needed: existing player
pose/velocity/rope index and event/path state carry the attachment. Other
binary readers accept AC06's unchanged actor/pickup records.

T2 changes only `actors.bin`/`saveid.bin`, now **`eac5ae5d`**. Seventeen binary
bundles match in a second fresh conversion. T1 also has parented/horizontal
ropes: its actor bundle/ID change to **`ddb9f046`**, so current-asset AV/Pak/media
proofs are required. T2X's fourteen bundles/ID **`6fd90909`** remain identical.
Asset audit: `build/n64/inventory/t2-bull-rope-assets-20261119-1.json`.

The portable fixture uses its existing native/portable locomotion hook for
release as well as capture (native 5, portable 4). The original native route
retains its default 5. No source disc/extraction or original-derived engine
code changes; converted assets, captures and traces remain private/ignored.

## Native observations and bounded C proof

Fresh normal native references under `build/n64/ref/`:

- `t2-native-bull-rope-20261119-1`: physics/parent/orientation reference through
  capture and door opening.
- `t2-native-bull-rope-20261119-2`: 1,640 observed physics substeps over
  27,915–28,078, one player physics object, all finite, no contacts, requested
  and reached velocity identical. The observer forwards the original call
  unchanged. Data summary: `build/n64/inventory/t2-bull-rope-substeps-20261119-1.json`.
- `t2-native-bull-rope-20261119-3`: a late object census identifies the
  anonymous rope, its unscaled parent frame and endpoint trimming by Max's
  radius. That census also emitted additional anonymous classes before its late
  window; the final observer restricts the fallback by start tick.
- `t2-native-bull-rope-20261119-4`: ordinary ten-second no-input hold after
  door opening. The ring stops descending and Max settles at the authored
  0.7-unit orbit. This separates radial behavior from parent motion.
- `t2-native-bull-rope-20261119-5`: normal release and passage to SLIDE, ending
  at fixture tick 28,349. Release is an outward unit impulse after its first
  attached substep, rather than the legacy vertical controller's forward push.

An initial whole-frame spring fit failed and was discarded. Substep vectors
then isolate along-axis damping 800/100 and tangential damping 200/100.
The stationary reference identifies radial gain 1500, damping 30, twice
relative tangential-speed-squared/radius and cancellation of radial gravity
and air drag. The moving reference uses midpoint parent velocity and supplied
native parent poses. Final independent C-kernel checks:

| Native physics ticks | Game frames / substeps | Max position error | Max velocity error |
| --- | ---: | ---: | ---: |
| 27924–28078 exclusive | 154 / 1,540 | 0.000003900 | 0.000038620 |
| 28125–28200 exclusive | 75 / 750 | 0 | 0.000000533 |

Position gate 0.001, velocity gate 0.01. These no-input/contact-free checks
seed the player once and supply external native parent samples; they do not
restore a native scene or prove ordinary-controller progression. Reports:
`build/n64/diagnostics/t2-bull-rope-moving-final-20261119-3/report.json` and
`t2-bull-rope-static-final-20261119-3/report.json` in the same directory.

```sh
# Fresh original reference, including the ten-second stationary hold:
bash scripts/n64/native_rope.sh <fresh-native-label> coast
# door / release modes stop at those ordinary route checkpoints.
python3 n64/tools/check_rope_segments.py \
  build/n64/ref/t2-native-bull-rope-20261119-2 <assets> <fresh-output> \
  --first 27924 --end 28078
# Use native reference 4 and --first 28125 --end 28200 for the stationary window.
```

The tracked native wrapper is also tested end-to-end in
`build/n64/ref/t2-native-bull-rope-repro-20261119-1`; both C windows pass again
in `t2-bull-rope-native-repro-moving-20261119-1` and
`t2-bull-rope-native-repro-static-20261119-1` under the diagnostics directory.

Two wrong-geometry controls fail: orbit 0.8 instead of 0.7 reaches 0.893467
position error; suppressing gravity reaches 1.099408. Retain
`build/n64/diagnostics/t2-bull-rope-native-faults-20261119-1/report.json`.

The production scene retains its once-per-tick parent pose interpolation,
midpoint translation velocity and accepted bounce-path sine approximation. Native's parabolic descent,
rotating-parent point velocity, complete rope input/contact/camera/end-cap
behavior and other configurations
remain separate fidelity requirements; the two windows do not close them.

## Normal cartridge component

Reproduce with `bash scripts/n64/bull_rope.sh <fresh-label>`.
Final optimized run `build/n64/level-runs/t2-bull-rope-final-20261119-3` passes:

- 27,105 exact player states; 27,105 matching attachment/velocity/cooldown,
  angular and vitals rows; 189,735 inventory counts; 162,630 target poses.
- Earned RING consumption/activation at 26,598; actual rope capture at
  **26,819**, BULLMASK disabled on that tick, release at **26,959** and
  ordinary traversal to SLIDE. Attached door reaches Y 4.014141 and the ring
  reaches Y 2.885384 before release.
- Two 17,672-byte activation ROM resets/loads plus an actual **17,666-byte
  attached ROM reset/load/rewrite at 26,848**, retaining index 0 and subsequent
  motion. Six host restores include the attached tick 26,850. These snapshots
  exceed the unchanged 14,336-byte Pak limit; T2 Pak capacity remains open.
- Ending SLIDE, stage 654.953247, 13,500 points, fifteen treasures, checkpoint
  1, two lives/one death and health 0.9189. Native reaches the same door exit;
  timings, jump/contact trajectories and collected-score/health differ.
- All **66 framebuffer captures inspected** in six sheets: approach, actual
  grab/swing/descent, open door, release and passage to SLIDE.
- Audio: 13,595,648 frames, peak 22,481, RMS 1461.4216, no clipping/underruns;
  122,880 cached samples audited with zero mismatches.

ROM: **4,440,064 bytes**, SHA-256
`d43406cf34f4c1b6d68ef9be50f269c7db3b847083b8016eeafc2b159ca76f3a`.
Initial complete run `t2-bull-rope-final-20261119-1` predates the spatial
optimization below. Run 2 repeats all checks and all 66 images are inspected.
Final run 3 adds the analog-strength/speed-cap edge fixes; every host/input/
entity/ROM state file, all **66 PNGs** and all **487,893 gameplay telemetry
rows** are byte-identical to the inspected run 2. Audit:
`build/n64/inventory/t2-bull-rope-edge-final-parity-20261119-1.json`.

The canonical full host run `t2-bull-rope-public-full-20261119-3` has the
component's complete input/state prefix, then passes the ESCAPE wheel/high
shelf and LEAVE to CONVOY. It stops for absent approaching conveyor plates
at 30,940 fixture ticks, stage 717.990601, 17,500 points/21 treasures, two
lives/one death and health 1. Prefix audit:
`build/n64/inventory/t2-bull-rope-full-prefix-20261119-1.json`.
This onward progression is host-only, not a ROM exit/full-T2 claim.

## Temple and performance regression

The new binding initially queried every rope on every physics substep.
Temple completed exactly, but `t1-bull-rope-av-20261119-1` failed at
**21.336555 completed fps**. Preserve that failure. Candidate filtering now
matches the current/linked-room collision neighborhood before transforming
geometry. It retains attachments across room boundaries. Tests cover both
skipping distant geometry and capturing a neighbor-room rope. Full T2 host
input/state files are byte-identical before/after this optimization.

Fresh final-kernel `build/n64/campaign/t1-bull-rope-av-20261119-3` passes:
**30.3648432 completed fps**, all **13,270 submitted frames completed**, and
**5,642,240-byte footprint**. All 26,529 states and native event order,
regeneration, residency, animation, music/effect checks pass. Four actual
completed framebuffer captures (opening/enemy/boss/exit) are inspected.
Audio: 14,058,496 frames, peak 18,228, RMS 1698.0317; no clipping/underruns,
30,720 cached samples audited with zero mismatches. This is Temple's gate,
not a full-game/T2 performance claim.

Temple's host tape/CSV remain byte-identical to the accepted previous AV run;
only its existing EXIT rope (index 12) is used, for 459 state rows. Audit:
`build/n64/inventory/t1-bull-rope-host-parity-20261119-1.json`.

Current-asset `build/n64/campaign/t1-bull-rope-pak-20261119-2` passes the
26,529-state earned writer, seven host restores and full reboot/2,529-state
reader. It writes a **13,852-byte** checkpoint. All fourteen writer and four
reader captures are inspected; audio passes. Writer counters: 13,591,040
frames, peak 21,263, RMS 1694.4099, no clipping/underruns and 61,440 audited
cached samples with zero mismatches.

The final horizontal-only analog/speed-cap refinements preserve T1 assets,
save code/layout and its vertical EXIT controller. The final AV tape/CSV and
all twenty shared staged binary/recording bundles match that writer exactly
(`build/n64/inventory/t1-bull-rope-final-pak-reuse-20261119-1.json`). Reuse the
earned writer explicitly at that scope. A **fresh final-kernel reader** in
`t1-bull-rope-pak-final-reader-20261119-3` under the campaign directory reads
an owned copy of that Pak, passes 2,529 exact states and completes Temple.
All four final reader captures are inspected. Audio: 1,350,656 frames, peak
13,415, RMS 1847.0159, no clipping/underruns, 30,720 cache samples/zero errors.
Pak bytes stay unchanged, SHA-256
`dc09428cef083b7cf3f4fbfa48ebfdf562ca180b113c4a25b37f2c7badadaceb`.

`t1-bull-rope-controls-20261119-2` passes all four controller/Pak-media ROMs,
including pause/resume/restart, missing media, corrupt-generation fallback,
incompatible assets and unrelated-note preservation. All nineteen retained
UI captures are inspected. `build/n64/runs/t1-bull-rope-baseline-20261119-2`
passes deterministic conversion, all seven ROMs and five required N3 routes.
Whole-recording 63/125 and the n4_walk 37.600-ms average/58.635-ms worst remain
diagnostics. These checks precede only the final horizontal analog/speed-cap
refinements; their unchanged codecs/menus/legacy paths are reused explicitly,
with final AV and fresh Pak continuation repeated above.

**71 final tests pass** (`build/n64/t2-bull-rope-tests-20261119-4.log`). Synthetic
checks cover rotated/local geometry, source bindings, disabled ancestors,
actions, damping/orbit settling, release/cooldown, partial analog strength,
speed limits, damage across attached/free substeps, legacy records/controller
and malformed metadata. The component checker rejects eight intentional
faults, retained in
`build/n64/diagnostics/t2-bull-rope-checker-faults-20261119-1/report.json`.
That checker is unchanged and its complete gameplay stream is byte-identical
through the final run, as recorded by the final telemetry audit above.

## Next requirement

CONVOY's twelve `simple_conveyor` paths remain unsupported. The fresh original native
`t2-native-conveyor-20261119-2` boards a plate and rides it above the final rail.
Its 11,496 pose rows fit an independent capsule translation/rotation prototype
within 0.0000193 position / 0.00000742 matrix error when distance advances in
float32 substeps. The authored BODY_ROTATION Z is 0.25 radians. This remains
a private prototype, not a converter/runtime/ROM implementation; preserve
`t2-native-conveyor-20261119-1`'s premature ESCAPE shelf-check failure. Complete T2, other campaigns/
bonuses, inventory UI, other fades, moving bumper activation, texture triggers,
FUNNEL radial force, surfaces, full fluid/contact fidelity, T2 Pak capacity,
assembled cartridge/ending/full-game performance and secondary emulator/
hardware remain open. N5 is not complete.
