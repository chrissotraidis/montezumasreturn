# Late Temple boss pacing investigation

Status: **PASSED — scoped Temple/T2 runtime, visual, memory and save gates.**
Candidate 18 packages this verified source.
Candidate 17 remains the verified owner build. Full N5 remains open.

## Reproduction and narrower measurement

The candidate-17 production interval at inputs 23,000–24,000 was 28.598 fps,
despite its passing full-route completed-frame average. A fresh private ROM
replays the first 25,000 normal inputs with the same engine/assets and no
retained AV windows. It accumulates section times in that interval and prints
after timing ends. `temple-boss-window-20261122-1` reproduces **28.580168 fps**,
preserves all **25,001 states exactly**, completes all **12,718 frames**, and
passes actual audio counters with zero clips, underruns or coherent-read errors.
This prefix diagnoses the production issue; it does not replace production
AV, memory, framebuffer, save or full-route gates.

Player updates cost 7.700 ms/input over the measured interval. Draw submission
costs 5.723 ms/rendered frame. Scene/HUD/audio timing nests inside draw; GPU
completion latency overlaps CPU work and is not an additional exclusive phase.

`temple-boss-window-20261122-2` adds 100-input phase/physics buckets and a 1 ms
EPC sampler enabled only inside the measured player updates. It also preserves
25,001 states, completes every submission and passes audio counters. Source
manifests remain unchanged. Its extra 512 KiB sampling table and interrupt work
perturb timing; interrupt-disabled code is undersampled. These are diagnostic
results, not accepted production footprint/frame-rate claims.

Inputs 23,000–23,500 remain near 31.25 fps. The slowest 100-input intervals
from 23,600–24,000 measure 23.38–24.20 fps, with player cost rising to
10.62–13.00 ms/input. Existing sweep counters rise to 5.97–7.96 ms/input.
Of 8,090 player EPC samples, 1,697 land in `world_closest_on_tri`, 953 in
`bodies_step`, 890 in `substep`, 611 in `world_tri_query_indexed`, 427 in pose,
414 in `bodies_query`, and 339 in `local_touch`. Symbol mapping uses this
ROM's own ELF. The result identifies collision/pose costs without attributing
whole-level counters to this local interval.

## Small-model bounds: rejected for performance

The active PLO/PLBUTT collision models have 12/14 triangles, below the existing
16-triangle bounds-cache cutoff. Their bodies report 3,344/8,242 queries and
40,128/115,388 tested candidates in the measured interval. A fresh control
experiment changes only that cutoff from 16 to 8, using diagnostic 1's smaller
profiler and unchanged inputs/assets.

`temple-boss-bounds-20261122-1` preserves all 25,001 states, completes all
12,718 frames and passes audio counters. Separate synthetic 8/12/14/16/32
triangle probes pass ordered contacts, normals, velocities, texture identity,
cache reuse and eviction/rebuild behavior. The runtime benefit is insufficient:
**28.580168 → 28.481888 fps**, with player cost 7.700 → 7.651 ms/input.
Private prefix footprint rises 4,696,064 → 4,737,024 bytes. The change is
**not promoted**. Production/image/Pak/T2 gates are not claimed for it.

## Hot code placement: insufficient benefit

`temple-boss-layout-20261122-1` changes only placement annotations for
`local_touch`, `bodies_query`, `world_closest_on_tri`,
`world_tri_query_indexed` and `substep`, using the existing N64 plain-text
section mechanism. Arithmetic, contacts and the original bounds cutoff stay
unchanged. All 25,001 states, 12,718 completed frames, audio counters and frozen
hashes pass. The window improves only **28.580168 → 28.724085 fps**, with player
cost 7.700 → 7.603 ms/input. Actor time rises 1.059 → 1.225 ms/input and private
prefix footprint rises to 4,732,928 bytes. This does not resolve the dip and is
**not promoted**. Full production/image/Pak/T2 checks are not claimed.

## Room/model query attribution

`temple-boss-query-20261122-1` completes all 25,001 exact states and 12,718
frames, with clean actual audio and unchanged frozen source. It counts and
times queries only inside player updates at inputs 23,000–23,999; per-call
clocks and counters perturb its timing, so these are attribution measurements.
Room queries: 13,658 calls, 83,381 candidates, 62,295 closest-point evaluations,
17,754 contacts and 0.892431 seconds. Model queries: 11,506 calls, 154,396
candidates, 116,354 closest-point evaluations, 16,028 contacts and 1.633405
seconds. Closest-point regions for models are entirely vertices/edges; the
interior-face branch is never selected in this interval.

