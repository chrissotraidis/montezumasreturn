# Cold object poses and lighting code placement

Status: **TEMPLE/SPIKES AV, NORMAL IMAGES, FRESH PAK AND CONTROLS PASS.**
Source PR #92 is merged as `0ddbbc9`; candidate 23 packages that clean merge.
Candidate 22 remains unchanged.
Private evidence root: `build/n64/diagnostics/cat-lava-20261122-1`.

The previous production worst draw is 44.515 ms at input 16,608. A private
17,000-input diagnostic attributes PLACE's first appearance to 4.003 ms of
setup, 11.109 ms of shading and 14.255 ms of object work. Its 17,001 gameplay
states match exactly; three transition images match, and the cold transition view was inspected.
The additional object trace identifies GOG's 26-node hierarchy: 3.893 ms of
initial geometry recording and 5.557 ms of initial pose construction.

A shader-inlining experiment preserves all 17,001 states/three images and
600,000 host scalar/RGBA comparisons, including 10,000 invalid inputs. It makes
cold shading slightly worse and is discarded (`late-shader-inline-1/audit.json`).
The first host compile lacked the explicit SDK and failed linking; the corrected
SDK/compiler invocation passes (`differential-2.log`).

An object initialization prototype primes both existing pose-matrix sets and
tries preloading geometry under a 128-KiB budget. Geometry exceeds that budget
at 150,816 bytes/16 models, so all new command blocks are freed and persistence
is declined. Pose initialization remains effective: GOG's first pose takes
44 microseconds. All 17,001 states/three images match; serialized worst draw
falls 66.965 → 60.441 ms (`late-object-prewarm-1/audit.json`). The proposed
public source retains only initial pose preparation, using existing buffers
and normal pose-key invalidation. It changes no command-cache policy.

## Full pose-only trial: correct output, worse performance

All 145 host tests pass in 29.520 seconds. The actual pose-only Temple AV run
preserves all 26,529 gameplay states and four reference images; audio/residency
checks and completed-frame/RAM gates pass. However, frame rate falls
30.563593 → 30.111592 fps, mean draw rises 9.586 → 11.114 ms and worst draw
rises 44.515 → 51.807 ms, now at input 1,603. Footprint is 7,206,912 bytes.
Room shade totals rise substantially despite identical cache hit/miss counts.
This variant is not accepted (`pose-prewarm-av-audit-1.json`).

## Controlled layout investigation

The enabled/disabled test uses identical executable text/data/rodata and
separate one-byte configuration assets. Both actual settings are checked in
the logs. All 2,001 states and three images match; ENTER shading takes
19.405 ms enabled and 19.535 ms disabled. The first disabled build accidentally
kept the enabled ROM after rebuilding only DFS; it is retained as an invalid
control. A forced repack supplies the verified disabled run
(`pose-layout-switch-1/audit.json`).

These results suggest code-placement sensitivity rather than an inherent shader
cost from initializing poses. In the production binaries, `draw_lit_batches`
stays at `0x8001c3a0` (size `0x920`), while `lights_point_strength` moves from
`0x80040a40` to `0x80040b40` (size `0x2cc`). The VR4300 has a 16-KiB,
direct-mapped instruction cache; overlapping cache indices offer a plausible
cause. This is an inference, not measured instruction-cache miss counts or a
physical-hardware result. See the [NEC VR4300 manual](https://n64dev.org/p/U10504EJ7V0UMJ1.pdf).

A private N64-only 4-KiB point-kernel alignment trial moves that kernel to
`0x80041000`, its source helper to `0x80042000` and shader to `0x80042600`,
without changing arithmetic, validation or update frequency. Its actual full
AV run is `pose-point-align-1/ares`; hashes are in that directory's `source.json`.
It completes with **26,529 exact states**, **13,483 completed frames**,
**30.672495 fps** and **7,260,160 / 8,388,608 bytes**. Worst draw improves
**44.515 → 40.365 ms**, now at input 1,571; mean draw improves
**9.586 → 9.490 ms**. The footprint rises **40,960 bytes** relative to candidate
22 and remains below the unchanged RAM cap. All four AV images are identical
and were inspected individually; audio and residency checks pass
(`pose-point-align-1/audit.json`). Local hitches still exceed one frame interval.

The public rebuild initially differed in debug line metadata after a two-line
comment was added. Keeping the annotation's original line layout resolves that
metadata difference: the canonical AV ROM is **byte-identical** to the measured
private ROM. Source/ROM hashes and the identity assertion are retained in
`pose-prewarm-aligned-source-1.json`. The actual N64 light primitive also passes.
The canonical normal replay retains all 26,529 states and all 14 images. Its
fresh earned-Pak reader retains all 2,529 states/four images and leaves media
unchanged; pause/restart and menu save/load fixtures pass with clean audio
(`pose-prewarm-aligned-gates-audit-1.json`). Shared Spikes also completes with 33,927 exact states, all 23,937 submitted/
presented frames, 30.717955 fps and 6,445,056 bytes. All four AV images are
unchanged and were inspected; audio/residency checks pass. Relative to the prior
compact-codec prototype, average fps falls slightly from 30.782560 and footprint
rises 45,056 bytes; worst draw improves 27.401 → 27.078 ms. This is a current
final-selector runtime result, separately attributed from the earlier prototype.

Its two earned notes remain 14,131 bytes with the unrelated 512-byte note
preserved. The entire Pak is byte-identical to the prior earned media. Fresh
newest-generation and corrupt-newest fallback readers each match all 7,080
states and eight images, preserve the unrelated note, and leave input media
unchanged. Evidence: `pose-prewarm-aligned-t2-audit-1.json`,
`pose-prewarm-aligned-t2-notes-1.json` and
`pose-prewarm-aligned-t2-readers-audit-1.json`. Candidate 22 is unchanged; broader fidelity, physical testing,
owner acceptance and full N5 remain open.

## Owner package and actual live limitation

Candidate 23 contains 619 source files matching merge `0ddbbc9` and 196 core
assets matching candidate 22. Its 5,177,344-byte ROM has SHA-256
`e9bd170779ad2cecc9a9019b1a9e2a48b396d08e80a0fb31313e45cde2a1b61f`.
The direct launcher renders NGCAVE on its first load (first observed TIME 0:46),
without reload. The saved TIME 2:17 screenshot was inspected. Normal Quit first
unloads the ROM, then closes ares; native inventory confirms it is no longer
running. Package evidence: `owner23-package-audit-1.json`.

The actual GUI session reports early five-second submitted-draw windows of
28.11, 23.74, 25.67, 26.59 and 28.33 fps, before reaching approximately 30 fps.
Candidate 22 also reports early sub-30 windows (minimum 23.91 fps). These live
counters have a different scope from the drained full-route AV benchmark above.
The benchmark pass does not close sustained live frame rate or local hitches.
The GUI build also has different code addresses; cache-placement sensitivity
remains a hypothesis, not a confirmed explanation for the live slowdown.
Physical input/listening, GUI Pak, broader visual fidelity and owner acceptance
remain open. Candidates 21–23 share the profile; builds 20 and earlier need a
new save when switching. Earlier folders/saves and the root shortcut are preserved.
