# Temple BRIDGE→EXIT hitch: offline attribution

20 November 2026. **Location verified; rendering cost breakdown still open.**
Private evidence: `build/n64/diagnostics/temple-bridge-host-20261120-1/`.
No emulator started and no candidate source, ROM, profile or save changed.

A private copy of the ordinary feedback simulator adds read-only room/object
observations. `replay.py` sends all 26,528 recorded inputs from
`temple-visual-final-av-20261120-1/temple.bin` through that same feedback path,
using candidate 4's frozen `fs/t1`. All **26,529 CSV states are byte-identical**
to the current full AV host reference; process exits 0. Observer source,
driver, stderr, CSV, `result.json` and `hitch-attribution.json` are retained.
A second full replay built with AddressSanitizer and UndefinedBehaviorSanitizer
(`-fno-sanitize-recover=all`, leak detection disabled for the existing simulator
lifetime allocations) also exits 0, reports no sanitizer failures and preserves
all 26,529 rows exactly. This verifies state attribution, not new N64 performance
or framebuffer output.

## Correct tick mapping

`replay_next` increments `replay.next` before the logic update. The profiler
records that consumed-input count; campaign traces label the resulting state
`replay.next+1` because their tick 1 is the initial state. Joining those columns
without the offset incorrectly put the worst draw in BRIDGE.

The actual **129,412 us draw / 101,163 us scene / 6,064 us animation** maxima
all use input tick **13,887**, corresponding to CSV state **13,888**:
EXIT, position (-55.767593, -46.725475, -111.558327), yaw -0.024847,
pitch 0, stage 229.097107 s. Section timings overlap; do not add them.

At the immediately preceding state 13,887, the player is still in BRIDGE;
portal visibility has contracted to BRIDGE alone. At state 13,888 it expands
to EXIT, TOJAG, JEFFER and DRUM. The current/direct-neighbour pinned set changes
from BRIDGE/EXIT/UPRIGHT/UPLEFT to EXIT/TOJAG/BRIDGE/JEFFER/DRUM.
Thus the earlier interpretation that the worst frame occurs about 600 ticks
after its relevant residency transition was based on the wrong state row.

## Work entering the frame

Applying the renderer's enabled, room, forward-halfspace and distance filters
to ordinary host state gives **3 candidate instances / 2 models before** and
**51 / 15 after** the crossing. These are CPU draw candidates, not measured
pixel contributors; `_FRAME` models may have no batches. The matching pitch
is zero, so the observer's forward vector equals the clamped render vector.
The two newly visible rats each have 27 nodes and use clip 19 at frame 11.

At a residency change, current `level_resident` waits for queued GPU work,
invalidates every room/object/geometry command block, trims payloads, marks
textures and drops unneeded sprites. Scene drawing then records geometry,
loads textures and poses newly visible objects. These code paths and the
observed expansion identify the next measurement targets; they do not yet
establish which operation dominates the 101 ms scene.

Next diagnostic: measure room mesh submission, object geometry recording,
texture read/load and node pose costs separately around consumed-input ticks
13,880–13,900, using the full normal input path. Preserve the standard AV-profile timing
as the comparison, avoid per-object debug output inside timed sections, retain
actual captures and exact-state parity. Keep the strict residency budgets and
GPU fences; do not hide the hitch by skipping geometry or changing cadence.

Candidate 4 ROM remains SHA-256
`687c0a31d536ef4985e24ee90e0ca64dd9ce81c9e11489181ea17608acf8d4fc`.
All 566 source hashes in its package manifest also still match the worktree.
Owner playtesting, moving-scene slowdowns and transition optimization remain open.

## Rendering measurements and model-block change

The next normal-start N64 diagnostics are terminal, exit 0:

- `diagnostics/temple-transition-cost-20261120-1`, session 17121:
  14,021 exact state rows / zero position error; 7,226 completed frames.
  Worst draw 129.327 ms, scene 100.974 ms, at input tick 13,887.
