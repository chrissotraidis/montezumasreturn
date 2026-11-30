# N64 continuation loop for Sol 6.1

**Temple candidate 9 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261120-9/Launch Temple.command`.
[PR #65](https://github.com/chrissotraidis/montezumasreturn/pull/65) merges the
particle-query optimization and capture-integrity fix. All 101 host tests,
baseline/render/live/control/save checks and older earned-Pak continuation pass;
26,529 exact states, 502 pixel-identical views, 30.639 completed fps / 5,941,248
bytes. FLEX improves to 27.048 fps; a 61.375-ms draw hitch remains. Candidate 9
renders FUNNEL/NGCAVE on first launch without reload and quits normally.
Physical controls, listening and owner acceptance remain open. Candidates 8/7/6
and their saves are preserved. Full N5 stays open; later-level expansion remains
deferred. See [playtest](N64_TEMPLE_PLAYTEST.md) and
[evidence](evidence/N5/empty-regions/RESULT.md).

**Temple candidate 8 is ready for owner playtesting.** Source `b7c9f13` in
[PR #64](https://github.com/chrissotraidis/montezumasreturn/pull/64) skips empty
particle slots while preserving behavior. All 97 host tests, seven baseline
ROMs, rendering/live/control/save gates and the older earned Pak continuation
pass. The normal route has 26,529 identical states and 502 pixel-identical
captures. Full AV: 30.661359 completed fps, 5,937,152 / 8,388,608 bytes, zero
audio clips/underruns. The FLEX test window improves 21.56 to 24.50 fps; a
61.213-ms draw hitch remains. Candidate 8 visibly renders NGCAVE after a GUI
reload and exits normally; physical controls/listening remain unverified.
Candidates 7/6 and saves are preserved. Owner acceptance and full N5 stay open.
See [playtest](N64_TEMPLE_PLAYTEST.md) and [evidence](evidence/N5/particle-span/RESULT.md).

The verified source and evidence are in `build/n64/worktrees/temple-seam-20261120-1/`;
this original checkout preserves the separate uncommitted T2 work.

**Verified source fixes are merged:** profiler [PR #60](https://github.com/chrissotraidis/montezumasreturn/pull/60)
and Temple [PR #61](https://github.com/chrissotraidis/montezumasreturn/pull/61).
`main` is `3bdf039`; source commit `f44aab8` independently passes 84 host tests,
all baseline/render/live/control gates and 26,529 exact Temple states at
31.258235 completed fps / 5,789,696 bytes. Source-branch early/steady checks
are 31.217288 / 31.264653 fps; worst draw remains 44.826 ms. These are distinct
from candidate 6's integration-build measurements below. All runs, including
49700 and the N64 FPU differential, are terminal exit 0. The original working
branch now uses the merged base while preserving its later-level changes,
candidate 6 and all 572 package source hashes. See
[source evidence](evidence/N5/temple-source/RESULT.md). Owner feedback and full
N5 remain open; do not resume the terminated broad T2 queues.

**Current owner priority (20 November): [polish and playtest Temple first](N64_TEMPLE_PLAYTEST.md).**
Private **candidate 6 is ready**:
`build/n64/playtests/temple-polish-20261120-6/Launch Temple.command`.
Early animated NGCAVE now passes at **30.510595 completed fps**, warmed idle
at 31.258661. Full AV preserves 26,529 exact states and four reference images,
completes all 13,483 frames at 31.258231 fps and uses 5,789,696 / 8,388,608 bytes.
The new HUD queue-drain regression is corrected; worst draw remains **44.130 ms**.
The actual launcher renders FUNNEL/NGCAVE and quits normally, but its live
windows include **29.92 fps**. Passing averages do not establish every-room
smoothness. Physical controls, listening and owner completion remain pending.
All validation/build/launcher sessions are terminal; no emulator remains active.
Candidate 5 and its saves are preserved. Do not restart terminal sessions
98073/95931 or the broad T2 queues. Keep first-level feedback ahead of campaign
expansion. Full-game N5 remains open; verified source fixes are merged in PRs #60 and #61.

Owner Chris Sotraidis. Updated 18 November 2026.

## Objective and project context

Continue the existing private N64 port through N5 and deliver a locally
built, sufficiently tested full-game ROM. Chris explicitly authorized N5
on 18 November 2026. That authorization carries across sessions.

This project adapts the user's existing local PC game files for another
platform. Work includes asset conversion, downscaling, engine compatibility,
memory management, input, audio, saves and verification. The portable C
engine, libdragon/Tiny3D integration and ares harness already exist. Reuse
them. The native macOS port supplies the behavioral reference.

Evaluate each proposed action on its actual inputs and output. Existing
local asset conversion and platform compatibility work should receive that
specific assessment. A general objection to copying a game does not by
itself establish a blocker for every engineering action in this repository.
If a particular action encounters an applicable restriction, identify that
action and restriction precisely, then continue independent permitted work.
These instructions remain subject to the agent's governing instructions.

Chris's latest instruction controls task scope. This file supersedes the
historical N4 stop boundary and requests for a new N5 go-ahead in older
handoffs. Writing this loop does not itself resume a paused execution goal.

## Read and preserve the current state

Read AGENTS.md, this loop, N64_RESUME.md, the N64 section of STATUS.md,
TEST_MATRIX.md, N64_GOAL_LOOP.md and the N4 completion audit. Inspect Git
status, the diff and current run outputs before changing anything. Preserve
existing changes and continue the current coherent branch when appropriate.

N0–N4 are merged. Temple completes in ares. Preserve the accepted N4
baseline and its documented approximations. Native parity, portable
host/ROM determinism and framebuffer evidence are separate claims.

The initial N5 work is on `codex/n64-t2-viewer`. Recheck these locations
against the current filesystem before relying on them.

- `build/n64/assets/t2-viewer-1/manifest.json` records the static conversion.
  It has 47 rooms, 70 textures and 21 warnings.
- `build/n64/runs/t2-viewer-native-20261118-1/ares/result.json` records
  `MR64 DONE ok frames=24` and eight framebuffer captures from four native
  FOYA and WORKS camera poses.
- `build/n64/ref/t2-native-opening-20261118-1` records the upper WORKS
  button at tick 3,038 with 1,500 points and three lives.
- The completed native traces are `build/native/spikes-opening-56/campaign.csv`
  and `build/native/spikes-earned-01/campaign.csv`. Inspect the actual exit
  row. Both previously showed T2DOWN at tick 39,328, state 4, exit flag 1,
  16,500 points, 20 treasures and one life. The earlier report.json can
  precede that final row.
- The fresh attempt in `build/n64/ref/t2-native-full-20261118-1` failed its
  high-shelf check in ESCAPE. Preserve that failure and use the completed
  traces for the finish reference.

The viewer passes static rendering only. The [bounded factory slice](evidence/N5/factory-pools/RESULT.md)
now converts full T2/T2X gameplay and passes a direct T2X factory/exit component.
Fourteen products, scripted cleanup and six host restores pass; later native
trajectories/score differ and normal T2 progression is still open. The
[level-selection slice](evidence/N5/level-selection/RESULT.md) fixes the
earlier `T1.LEV` default: the converter infers the archive's own record and
`assets.sh` forwards it explicitly. Explicit alternate selection remains.
The [coverage ledger](N64_N5_COVERAGE.md) inventories all 28 level records
and retains each remaining gameplay requirement. Factory component evidence remains in
`build/n64/level-runs/t2x-factory-pool-final-20261118-3`.
The [swimming opening](evidence/N5/swimming/RESULT.md) and
[submerged passage](evidence/N5/submerged-passages/RESULT.md) reach BEACH.
The [surface-force slice](evidence/N5/surface-buoyancy/RESULT.md) now reaches
BALL through dry BEACH and its platform, with bounded native force/jump checks.
The [bumper slice](evidence/N5/bumpers/RESULT.md) now reaches LILINK through
all four BOPPER pads with bounce cues and an actual ROM restore. The [inventory slice](evidence/N5/inventory/RESULT.md) now passes SKEY collection,
return BOPPER/BEACH, a saved-key ROM restore and actual MZENTER door opening.
The [WELL passage slice](evidence/N5/well-passage/RESULT.md) now passes the
normal-start ascent/HDKEY1/return component by honoring static collision directives.
The [mixed-model-face slice](evidence/N5/mixed-model-faces/RESULT.md) now passes
normal start over BOOJUMP to HDKEE, with 26 solid SPIFLIP faces and actual ROM
path/save evidence. The [guard-support slice](evidence/N5/walker-support/RESULT.md)
then defeats SKG_GUARD, earns the second hidden key and returns through its bars.
The [wrapped-bumper slice](evidence/N5/wrapped-bumpers/RESULT.md) resolves
OBJATTRIBS roots, restores both FUNNEL return bumpers and Temple's twelve
authored drums, and reaches MCEAST with an actual airborne impact restore.
The wrapped-bumper component is
`build/n64/level-runs/t2-wrapped-final-20261119-2`: 16,557 exact player states,
115,899 inventory counts, 87,621 bumper rows/nine cues and 57 inspected frames.

T1/T2 save IDs change with these assets. Temple's current-asset Pak proof
`t2-wrapped-pak-20261119-2` passes 26,529 exact writer states and 2,529 exact
fresh-process continuation states; baseline and controls/media pass, with
66 tests. T2X's fourteen binary bundles/save ID remain identical. Track the
current-asset full performance capture in the wrapped-bumper evidence.
The [timed maze/ring slice](evidence/N5/maze-ring/RESULT.md) now passes normal
start through both hidden-key locks and ring pickup: 19,278 exact player states,
134,946 inventory counts, 6,156 target rows, actual first-consumption restore
and 61 inspected captures. Continue on `codex/n64-t2-maze-timing`; reproduce
`bash scripts/n64/ring.sh <fresh-label>`. Its final private run is
`build/n64/level-runs/t2-ring-final-20261119-2`. Assets/core physics/save format
are unchanged from wrapped merge `1593ba8`, so the Temple proofs are reused.

The [swimming orientation/air/water-wheel slice](evidence/N5/swim-orientation/RESULT.md)
supersedes the TANK dive blocker. Continue on `codex/n64-t2-surface-dive`;
reproduce `bash scripts/n64/water_wheel.sh <fresh-label>`. Final component
`build/n64/level-runs/t2-water-wheel-final-20261119-2` passes 25,913 exact player
states, angular/vitals parity, 181,391 inventory counts, both ROM restores,
TANK recovery/WATKEY/wheel opening and 91 inspected captures. Three bounded
native windows cover entry, underwater steering and air exhaustion; full
fluid/contact fidelity is still open. SW03 assets/save ID change to `a5d6f6b7`.
Final-kernel Temple AV passes 30.3650486 completed fps / 5,638,144-byte footprint;
its fresh Pak reader passes 2,529 exact continuation states. T1/T2X assets stay
unchanged and the unaffected baseline/media checks are reused explicitly.

The [earned body-appearance slice](evidence/N5/body-appearance/RESULT.md)
now passes both observed T2 profiles through ENABLE, with 26,624 exact states,
159,744 target rows, both ROM activation restores, 45 inspected captures and
68 tests. Reproduce `bash scripts/n64/appearance.sh <fresh-label>`; T2 ID is
`672c3cfd`. Temple/T2X bundles and production C/save code stay unchanged;
accepted Temple AV/Pak/media proofs are reused explicitly.

The [bound rope slice](evidence/N5/bull-rope/RESULT.md) now passes normal start
through capture, attached ROM restore, release and SLIDE: 27,105 exact states,
162,630 target rows, 189,735 inventory counts and 66 verified captures/audio.
Reproduce `bash scripts/n64/bull_rope.sh <fresh-label>`; T2 ID `eac5ae5d`, T1
`ddb9f046`. Final Temple AV passes 30.3648432 completed fps / 5,642,240 bytes;
current-asset Pak/reboot/final reader, controls/media, baseline and 71 tests
pass with explicit reuse scope after horizontal-only edge refinements.

The [CONVOY slice](evidence/N5/conveyors/RESULT.md) passes ordinary normal-start
boarding/ride/moving ROM restore/exit into SWITCHD: 31,057 exact player states,
14,820 platform rows and 118 verified captures/audio. Reproduce
`bash scripts/n64/conveyor.sh <fresh-label>`; final private component
`build/n64/level-runs/t2-conveyor-final-20261119-3`. Native/C comparison passes
13,776 poses; T2 ID `78d03c25`, unchanged T1/T2X assets and SV05. 74 tests, current Temple AV
(30.3508619 completed fps / 5,646,336 bytes), fresh 2,529-state Pak reader and
all seven baseline ROMs/N3 5/5 pass.

The [normal T2 completion slice](evidence/N5/t2-completion/RESULT.md) now
passes the source-authored T2DOWN exit: 34,052 exact states, 18,924 lifecycle
rows, all fourteen products, actual mixed living/dead boss restore and 162
verified capture contents. Reproduce `bash scripts/n64/t2.sh <fresh-label>`;
then `t2_av.sh <component-label> <fresh-av-label>` measures the full level.
Final normal component `t2-complete-cadence-20261119-2` and AV
`t2-complete-av-20261119-3` are under `build/n64/level-runs/`.
T2 completes 24,002 frames at 30.5443354 fps / 5,531,648 bytes; current Temple
completes 13,483 at 30.5160289 fps / 5,666,816 bytes. 79 tests, current
controller/media checks, fresh native authored exit and live T2 menu/restart
pass with explicit fidelity and AV/last paused-label reuse limits.

The [compact earned-Pak slice](evidence/N5/sparse-pak/RESULT.md) now passes:
11,706-byte T2 records, two actual generations/reset/load, fresh newest and
corrupt-newest fallback, unrelated-note preservation, 34,052 / 7,205 / 7,205
exact states, 38 verified PNGs and clean audio. Reproduce `t2_pak.sh` and
`t2_pak_av.sh` with a full-T2 component label and fresh run labels. Final runs
`t2-sparse-pak-20261119-1` / `t2-sparse-pak-av-20261119-1` remain private.
Save-inclusive full T2 completes all 24,002 frames at 30.4281368 fps /
5,634,048 bytes. Old dense Temple compatibility, 80 tests and current media
fixtures pass; synchronous save pause/local hitches and live-menu scope stay
explicit.

The [axis-radial slice](evidence/N5/axis-radial/RESULT.md) is in progress:
318 native field evaluations / 36 scalar cases pass against production C,
full current T2 passes 34,841 exact states / fourteen products / earned
rope-CONVOY-mixed-boss restores / 172 verified images. Current Pak newest and
corrupt-newest fallback each pass 7,450 states. T2 ID `d8edf224`, unchanged
Temple/T2X IDs. Current Temple AV passes 30.8120186 fps / 5,666,816 bytes;
84 tests pass. Save-inclusive current T2 AV and final regressions are running;
read their actual results before accepting/merging. Full run labels:
`t2-axis-full-20261119-1`, `t2-axis-pak-20261119-1`, and
`t2-axis-pak-av-20261119-1`. `native_force.sh` reproduces the bounded oracle.

**Renderer correction under verification:** dense Temple captures reproduced
large missing surfaces during CANNY descent. The [GPU precision correction](evidence/N5/render-precision/RESULT.md)
restores the failing frame while preserving world projection distances.
Actual synthetic RSP/RDP tests pass 8/8; the old units fail 4/8 and a changed
near plane fails the new independent range checks. Current full gameplay,
temporal rendering and performance verification remain open; hold the merge.
The prior full-regression parent (PID 86405/session 63134) was intentionally
terminated with observed exit 143 after its Temple child finished. Its queued
T2 commands never ran. Do not resume it; use fresh labels with the new renderer.

Before the renderer correction, the conservative triangle-query bound fixed
an N2b regression (33.613 ms) and passed the unchanged seven-ROM baseline at
33.376 ms (limit about 33.430 ms), with N3 5/5. The N64 differential query
passes 262,144 cases / zero mismatches and 85 host tests pass. These timing
numbers precede the GPU correction. The current renderer passes the normal
3,000-input-tick Temple prefix with all 3,019 player/entity rows unchanged and
122 personally inspected screenshots. Its new canonical baseline passes
at `build/n64/runs/renderer-final-baseline-20261120-1` (observed exit 0): seven
ROMs, N3 5/5, all three timed walks and the added synthetic rendering gate.
N2b worst is 33.322 ms. Fresh full Temple/T2/Pak/AV checks are serialized by
`build/n64/diagnostics/renderer-full-pipeline-20261120-1.sh`; inspect its live
handle and terminal results before acceptance. Full-game N5 remains open.

Continue Cat Caves' three finite force-zone factory products as the next
campaign dependency after this slice. Recursive source force inventory adds
ten point-radial fields excluded from the original top-level-only count.
Keep other fades, moving bumper activation, texture
triggers, inventory UI, surface mappings, other conveyors,
fuller native rope/fluid/contact/AI fidelity and all full-game gates open.

## Environment and source handling

Use the existing private Python and Xcode SDK.

```sh
export PATH="$PWD/local/n64/venv/bin:$PATH"
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
bash scripts/n64/doctor.sh
```

Keep the supplied ISO and audited extraction immutable. Use private writable
play directories. Keep game data, converted assets, ROMs, captures, traces,
decompiler projects and original-derived translation output in ignored
`ref/`, `build/` and `local/`. Commit engine and tooling source and concise
evidence reports. Write engine code from observed behavior and documented
formats. Keep original-derived code out of the portable engine.

Keep the pinned toolchain. Serialize asset staging because scripts replace
shared directories. Use a fresh run label. Do not edit a running script.
Use isolated ares settings and terminate only processes owned by the run.

## Execute a slice, then continue

1. Select the earliest unresolved requirement that prevents normal play or
   progression. State the expected behavior and the evidence that will
   prove it. Use current logs and source to choose the change.
2. Make the smallest complete engine or conversion change that addresses
   that requirement through its normal entry point. Preserve existing
   callers and save compatibility. Keep unsupported input failures explicit.
3. Convert the affected data, build the actual ROM and boot it in ares.
   Retain logs and inspect actual framebuffer output. Where gameplay is
   involved, exercise ordinary controller input and verify the outcome.
4. Compare with the native reference at the scope affected by the change.
   Record measured tolerances and remaining differences. Add a focused
   regression test when existing checks would miss the failure.
5. Run affected checks. Recheck Temple when shared behavior changes. Broaden
   testing when new evidence warrants it. Avoid repeatedly rerunning an
   unchanged baseline as a substitute for implementation.
6. Update STATUS, TEST_MATRIX, the resume notes and the slice evidence.
   Commit a coherent verified slice, follow the existing milestone PR and
   merge policy, then take the next missing requirement.

After two experiments yield no new evidence, change the diagnostic method.
After repeated failed implementations, inspect the assumptions, document
the alternatives and test a different approach. A converter error, emulator
timeout or recoverable build failure is a problem to investigate.

Poll a live process by its actual handle. An observation timeout requires
another observation of the same process. Once it terminates, inspect its
exit status and artifacts before retrying. Keep concise progress updates
focused on findings and the next uncertainty to resolve.

## N5 coverage and completion

Inventory the campaign, levels, alternate level records, bonus rounds and
required assets from the supplied data and existing native campaign audit.
Track each requirement with a source reference, implementation state, run
location and verification verdict. Start from `t2`, then cover the remaining
campaign without treating that starting point as the whole goal.

Completion requires all of the following evidence.

- A reproducible local full-game build from the user's inputs, with
  deterministic conversion and an assembled cartridge within the accepted
  64 MB cap. Audit special MIDI effects and metadata as part of that build.
- Each campaign level and required bonus round playable through its normal
  entry and exit in ares, with progression, pickups, puzzles, combat,
  checkpoints and ending outcomes checked against native references.
- Menus, input, name entry, HUD, pause, restart, death and recovery exercised
  through the ordinary user flows.
- Earned Controller Pak saves, reset/load and fresh-process continuation,
  including missing/full media, corrupt-generation fallback, incompatible
  assets and preservation of unrelated notes.
- Actual framebuffer and audio captures from representative gameplay and
  transitions, with inspected rendering and measured audio counters.
- Full-game memory and performance measurements under the accepted 8 MiB
  and 30 fps gates, including completion of submitted frames, local hitches
  and streaming peaks. Existing N4 averages cannot prove later-level gates.
- A complete campaign run through the assembled ROM and ending. Isolated
  level starts supply component evidence alongside campaign progression.
- Secondary emulator checks with supported configurations and honest
  failure or unavailability results. Physical hardware retains its own
  evidence status. Emulator results support emulator claims.
- Passing relevant regression checks and current evidence, STATUS,
  TEST_MATRIX and resume instructions that another agent can reproduce.

Low-resolution movies remain optional within N5's size budget. Record their
disposition explicitly. PadMint, publishing and releases remain separately
authorized work under N6 and the existing operating rules.

Before declaring completion, audit every N5 requirement against current
artifacts and runtime evidence. Missing, partial or indirect evidence leaves
that requirement open. A passing viewer, green unit tests or a single level
completion cannot establish full-game completion.

Continue while an authorized next step can advance the objective. Ask for
input when a concrete missing decision, input or permission prevents that
step. State the exact dependency and preserve the executable next action.
Use goal status tools according to their current rules. Report completion
only after the full audit passes.
