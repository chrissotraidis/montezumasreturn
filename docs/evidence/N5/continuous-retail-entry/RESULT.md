# Cat Caves continuous conversion and normal entrance — partial

Status: **NORMAL ENTRANCE/PREFIX EXECUTES; FIRST FIGHT AND FULL LEVEL OPEN.**
Private evidence: `build/n64/diagnostics/cat-lava-20261122-1`.
Candidate 23 remains unchanged. Default normal-start completions remain **2/9**.

## Conversion and resource behavior

Normal `assets.sh rec REC.LEV` with `MR64_SCENE_LIGHTING=1` now emits the complete
29-room scene instead of stopping at the finite particle ON/OFF-burst rule.
It exports two PT02 continuous emitters and their authored point-light color
controllers, sprite flags, physical parameters and delayed point-sound bindings.
`particle-lights.bin` is staged and participates in save asset identity. Normal
N64 startup already binds these controllers, shared light order and the actual
effects backend. The host simulator now binds logic-only voice ownership;
that host adapter does not claim PCM, attenuation or hardware voice fidelity.

The **1,024-slot shared pool** is an explicit platform allocation budget, not a
native lifetime bound. Either emitter may occupy the pool; an invisible factory
does not reserve unused slots away from its visible peer. Full live storage
returns an explicit error. It never overwrites a live product or stops a factory
silently. The initial 512-per-emitter partition is retained in private run one;
final run two uses the shared budget. The actual N64 scheduler test checks two
emitters sharing the whole small test pool and explicit exhaustion, alongside
the earlier 82-product save/restore and combined scene-order checks.

Child motion/rotation, unsupported child kinds, nonuniform sprites, missing
scene-light frames and unsupported random factory chances reject explicitly.
Mixed finite/continuous profiles and finite child-effect scheduling still reject;
existing finite bursts retain PT01 bytes. Authored child/controller data is loaded
from the player's input, not embedded into the new engine or public fixtures.

The next converter failure was a stale bumper check: `simple_conveyor` was
already supported and natively tested by the path kernel, but was absent from
its older whitelist. Bumper admission now calls the existing conveyor validator.
Cat exports **14 bumpers**, including **two moving** bumper descendants. No new
conveyor motion formula or guessed physical placement is introduced.

## Actual normal-entry N64 prefix

The ordinary first-key feedback controller starts in SEEYA, falls into DWAYZ,
walks LEDHALLZ and enters LTHALLZ. It fails to defeat the first Tony; the exact
**2,830 controller updates** from that unsuccessful host run are retained.
The new `n5_level_prefix_av` target runs those inputs from the normal first room,
without player/actor poses, event overrides, injected pickups or a camera override.
Its terminal string says input prefix, not level completion.

Final actual run: `continuous-retail-prefix-ares-2`.

- All **2,831 states** match the final shared-pool host exactly; maximum position
  error is zero. Final host inputs equal the initial prefix recording.
- All **1,490 submitted frames finish**; four capture waits are retained.
  Measured completed-frame average is **31.240797 fps** over 47.694046 seconds.
- Measured peak footprint is **5,470,208 / 8,388,608 bytes**, including the
  allocated full pool, rendering storage and AV instrumentation. This is an
  entrance-prefix measurement, not full-level streaming or populated-pool peaks.
- Mean draw is **9.034 ms**, worst **27.171 ms** at input 996. These measurements
  do not prove sustained live performance or later Cat scenes.
- Residency and audio counters pass: no clipping, underruns or audited AI-buffer
  mismatches. Four framebuffer/64,000-frame stereo PCM windows are retained.
- All four final images are pixel-identical to run one's four individually
  inspected images. They show the entrance tunnel, hall and stalled Tony fight.
  No native framebuffer parity or full graphics-fidelity acceptance is claimed.

ROM: **5,406,720 bytes**, SHA-256
`44c5c88df6732b316f534a21554c3c904d7e0618f62da710728cd3d90dc64760`.
This is an ignored local component ROM, not the assembled full-game cartridge.