- `diagnostics/temple-model-block-20261120-1`, session 92111:
  same 14,021 exact rows / same completed-frame count; the retained EXIT
  image is pixel-identical to the first diagnostic and was inspected.
  Worst draw 88.802 ms, scene 75.467 ms, at the same crossing.

Read-only counters are active only around the crossing. The first run records
61.888 ms constructing fifteen model command caches, 21.884 ms recording four
room meshes, 19.170 ms in thirteen texture loads, 15.648 ms in ten DMA reads,
6.414 ms posing nodes and 30.900 ms in the residency change. These are nested,
inclusive CPU counters, **not additive independent costs**. Room totals put
53.423 ms in JEFFER objects. Debug output occurs after the timed draw.

The second run records one shared command block per resident model instead
of one per node. Tiny3D segment 1 selects the current instance's fenced node
matrix buffer; each node still executes its original matrix push/draw/pop.
Static wrappers record their own segment selection. Moving/animated/particle
callers select their current buffer before executing the shared model block.
Transient models retain direct drawing. Payload lifetime, trim rules, memory
budgets, exact poses and GPU fences remain unchanged. Segment 1 was unused
by the other engine code and is now reserved for this purpose.

Model recording falls to 37.050 ms; texture loading is 18.172 ms, node posing
6.751 ms and the residency change 31.339 ms. This is a useful local improvement,
**not a fixed hitch or proof of the standard AV-profile final performance**. No
triangle batching or relaxed residency change was adopted from the offline
batch inventory.

## Shared-instance regression

Public `n5_model_block` renders a synthetic three-node model twice in six poses,
compares every completed 320×240 pixel against direct submission, exercises
both matrix buffers and reuses a static-instance wrapper. The test deliberately
sets an incorrect segment base before each draw, so the implementation must
supply the correct per-instance selection. It also requires nonempty coverage
and an actual resident block. No retail data is used.

Private `probe-ares-2` passes all twelve direct/cached views. Removing the
per-instance `t3d_segment_set` update leaves the direct views passing and fails
all six cached views by 1,847 / 1,734 / 1,552 / 1,390 / 1,180 / 915 pixels.
`probe-proof.json` retains the negative-control assertions. The initial private
probe failed its first direct view because its RAM-backed synthetic reader
omitted CPU cache writeback; the corrected reader explicitly flushes its copied
geometry before RSP access. That fixture failure is retained, not relabelled.

The working-engine `temple-model-block-render-20261120-1` passes eight clipping
views and all six model comparisons. Ten resulting images preserve their
previously inspected reference pixels; both model views were inspected.
`scripts/n64/render.sh` now runs both synthetic ROMs, so the normal baseline
includes this regression.

## Verification in progress

The working source now includes the model-block optimization and new test.
Candidate 4 remains unchanged and independently usable; its source manifest
identifies its older implementation. New verification is serialized in session
**12975**: `check.sh temple-model-block-baseline-20261120-1`, then current controls,
then `temple.sh temple-model-block-final-av-20261120-1 n4_av_pipeline`.
Do not restart on an observation timeout. Inspect the session's actual status
and `diagnostics/temple-model-block-checks-20261120-1.log` before continuing.
Current verification source hashes are in
`diagnostics/temple-model-block-final-source-20261120-1.json` (567 files).
Do not edit those sources/scripts while the queue is active. Full AV images,
state/audio/memory measurements, current control views and baseline performance
must pass before packaging a replacement owner candidate.

The queue's baseline and controls stages have now passed; full AV is still
running on the same handle. Baseline N2/N2b/N2c worst times are
31.616 / 30.204 / 28.133 ms, below the unchanged 33.430 ms gate; all seven ROMs,
N3 accepted routes 5/5 and both synthetic rendering ROMs pass. NGCAVE ordinary
neutral-input idle completes 500 frames in 15,979,345 us = **31.290394 fps**,
with the queue drained. The legacy N4 walk remains diagnostic-only:
27.666 ms average / 55.494 ms worst, no floor fall-through and two events.
Host whole-recording N3 remains 63/125 with median 0.1574 / p90 1.9501.

