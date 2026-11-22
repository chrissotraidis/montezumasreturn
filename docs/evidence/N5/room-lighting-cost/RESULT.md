# Room lighting CPU cost — verified optimizations

Status: **TEMPLE STATE/IMAGE/AV/SAVE CHECKS PASS; BROADER FIDELITY/LOCAL PACING OPEN.**
Source is developed on `codex/n64-continuous-fireballs`. Candidate 20
and its saves remain unchanged. The private evidence root is
`build/n64/diagnostics/cat-lava-20261122-1`; assets, traces, captures and ROMs
remain ignored. Full N5 remains open.

The corrected [palette transfer](../room-palette-transfer/RESULT.md) remains
in use. These optimizations preserve that variant's output. They do not
establish native pixel parity or correct all reported texture problems.

## Changes and evidence

Per-room counters distinguish source changes, shader misses and cached-color
copies. Five rooms account for approximately 96% of measured shade work:
PLACE, ENTERT, JEFFER, NGCAVE and BRIDGE. The diagnostic run preserves all
26,529 gameplay rows and 14 images (`palette-cost-parity-1.json`,
`palette-cost-images-1.json`). A host source-shape study shows that most hot
sources move; an intensity-only cache would have limited applicability.
Vertex deduplication offers only about 6% fewer weighted shader evaluations.
Neither proposal was implemented.

The normal LV05 room path now caches immutable physical vertex positions and
inverse-transpose normals after the first successful draw. The cache allocates
206,304 bytes for Temple (8,596 vertex slots). General moving/sheared/mirrored
component draws keep their existing transform path. Room stream eviction does
not invalidate the immutable geometry/material frames. The complete route
retains every state and all 14 images (`palette-frame-parity-1.json`,
`palette-frame-images-1.json`). Measured total shade preparation falls from
75.070 to 45.057 seconds in those raw runs.

Palette-row selection uses bounded integer rounding in place of library
rounding calls. Only the encoded high byte is observed; the changed half-tie
rule yields the same byte at every row boundary. An independent old/new C
comparison covers 320,200 cases, including 21,336 boundary samples, with zero
output or validation differences (`palette-arithmetic-fit-1.json`).
RGB conversion similarly preserves the original float multiply and performs
rounding in double before the integer cast; equal albedo channels reuse the
first channel. An old/new comparison covers 613,780 cases, including 13,770
boundary cases, with zero differences (`color-arithmetic-fit-1.json`).
The updated synthetic shader primitive passes in ares.

Scene/body binding caches inverse own-placement directions once. Current parent
bases are still applied at every update in the original arithmetic order.
Zero directions still validate all current basis components. Invalid binding
is transactional. Tests include nonuniform transforms, rebinding, singular
placement and nonfinite current bases. Every one of 26,528 per-tick serialized
snapshot hashes agrees with the prior implementation, including a second route
with reset/read at ticks 100, 12,000 and 24,600
(`frame-snapshot-parity-2.json`, `frame-snapshot-parity-3.json`).

Objects with no draw batches in any model node now skip empty draw preparation.
Temple has 114 such instances out of 318. Collision triangle counts are not used
as a visibility shortcut. Bodies, controller updates, animation, attached poses,
particles and gameplay simulation continue normally. Manually initialized object
contexts without the optional model mask retain their existing behavior.

## Full-route results

Both `lighting-fast-ares-1` (frame/math/binding caches) and
`lighting-empty-ares-1` (also skips empty model draw work) finish Temple with
13,483 frames, 12,700 points, eight treasures, two lives and one death.
All 26,529 gameplay rows match every logged field exactly, and all 14 captures
are pixel-identical to the corrected palette reference
(`lighting-{fast,empty}-parity-1.json`, `lighting-{fast,empty}-images-1.json`).
The WATERWAY frame 5,602 was inspected again; the corrected ledge retains texture.