The pinned SDK enables `-ftrivial-auto-var-init=pattern`. Disassembly confirms
that the current closest-point routine fills five temporary arrays with the
pattern, then overwrites their components in loops. A private explicit-vector
initializer experiment preserves the same arithmetic and moves the `bp`/`cp`
initializers to their existing use sites. Its host differential matches the
pre-change loop implementation in all 524,288 randomized/boundary/degenerate
cases across five coordinate scales. N64 disassembly removes the initial
pattern-fill sequence and reduces the stack frame from 80 to 48 bytes.
`temple-boss-vectors-20261122-1` then preserves 25,001 exact states and all
12,718 completed frames, with clean audio and unchanged frozen source. The
window improves **28.580168 → 29.014401 fps**; player cost falls 7.700 →
7.452 ms/input. This is useful but does not resolve the dip alone.

## Exact body queries within a physics tick

A host-only query-key diagnostic preserves all 25,001 state rows. Of 19,666
queries over 1,000 player ticks, only 12,294 inputs are unique within their
tick. An eight-slot FIFO finds 7,364 exact repeats. The first private host
attempt incorrectly passed engine-action masks as feedback key masks and did
not filter entity rows from the CSV; it failed verification and is retained.
The corrected fresh run uses the documented feedback mask mapping and passes.

The proposed body-query cache is reset by `gather_tick` before every player
update. Its eight bounded slots match position/reach bit for bit and retain
up to 64 ordered contacts, including normals, distances, surface displacement,
damage, flags and texture IDs. Hits replay every callback; overflow keeps
forwarding the full original query and prevents retaining an incomplete result.
Room changes that use the existing direct-query fallback remain direct.
No poses, collision geometry, input cadence, assets or save layouts change.

`temple-boss-body-cache-20261122-1`, including the initializer change, preserves
25,001 states exactly, completes all 12,718 frames and passes audio counters
and frozen hashes. The measured window improves **28.580168 → 31.174715 fps**;
player cost falls **7.700 → 6.149 ms/input**. Private prefix footprint is
4,724,736 bytes, versus 4,696,064 in the control. This is not a production
footprint or full-route frame-rate claim.

The full host route preserves all **26,529 states**. Its entire 26,529-row
contact stream is byte-identical to the uncached control, SHA-256
`149ac52c0885790693de3c9e4d3159edb5fb1bdcfbea5ecd0a001c66cea31c73`.
Focused synthetic tests cover ordered callback fields, exact reach keys,
eviction, tick reset, empty results, the 64-contact fit and 65-contact overflow.
All **109 host tests pass**. After correcting the new synthetic test's header
include path, its eight focused tests pass and the actual N64 FPU differential
matches all **524,288 cases**. The full production result follows; Paks, dense images, shared T2, delivery
and owner acceptance remain unverified for this change.

## Full Temple production

`temple-boss-av-20261122-1` preserves all **26,529 states exactly**, native
room/score/kill/life/completion order and earned finish. All **13,483 submitted
frames complete**, with four retained-image waits, **31.258216 fps** and
**6,436,864 / 8,388,608 bytes**. The footprint increases 20,480 bytes from
candidate 17. Actual AI totals 13,876,736 frames, peak 18,776, zero clips,
underruns or coherent-read mismatches (30,720 audited values).

The production interval 23,000–24,000 improves **28.598378 → 31.106041 fps**.
Sampled backlog at 24,000 falls **1.515021 → 0.105562 seconds**. The full-run
average remains cadence-limited at 31.258 fps; the local window establishes
the pacing benefit. Mean player time falls 5.490 → 5.384 ms/input, while mean
draw rises 4.900 → 5.000 ms. Worst draw falls 30.919 → 30.113 ms at input 1,571;
worst player time rises 35.283 → 35.984 ms at 1,602. This does not establish
every combined logic/render deadline or eliminate all local hitches.

All four actual AV images were inspected and match candidate 17 pixel for
pixel. Source remains frozen. All seven baseline ROMs and N3 routes 5/5 pass, with
packed rendering, enclosed-room clipping, shared-model matrices, cached HUD,
adjacent-room precision/command binding and allocation-footprint checks.
Early animated/live steady NGCAVE complete at **31.243879 / 31.259648 fps**
with real joypad polling and drained queues. Scripted menus/restart and Pak
failure/media fixtures pass. Earned current/older Pak continuations, 775 dense
images and shared T2 validation are running serially. Those remaining gates
and owner delivery have not passed yet.