All **28** N2/N2b/N2c/N4 walking PNGs preserve the previous candidate's pixels;
the seven N4 views were inspected together. Current control/Pak fixtures pass,
including all three reproduced frame-226 views with zero missing-room pixels
out of 59,200 sampled scene pixels. All **19** control PNGs preserve their
previously inspected reference pixels. Image comparisons are retained in
`inventory/temple-model-block-{walk,controls}-images-20261120-1.json`; the current
object-walk sheet is `diagnostics/temple-model-block-n4-walk-sheet-20261120-1.png`.
These do not replace the full AV or owner playtest requirements.

## Final standard AV-profile full-level proof and ready package

**Session 12975 is terminal, exit 0.** Baseline, all current menu/Pak controls,
and full `campaign/temple-model-block-final-av-20261120-1` pass. The latter has
all **26,529 exact host/ROM states**, zero position error, matching native event
order and recovery; 12,700 points / eight treasures / two hats / one death.
All **13,483 submitted frames complete**, including the same four retained-image
waits, in **431,341,822 us = 31.258272 completed fps**.

Worst standard AV-profile draw is **90.506 ms**, still input tick 13,887 / CSV state
13,888 / entering EXIT. This improves the previous 129.412 ms by about **30%**
but remains a visible hitch. Scene worst is 75.445 ms; average draw submission
6.127490 ms. Completion-fence measurements overlap CPU work, and the RDP busy
counter remains unsupported; they are not isolated GPU timings.

Recorder-inclusive footprint is **5,769,216 / 8,388,608 bytes**, including the
65,536-byte stack reservation. Static end 595,112, arena peak 4,954,968,
observed allocation peak 5,058,752; 6,153 allocation calls. The footprint is
57,344 bytes higher than the prior build, within the unchanged gate. All
28 residency changes / 13,511 prune audits pass; retained payload peak 288,840,
room/model/curve/sprite budgets unchanged.

Actual AI: **13,876,736 frames**, peak 19,072, RMS 1,708.4493; zero clipped samples,
zero underruns, zero mismatches across 30,720 audited samples. All four actual
opening/enemy/boss/exit images were inspected and preserve the previous full
AV pixels: `inventory/temple-model-block-av-images-20261120-1.json`. These
representative images do not establish continuous temporal or native fidelity.
All **86 host tests** pass (`temple-model-block-all-host-20261120-1.log`, session
43045 exit 0). The 567 source hashes were unchanged throughout verification.
Only the playtest guide's prose in `temple_playtest.sh` changed afterwards;
engine, converters and test inputs remain identical to the proof.

**Ready replacement owner candidate: `playtests/temple-polish-20261120-5/`.**
Package build session 50223 and actual launcher session 64947 both exit 0.
ROM **4,898,816 bytes**, SHA-256
`c4ba62a2088f8549b0d2b96b712295246af34bf2b1aa6f417082e4c6cc8fae2c`.
Its manifest verifies all 567 current source files and the ROM. The actual
launcher opened the candidate-5 window, a native screenshot showed filled
NGCAVE at HUD 0:11, and the emulator quit normally through its menu. CUA
confirmed ares stopped; the session log records the ROM unloaded. See
`launch-smoke.json`. Live windows were 31.35 / 31.12 / **27.52** / 31.35 / 31.08
fps. The remaining moving-scene slowdown is not erased by the passing idle
or full-run average. Candidate 4, its profile and saves remain intact.

Owner physical controls, listening and playthrough remain pending. No emulator
or test queue remains running. Keep Temple as the immediate milestone. Next
independent investigation: thirteen cold texture loads still took about 18 ms
at the crossing in the instrumented build. Compare the pinned SDK's compressed
and uncompressed CI4 containers in a fresh private diagnostic before changing
conversion, with identical decoded pixels, normal input, memory and size
checks. The current SDK defaults to compression level 1; no compression change
has been adopted. Preserve candidate 5 while the owner may play it, and never
start a competing emulator when an owner session is active.