Raw mean draw time falls from the palette reference's 12.077 ms to 10.236 ms
with the combined caches, then 9.412 ms with empty-model draw work skipped.
The last run reports raw mean logic 14.217 ms and worst draw 67.050 ms.
Raw counters include instrumentation/layout effects and do not prove completed
30 fps or a RAM gate. The previous AV result (22.772539 fps) belongs to an older
variant. A completed diagnostic replay also preserves all 26,529 states / 14 images
(`lighting-meter-audit-1.json`). Scene-light updates consume 127.111 seconds
over 26,528 ticks, averaging **4.791 ms per logic tick**. This accounts for
much of the previously unattributed CPU cost. A private short-run diagnostic
now splits validation, staging copies, frame callbacks, controllers and commit
copies before choosing the next optimization. Later completed-frame AV and LV05 earned-Pak checks are recorded below.
Shared Spikes, secondary emulator, physical hardware and owner promotion
remain open.

All 144 host tests pass in 24.126 seconds before the empty-draw change
(`host-tests-lighting-cost-1.log`). The final measured source also passes all 144 host tests in 27.492 seconds
(`host-tests-lighting-meter-1.log`). The unused hardware-sqrt experiment was removed: its
2,000,009-case N64 comparison passed, but the measured microbenchmark gain did
not justify a broad math change. Its sources and results remain private.

## Scene transaction copy investigation

The private first-8,192-input breakdown retains an exact gameplay prefix and
finishes normally (`scene-cost-audit-1.json`). Per tick it measures staging
copy 2.030 ms, commit copy 2.187 ms, body frames 0.389 ms, controllers/order
0.264 ms and initial validation 0.098 ms. Fine-grained timers perturb these
values; this is attribution, not an fps measurement.

The next change stages and commits full state only for active controllers and
active-to-inactive transitions. Already inactive controllers freeze as before;
every non-template callback is still invoked in definition order, validation
and shared random/order behavior remain transactional, and live state addresses
remain stable. No update frequency or lighting fidelity is reduced.
A regression exercises repeated frozen updates and a subsequent callback failure
to catch stale scratch being committed. All 144 host tests pass in 25.410 seconds
(`host-tests-scene-sparse-1.log`). Every 26,528 per-tick snapshot hash agrees with
the previous transaction implementation, both normally and with reset/read at
100, 12,000 and 24,600 (`scene-sparse-snapshot-parity-2.json`,
`scene-sparse-snapshot-parity-3.json`). Actual N64 normal replay also passes: all 26,529 gameplay rows and 14
captures remain exact (`scene-sparse-audit-1.json`). Scene-update CPU time
falls **4.791 → 0.767 ms/tick** (127.111 → 20.362 seconds across 26,528
updates). Raw mean logic falls **14.259 → 10.277 ms**, mean draw is
**9.134 ms**, and worst draw remains **68.195 ms**. These are raw diagnostic
counters, not completed-frame fps. The actual N64 scene lifecycle/snapshot
primitive passes (`scene-sparse-primitive-ares-1`).
The new completed-frame SDL/video-sync AV run is in progress
(`scene-sparse-av-ares-1`); its fps, RAM and four AV windows remain pending. Source/ROM hashes are retained in
`scene-sparse-source-1.json`.

## Completed AV and earned Controller Pak

`scene-sparse-av-ares-1` finishes with all 26,529 gameplay states matching the
host reference. The completed-frame gate passes at **30.0592176 fps** over
448.547936 seconds: **13,483 submitted / 13,483 presented**, exactly four retained
capture waits. The 30 fps margin is narrow. Conservative recorder-inclusive
footprint is **7,219,200 / 8,388,608 bytes**, including the 65,536-byte reserved
stack; this is emulator RAM evidence, not a physical-hardware measurement.
The worst measured draw is still **71.311 ms at input 1,571**. A whole-route
average pass does not close local hitches or prove native rendering fidelity.

All four actual AI/framebuffer windows pass and were inspected individually.
Audio counters report 14,427,136 frames, zero clips, zero underruns and zero
mismatches across 30,720 audited cached samples. Residency assertions pass:
28 set changes / 13,511 prune audits, bounded room/model/curve/texture caches.
The residency verifier now recognizes LV05's unchanged LV04 room/link layout;
its result on the earlier LV04 Temple proof remains identical. Evidence is
`scene-sparse-av-{profile,parity,captures,audio,residency}-1.json`.