Private diagnostics, ROMs, converted data, logs, captures and traces remain in
ignored `build/n64/diagnostics/`. Original disc/extraction and candidate 17 are
unchanged. Physical hardware, owner controls/listening, native fidelity and
full-game completion remain separate open requirements.


## Temple earned and older saves

`temple-boss-pak-20261122-1` preserves all 26,529 writer states, the native
completion order, host snapshot round trips and all 2,529 fresh-process
continuation states. Its earned 13,853-byte record reloads normally. Actual
writer/reader audio counters pass with no clips, underruns or coherent-read
mismatches. Legacy and camera-feature saves each preserve all 2,529 remaining
states with clean audio. All three reader Pak images remain byte-identical
to their supplied checkpoint images.

All 26 current-writer/current-reader/older-reader images were inspected and
match candidate 17 pixel for pixel. Dense main/side captures and shared T2
AV/Pak/newest/fallback checks remain underway; no new owner build is claimed.


## Dense route framebuffer regression

The main and side routes preserve **26,529 / 21,922 states**, with clean audio.
All **529 main + 246 side images** match candidate 17 pixel for pixel, with
identical tick/eye/yaw/pitch/room metadata. Exact identity transfers the accepted
visual review; representative new frames, including the known TREASURE source
opening and final side views, were inspected. Main retains its known 29
exposed pixels at tick 26,077 / frame 13,513; side has zero exposed background.
This preserves the existing native coverage classification and does not claim
new native fidelity. Both private 122-file capture manifests and all 631 public
source hashes remain unchanged. Shared T2 results follow.


## Shared T2 validation

`temple-boss-t2-av-20261122-1` preserves all **33,927 states exactly**, completes
all **23,937 frames** at **30.879974 fps**, and measures **6,289,408 bytes**
(+12,288 versus candidate 17). Two earned 11,707-byte save generations, their
round trip and the unrelated 512-byte Pak sentinel pass. Save asset ID
`78d03c25`, flags 31 and SV05 layout are unchanged. Mean player cost falls
5.894 → 5.686 ms/input; mean draw rises 3.685 → 3.694 ms. Worst draw falls
27.619 → 27.205 ms; worst player time rises 26.789 → 26.895 ms. Late local
stalls and the previously documented native motion/AI differences remain open.

Actual AI totals 24,736,768 frames, peak 20,843, with zero clips, underruns or
coherent-read mismatches (61,440 audited values). All four AV images were
inspected and match candidate 17 pixel for pixel. Fresh-process newest and
corrupt-newest fallback each preserve all **7,080 continuation states**, clean
audio and unchanged media. All sixteen reader images were inspected and match
candidate 17 and each other exactly.

All validation sessions are terminal. The frozen 631-file public manifest and
both 122-file private capture manifests remain unchanged. The shared SDK is
clean at `39d0d6096130836a65710da6730290701d060272`; protected root source hashes
remain unchanged. Source merge, owner packaging and GUI launch/render/shutdown pass as recorded
below. Physical controls/listening and owner acceptance remain pending. Full N5 remains
open, including later campaign content, ending, full cartridge and fidelity.


## Candidate 18 owner package

`build/n64/playtests/temple-polish-20261122-18` comes from clean source
`bddb7fa712d331d09ab47602e02a00302c420044`, merged in
[PR #80](https://github.com/chrissotraidis/montezumasreturn/pull/80) as
`bcfd4bb3c88aa7506d1876bd1ce5e2dc4720ff59`. All **585** package source hashes
match that commit, current code and merged main. The ROM is **5,046,272 bytes**,
SHA-256 `434fe90360879ff09951fb4816722d8c0f46a7b1de7efd02266df02bc397ce6b`.
The root checkout's same relative playtest path contains the Finder shortcut.
Candidate 17 and its saves remain unchanged. The private guide clarifies the
shared candidates 16–18 save format and remaining visual/frame-hitch limits.

The actual root Finder shortcut loads the ROM once and renders NGCAVE at
TIME 0:35 without reload. The saved 03:13:40 screenshot (TIME 0:51) was
inspected. Normal Quit unloads the ROM, then closes the emulator; final app
inventory confirms ares stopped. This verifies launch/render/shutdown, not
physical controls, listening, GUI save/load or owner acceptance. Full N5
completion remains open.