## Private texture-container comparison in progress

`diagnostics/temple-texture-container-20261120-1` compares level-1 compressed
and plain CI4 containers using two ROMs with **identical executable code**
(text/rodata/data SHA-256
`4ddbc0bc04af363812e7bb3f93569af7ed5c6fbff780400d4399296773cf0dc2`).
All **89 decoded CI4 files**, including palettes/headers, are byte-identical to
fresh pinned `mksprite --format CI4 --compress 0` output. `mkasset --compress 0`
unpacks the existing compressed files without resampling. Sprite bytes change
from 172,599 to 197,224; the assembled diagnostic ROM changes from 5,029,888 to
5,046,272 bytes. All 105 nontexture filesystem files remain identical.
`container-proof.json`, `build-comparison.json`, private source, build logs and
both ROMs are retained; no public compression setting has changed.

**Session 44260 is active**: compressed normal-start replay first, then plain,
with a process-inventory check before each launch and state-parity checks after
each. Both stop after consumed input 14,020 and retain a completed EXIT image.
Use its actual handle and `run.log`; do not restart from a timeout. Candidate 5
and its saves remain unchanged. Performance, memory and actual-image results
are not established until the paired run finishes.

### Texture-container comparison completed; no change adopted

**Session 44260 is terminal, exit 0.** Both ordinary-start replays have
14,021 exact state rows / zero position error and 7,226 completed frames.
The completed EXIT images are pixel-identical and the plain view was inspected.
`comparison.json` retains attribution; the repeated compressed baseline agrees
closely with the earlier 18.172 ms measurement.

| Instrumented crossing | Compressed | Plain |
| --- | ---: | ---: |
| Thirteen cold texture loads | 18.174 ms | 17.446 ms |
| Scene maximum | 75.343 ms | 72.838 ms |
| Draw maximum | 88.571 ms | 86.308 ms |
| Partial-run recorder-inclusive footprint | 5,683,200 bytes | 5,687,296 bytes |

Only **728 us** is saved in the cold texture section. Other nested timing
changes cannot all be attributed to decompression, and the plain run's total
scene/draw submission times are slightly higher over the whole partial replay.
These are component observations, not new full-level acceptance results.
The decoded CI4 equality is established; performance benefit is too small to
identify compression as the major remaining cause or justify changing the
public conversion setting yet. Candidate 5 remains unchanged.

### Isolated loader benchmark

A second private diagnostic, `diagnostics/temple-texture-io-20261120-1`, loads
all 89 textures through three methods: compressed `asset_load`, plain
`asset_load`, and plain direct ROM DMA. It rotates method order by texture and
round, excludes one warmup round and times 801 loads per method. Every one of
**2,670 loaded buffers** matches the canonical decompressed bytes exactly.
This benchmark has no game simulation, audio, GPU scene or image output;
its results cannot be presented as normal-frame performance.

Session **48557** exits 0 with `MR64 DONE ok texture io`:

| Loader | Total for 801 loads | Average | Worst |
| --- | ---: | ---: | ---: |
| Compressed SDK asset loader | 508,384 us | 634.687 us | 705 us |
| Plain SDK asset loader | 558,929 us | 697.789 us | 748 us |
| Plain direct DMA | 466,069 us | 581.859 us | 651 us |

The plain SDK loader is slower in isolation. Direct DMA saves only about
53 us per texture relative to the compressed loader; adopting a new reader
from this result would not account for most of the observed 18 ms crossing
section. No public file-loading implementation was changed. The normal
`get_sprite` section also includes filename formatting, `sprite_load_buf`
validation/cache writeback and bookkeeping, and runs with the game's memory
and GPU/audio activity. The next useful measurement separates those stages
in the normal crossing rather than assuming the isolated-loader difference
explains the full context. Keep the proven container/data equivalence for a
later reader experiment if that measurement supports one.