The existing **full Temple profile gate does not pass this short run**: it
requires Temple completion, more than 12,000 frames and more than 100,000 timing
samples. Those requirements are preserved. Raw frame-rate, memory and completed
presentation predicates pass for this prefix; they do not replace the full gate.
The standard four-nonsilent-window AV extractor also rejects the **silent opening**.
The other three windows contain unclipped nonzero PCM. SEEYA has no authored room
music cue, which is consistent with silence, but native opening PCM has not been
verified. Do not weaken that gate or report all AV checks passing. The inherited
capture labels `boss`/`exit` refer to quarter-prefix times here, not encounters or
an exit. `continuous-retail-prefix-audit-2.json` retains overall `passed: false`
and separately records `prefix_execution_passed: true`.

## Remaining progression failure

At host input **1,193**, Tony has moved to approximately `(135.1125, 37.9637,
309.0229)` in LEDHALLZ with 7.6997 health. He eventually drops near y=2.5 and
cannot be defeated by the ordinary route. In the existing native run, his
minimum observed y through input 3,000 is 40.3291168; he reaches nonpositive
health at input 1,104 near `(135.6456, 40.3302, 299.5212)`.

These are different adaptive input runs, so they localize a failure rather than
prove a tick-for-tick native trajectory difference. The cause may involve
movement, support, collision or strike response; the observation alone does
not establish a floor-triangle bug. Preserve the failed inputs and compare the
controller/physics near the departure before changing behavior. No position
clamp or scripted kill is added. The prefix reaches no active fireball area;
converted emitters initialize, but their ordinary whole-level motion/rendering
and sound playback still need verification after progression is repaired.
Native `SOUND_TYPE_TRIGGER` alias semantics and global light/RNG ordering also
remain unverified; the existing effects backend is not a new native audio-parity
claim.

The manifest also retains an unresolved texture reference and the unsupported
BALLYUP `axis_radial/acceleration` force-zone warning. Those later-level behavior
and visual requirements remain open. The continuous-profile admission is not a
claim that every Cat rule, checkpoint or save size is now supported.

## Regression evidence and reproduction

All **150 host tests pass** in 25.291 seconds. Two public synthetic fixtures were
then changed to independent numeric examples; all eight affected tests pass
again. The runtime/tooling hashes remain identical to the final ROM freeze.
Synthetic tests cover packet/binding offsets, missing lighting, invalid clocks,
nonuniform sprites, moving conveyor bumpers and unchanged finite-burst encoding.

Fresh Temple and Spikes exports each retain **19 byte-identical binary bundles**
against their corresponding prior scene-lighting profiles. The full Temple host
route also retains **26,529 exact states**. No new Temple owner ROM is promoted,
and the existing candidate 23 early live FPS limitation remains open. Source
freeze/deltas are `continuous-retail-source-{2,final-1}.json`.

Reproduce conversion with `MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat bash
scripts/n64/assets.sh rec REC.LEV`. The first-key host driver uses
`MR64_START_FIRST=1 MR64_LEVEL_NAME=rec`, `fixtures.cat_caves`, the converted
`rec` assets and recorded native dt. Its recorded unsuccessful input is staged
as `temple.bin` alongside the same assets under a private `t1` DFS directory.
Build `n5_level_prefix_av.z64` with that `FS_ROOT` and a private `BUILD_DIR`, then
run isolated ares with SDL audio/video sync. The target checks only execution
of the supplied prefix; external exact-state comparisons and all open gates
remain part of the report.

Setup failures remain retained: an incomplete output directory was refused by
`--replace` and archived; initial host calls omitted the direct-start/name
settings or used the wrong positional output option. One Temple CSV audit
included interleaved entity records; selecting campaign rows fixes the parser
input without rerunning or altering the game. These are not gameplay passes.
Full N5, full Cat progression, native fidelity, physical input/hardware,
checkpoint/save limits and complete campaign assembly remain open.