`scene-sparse-pak-write-1` earns the ordinary input-24,000 checkpoint,
saves **12,810 bytes**, resets and restores the same snapshot/transforms, then
finishes Temple with all 26,529 states and all 14 images unchanged.
A fresh `scene-sparse-pak-read-1` resumes that note and matches all **2,529**
remaining states. Three later reader images exactly match the full writer;
the initial reader view has no corresponding ordinary writer capture.
The Pak remains byte-identical after reading, SHA-256
`f896e61350fe5db1767f9f55f74923633e0dff00753746b27affe509a4d7567a`.
It also equals the preserved prior controller-only earned note. Probe modes
are separate while all 198 other staged files agree with the normal LV05
bundle. See `scene-sparse-pak-audit-1.json` and
`scene-sparse-pak-assets-1.json`.

Consecutive normally scheduled draws around the early transition, WATERWAY and
boss checkpoint are being captured separately. This diagnostic adds captures
without forcing extra render cadence; visual/temporal inspection is pending.
No new owner package or physical/secondary-emulator pass is claimed.

A separate optional Spikes-controller host start rejects controller 26 / event
243 / instance 208 in HDKEE: its anonymous point light has authored BODY_ROTATION
(0,-1.57,0), and body binding currently requires an identity geometry basis.
The established Spikes bundle is unchanged. The failure remains explicit while
a read-only native observer checks this light's placement semantics. This is
not a reason to relax the guard without evidence, nor a new Spikes runtime pass.

## Consecutive-frame inspection

`temporal-views-1` completes the same 26,529 states / 13,483 draws with **364**
actual images: 80 normally scheduled views in inputs 1,500–1,660, 121 in
10,590–10,830, 151 in 23,900–24,200, and ordinary event views (overlaps counted
once). No additional render cadence is forced. All 14 ordinary reference images
remain pixel-identical; no capture request is missed and the frozen diagnostic
source manifest is unchanged (`temporal-views-1/audit.json`).

The complete 22-image close-ledge sequence and sampled early/boss contact sheets
were inspected, alongside the broader WATERWAY turn sheet. Across those 22
ledge views (ticks 10,766–10,806), the fixed 60x50 ROI retains at least
**2,960/3,000 nonblack pixels**. This supports texture retention on the reproduced
ledge through this turn. Individual captured draws wait for the RDP, so these
images do not prove absence of every asynchronous live-play flicker or establish
whole-scene native parity. Broader native fidelity/local hitches remain open.

The large black-and-gold foreground polygon in the boss sequence also appears
in the native renderer: retained native frames 46,980 and 48,960 in
`build/n64/diagnostics/temple-projection-20261121-1/native` show the same kind of
near-camera surface. That diagnostic overrides the camera only in TREASURE,
not these PLACE views. The nine-frame native contact sheet was inspected
(`native-boss-review-initial-1.png`). Poses, animation phase and viewport differ;
this is evidence of the surface's native presence, not a matched-pixel proof.
No speculative geometry repair is made for that observation.

The subsequent point-light geometry-basis admission is documented separately
in [its evidence](../point-light-geometry-basis/RESULT.md). It is a later source
revision; the 30.059-fps proof above remains attributed to the pre-admission
source. A fresh Temple AV check of the updated source is in progress.

The latest point-frame source revision now also passes Temple AV at
**30.2920870 completed fps / 7,256,064 bytes**, with 26,529 exact states, four
pixel-identical reference AV images, clean audio/residency and unchanged frozen
source hashes. Worst draw remains **72.305 ms at input 1,571**. See
`point-basis-av-audit-1.json` and the point-frame evidence for this newer binary;
the earlier 30.059-fps result remains attributed to its earlier frozen source.
Spikes ROM/Pak/AV checks are running; owner candidate 20 remains unchanged.