Both diagnostics are terminal; no emulator remains running. Candidate 5's
ROM/profile/saves and public source are unchanged by these experiments. Owner
playtesting remains pending and the full-game/first-level acceptance goals
remain open.

## Normal-crossing sprite stage profile in progress

Private `diagnostics/temple-sprite-stages-20261120-1` uses the compressed,
unchanged candidate-5 data and ordinary replay. It retains the prior section
counters and adds five nested cold-sprite stages: **6 filename formatting,
7 SDK asset loading, 8 budget/capacity checks, 9 sprite validation/cache writeback,
10 ownership/cache bookkeeping**. Counter 1 remains the encompassing texture
load. Only the crossing window is active; no debug output occurs inside the
timed functions. Source hashes, private engine and build log are retained.
**Session 28191 is active**; poll that handle and its `ares/log.txt`. The run
stops after input 14,020, retains an EXIT image and needs state/pixel checks.
No performance conclusion or public source change follows from setup alone.
Candidate 5 remains intact. Do not start another emulator or edit this frozen
private source while it runs.

### Sprite stages completed; allocation observer under audit

**Session 28191 is terminal, exit 0.** It preserves 14,021 state rows exactly
and the retained EXIT pixels. At input 13,887 the encompassing texture section
is 18.436 ms, split into filename formatting **657 us**, SDK asset loading
**16,604 us**, capacity checks **44 us**, sprite validation/cache writeback
**950 us**, and bookkeeping **44 us**. Each has thirteen calls. The remainder
includes nested counter overhead; these measurements are not additive to the
parent scene/draw sections. Worst draw is 88.361 ms in this diagnostic.

Source inspection identifies a measurement distinction: the standard AV
profiler wraps every allocation and calls `memory_observe`, which invokes
`sys_get_heap_stats`/`mallinfo` each time. The isolated texture-I/O benchmark
has no such wrappers, and neither does the ordinary `n4_play` owner ROM.
The earlier term **“uninstrumented”** for the full AV figures was incorrect:
those runs lack the extra per-stage counters but retain allocator/heap and
1 kHz coprocessor instrumentation. Their recorded numbers and conservative
8 MiB proof remain valid at that scope; they are not precise ordinary-play
hitch measurements. Current summaries now say **standard AV profile**.
No end-user performance claim should be inferred from removing profiling cost.

Private `diagnostics/temple-memory-observer-cost-20261120-1` adds counter **11**
for heap-stat query time, and nested counter **12** for those calls made inside
`asset_load`. It retains the heap queries, all memory bounds and the normal
controller route, to measure rather than assume this effect. **Session 88970
is active**; poll it and its `ares/log.txt`. Source/FS are frozen. The run
stops after input 14,020 and still needs parity/pixel checks. Candidate 5 and
all public engine/converter code remain unchanged.

### Heap observer attribution completed

**Session 88970 is terminal, exit 0.** All 14,021 state rows and the EXIT image
match the earlier reference. At the crossing, **163 heap-stat queries consume
45.109 ms**, including **27 queries / 7.927 ms inside SDK asset loading**.
These costs are nested within the previously reported sections, and querying
also perturbs scheduling. Do not simply subtract them to infer ordinary play.
`analysis.json` retains all counters and parity/image checks.

### Lower-overhead observer control and transient-memory proof

Private `diagnostics/temple-cheap-observer-20261120-1` preserves the exact
conservative footprint calculation at every allocation and arena-growth hook,
but samples `sys_get_heap_stats` live-used bytes at start/frame/report only.
The latter is explicitly an **observed** diagnostic, not the 8 MiB gate.
This change is private and not in the public profiler or candidate 5.

The independent memory pulse allocates **3 MiB**, derives a lower footprint
bound from the actual payload's physical end plus reserved stack, then frees
it before the first frame sample. Both observers report the same conservative
**3,411,968-byte** peak, above the **3,404,696-byte** required lower bound.
A negative control removing allocation/growth observations reports only
**262,144 bytes**, below its 3,404,632-byte bound and correctly fails the check.
Live-used observations differ as expected: 3,146,848 bytes for per-allocation
sampling versus 1,112 bytes after the pulse is freed in the frame-sampled case.
That diagnostic difference must not be relabelled as memory saved by the game.

The pulse sessions 87379 (initial) and 15626 (trim/negative) are terminal. The
second host analyzer initially assumed `malloc_trim` must return 1; it returned
0 because `free` had already released the top arena. The corrected analyzer
checks the actual address lower bounds and the missed negative-control peak,
not whether the allocator releases the same memory twice. The retained first
assertion is a test assumption failure, not a failed footprint observer.
`pulse-trim-negative-proof.json` and `check_pulse.py` hold the corrected verdict.

**Normal-route control session 7738 is terminal, exit 0.** It preserves all
14,021 states and the EXIT pixels; the retained image was inspected. The
same partial recorder-inclusive peak is **5,687,296 bytes** in both controls,
with **4,079 allocation calls**. This does not replace full-level RAM proof.
`comparison.json` records the paired profile-method results:

| Crossing measurement | Per-allocation live-used query | Per-frame live-used query |
| --- | ---: | ---: |
| Draw maximum | 91.699 ms | 41.439 ms |
| Scene maximum | 77.039 ms | 35.497 ms |
| Model recording | 38.007 ms | 15.160 ms |
| Thirteen textures | 19.039 ms | 10.238 ms |
| SDK asset loading within textures | 17.098 ms | 8.377 ms |
| Heap-stat queries in update | 45.109 ms / 163 calls | 0.353 ms / one call |

This is a **measurement-method correction, not a new game optimization**.
The ordinary owner ROM never contained these allocation wrappers. Its observed
27.52 fps live window remains evidence of a real moving-scene slowdown. The
41.439 ms figure still comes from a partial diagnostic with a sampler, AV
recorder and per-stage counters; it is not an uninstrumented production bound.

Next: if adopting the lower-overhead profiler, retain allocation-level arena/
top footprint observations, label frame-sampled live-used statistics, integrate
the transient pulse and negative-control evidence, and run full-level AV/RAM
validation before superseding the standard results. Then target actual live
moving-scene performance using the ordinary loop, rather than further
optimizing heap-observer overhead. Preserve the ready candidate and first-level
feedback priority. No emulator or queue remains active at this handoff.

## Profiler correction adopted in tooling; full validation running

The public profiler now retains the tested allocation/growth-level conservative
footprint observations and samples expensive live-used statistics at start,
frame and report boundaries. Its log explicitly says
`MR64 heap_observer footprint=allocation used=frame`. `check_profile.py` reports
that scope and rejects a declared frame-only footprint observer. Historical
logs without the marker are explicitly labelled legacy-inferred; their
allocation-level footprint behavior is preserved for comparison.

Public asset-free `n5_memory_pulse` and `scripts/n64/memory.sh` allocate/free
3 MiB before a frame sample and check the actual payload-address lower bound.
The check is included in `check.sh`. Current actual-ROM verification
`diagnostics/temple-observer-memory-20261120-1` passes: required 3,403,000,
reported footprint **3,407,872 bytes**, with frame-sampled live-used bytes 1,112.
The prior independent negative still demonstrates why frame-only footprint
sampling is insufficient. Source test no longer depends on private counters.

All **88 host tests** pass (`temple-observer-all-host-20261120-1.log`, session
24507 exit 0), including explicit observer-scope acceptance/rejection and the
unchanged over-budget/completed-frame checks. Actual pulse session 89126 exits 0.
No game engine rendering, physics, input, assets or owner package was changed
by this tooling correction. Candidate 5's manifest remains its build-time
source record; current profiler/check tooling now intentionally differs.

**Session 71057 is active:** full normal Temple AV/RAM run
`campaign/temple-observer-final-av-20261120-1`, log
`diagnostics/temple-observer-final-av-20261120-1.log`. Frozen source hashes:
`diagnostics/temple-observer-final-source-20261120-1.json` (569 build/tool files).
Poll the same handle; do not restart or edit its engine/scripts during the run.
The full memory/frame/audio/state/capture proof is pending and does not inherit
completion from the partial controls. After it finishes, inspect its actual
captures and verify the ordinary play ROM still rebuilds identically from
candidate 5's frozen filesystem before claiming its behavior unchanged.

## Full corrected-profile validation completed

**Session 71057 is terminal, exit 0.**
`campaign/temple-observer-final-av-20261120-1` passes all 26,529 exact host/ROM
states, zero position error, native event order/regeneration, residency, music,
effects, actual AI and retained capture checks. All **13,483 submitted frames
complete**, with four retained waits, in **431,341,381 us = 31.258304 fps**.
The verifier explicitly reports footprint `allocation`, used `frame`,
`legacy_inferred=false`; neither the 8 MiB nor 30 fps gate was loosened.

Conservative recorder-inclusive footprint remains **5,769,216 bytes**:
static end 595,368, arena peak 4,954,712, observed used peak 5,058,752,
65,536 reserved stack bytes and 6,153 allocation calls. Frame-sampled used bytes
are observed, not a guarantee of the highest temporary live allocation; the
allocation/growth-level footprint and transient-pulse regression provide the
conservative gate. Actual AI: 13,876,736 frames, peak 18,952, RMS 1,707.6879,
zero clips/underruns and zero mismatches across 30,720 audited samples.

Worst draw is **43.330 ms**, still consumed-input tick 13,887 / CSV state 13,888,
entering EXIT; scene worst 35.018 ms. This supersedes the previous 90.506 ms
**profiling-method result**. It is not a new game speedup, nor a measurement
without sampler/recorder overhead. Actual ordinary-play timing remains separate.
All four current opening/enemy/boss/exit images were inspected and preserve the
previous pixels: `inventory/temple-observer-av-images-20261120-1.json`.
All 569 frozen build/tool hashes remain unchanged through validation.

Actual ordinary `n4_play` was rebuilt from current source with candidate 5's
frozen filesystem (session 40366 exit 0). The **4,898,816-byte ROM is byte
identical**, SHA-256
`c4ba62a2088f8549b0d2b96b712295246af34bf2b1aa6f417082e4c6cc8fae2c`.
`diagnostics/temple-observer-play-rebuild-20261120-1/comparison.json` records
that result. No replacement owner package is needed for a profiler-only change.

## Separate reviewable source slice

Draft [PR #60](https://github.com/chrissotraidis/montezumasreturn/pull/60), commit
`a2a7f530eea983e918200eea604fabf1be2e42df`, isolates the profiler, checker,
asset-free pulse regression and baseline hook on `codex/n64-heap-observer`.
Its clean worktree is `build/n64/worktrees/heap-observer-20261120-1`, based on
`390328b`. All **82 isolated-branch tests** and its actual memory-pulse ROM pass;
no Temple rendering changes are dependencies. PR files were verified: eight
source/text files, draft/open, no build data. Nothing is merged by this slice.

The main working branch remains `codex/n64-axis-radial` at `390328b`, with its
prior dirty work preserved. The profiler changes in that tree intentionally
match the isolated commit; do not overwrite/cherry-pick over its dirty copies
without integrating the existing work. The isolated worktree is clean. The
main worktree has 88 passing host tests including its other ongoing slices.

All verification processes are terminal; no emulator remains running. Next
first-level target: measure the ordinary live animated NGCAVE window around
10–15 seconds, which produced the real 27.52 fps owner-package window. The
existing idle gate starts after 1,000 warm ticks and does not cover that phase.
Use normal start and real neutral polling, completed-frame windows and fresh
labels; do not substitute another warmed idle average. Keep candidate 5 intact
and check for an owner ares process before any new emulator. First-level owner
feedback, physical controls/listening and full-game N5 remain open.

## Early ordinary-live NGCAVE window

The next ordinary-live measurement reproduces the early slowdown without
allocation hooks or the RCP sampler. Private frozen runs are under
`build/n64/diagnostics/temple-live-early-<variant>-20261120-1/`.
All start normally, retain real neutral joypad polling and measure ticks
626–938: 312 logic ticks, 156 rendered frames, NGCAVE throughout. The queue
is drained at both boundaries; the retained frame-469 PNG is transmitted
after the elapsed timestamp. Every run terminates with the expected
`fail live early performance` result. The 30 fps requirement is unchanged.

| Variant | Completed fps | Interpretation |
| --- | ---: | --- |
| baseline | 27.819358 | Ordinary live path; no allocation/RCP profiler. |
| cost | 27.887251 | Lightweight aggregate call timings. Draw includes waits. |
| cache | 27.803472 | Exact-key request/miss counters. |
| two-way | 28.540055 | Private 128-entry, two-way FIFO pose cache. |
| four-way | 29.078470 | Private 128-entry, four-way FIFO pose cache. |
| keys | 27.824578 | Diagnostic key trace with extra BSS; not acceptance timing. |
| angles | 28.522934 | Immutable rotation-segment angular-parameter cache. |
| combined | 29.150961 | Angular parameters plus four-way LRU pose cache. |

No prototype is adopted into public engine source or candidate 5. The angular
prototype preserves 257,040 host samples bit-for-bit against the unchanged
public sampler across all 68 clips; this establishes arithmetic equivalence
for those samples, not full-ROM acceptance. Its oracle build emitted SDK
version warnings; rebuild consistently with the selected SDK before promotion.
The exact-key trace records 26,174 requests without overflow. Offline cache
simulation reproduces the measured direct-cache misses before exploring
alternatives; it shows diminishing returns from merely increasing capacity.

The cost run attributes 2,332,294 us to 156 draw calls, 1,026,116 us to 312
player steps and 856,542 us to 312 animation steps. These totals include
call-path waits where applicable and do not alone prove CPU saturation.
Next diagnostic: split baseline draw into room rendering, object posing and
submission, HUD, audio and queue waits before choosing another optimization.

All eight frame-469 images match every baseline pixel. The baseline image
was visually inspected: filled NGCAVE at HUD 0:15, no obvious missing surface
in that view. This single pose does not prove absence of flicker during play.
Metrics and pixel comparison are saved in
`build/n64/diagnostics/temple-live-early-analysis-20261120-1.json`;
individual source manifests, logs, ROMs and images remain private.
Owner physical controls, listening and ordinary playthrough are still pending.

## Corrected early window and owner candidate 6

The [completed early-scene loop](../temple-early/RESULT.md) now records the
accepted exact caches, HUD command reuse and corrected prior-use fence.
Ordinary early/steady gates pass at 30.510595 / 31.258661 fps. Full AV preserves
26,529 states and all four reference images, completes all 13,483 frames at
31.258231 fps, and uses 5,789,696 / 8,388,608 bytes. The intermediate HUD drain
regresses to 69.615 ms and is rejected before packaging; its fence correction
returns the worst draw to 44.130 ms. The transition still hitches.

Session 95931, package 50883 and actual launcher 6366 are terminal exit 0.
Candidate 6 is packaged, source/ROM hashes verified, native FUNNEL/NGCAVE views
inspected, normal menu quit confirmed and process stopped. Actual launch
windows include 29.92 fps, so smoothness remains open. Candidate 5/saves are
preserved. Owner controls/listening/completion remain pending; full-game N5
is not complete. The source-only profiler draft PR #60 remains separate.
