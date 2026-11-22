# Collision-grid bounds reuse

22 November 2026. Scoped runtime verification passes. Source `e6d2d73` is merged
in [PR #85](https://github.com/chrissotraidis/montezumasreturn/pull/85).
Candidate 20 packages the verified source. Full N5 remains open.

## Cause and change

The early NGCAVE → NSHOOT transition admits the ENTER room into residency.
In an instrumented 2,000-input ordinary replay, input 1602 takes 32.797 ms
in player update. A cold collision-grid build accounts for 20.926 ms; RSP
synchronization accounts for another 6.152 ms. ENTER has 408 collision
triangles and 1,036 grid cells. This identifies grid construction rather than
movement contact tests as the main measured cost at that transition.

The grid builder already computes a six-float AABB for each triangle. Both
cell-count and index-fill passes now reuse those bounds instead of scanning
the triangle vertices again. Floor, clipping, triangle order, allocations,
cache limits and geometry remain unchanged. The instrumented comparison
reduces the same grid build to 15.101 ms and player update to 26.959 ms.
The paired prefixes preserve all 2,001 states with clean audio counters.
Instrumentation results are separate from production performance below.

The ares runner also recognizes the actual libdragon CPU-exception banner,
retains the next nonempty reason, flushes it immediately, and revokes an
earlier DONE during a save-flush wait. A CPU trap must fail promptly rather
than wait out the run timeout or count as a completed save test.

## Identity and rendering

The host and asset-free N64 differential each pass 512 synthetic world cases,
16,384 ordered candidate queries and 13,274 nonempty queries with zero failures.
They compare grid dimensions/origins/stamp bases, every offset and index,
triangle AABB bytes and ordered query output against the previous builder.
Cases cover empty and degenerate geometry, exact signed zero, supported
adjacent floats, large coordinates and the single-cell fallback. Synthetic
reference-first build timing is diagnostic, not a fair production benchmark.

A private host decoder additionally compares actual converted Temple and T2
geometry: 81 rooms, 6,015 triangles and 40,402 index entries are bit-identical
between builders, including offsets and AABBs. No original inputs change.

Two ordinary 2,000-input replays capture every normally rendered view from
inputs 1500–1660, plus event views. All 81 actual images are pixel-identical;
camera records match and both frozen source manifests remain unchanged.
The complete contact sheet and four full transition views were inspected.
No extra rendering cadence is forced by this visual diagnostic. This covers
the affected transition, not every game frame or native rasterization.

## Production Temple

The actual source passes 26,529 exact host/ROM states, native event order and
route regeneration. All 13,483 submitted frames complete, with four retained
capture waits. All four AV images match candidate 19 and were inspected.
Audio and residency checks pass; AI capture contains 13,876,736 bytes with
no audited clips, underruns or cache mismatches.

| Measurement | Candidate 19 | Bounds reuse |
| --- | ---: | ---: |
| Completed full-route fps | 31.258280 | 31.258281 |
| Worst player update (input 1602) | 33.480 ms | 27.463 ms |
| Mean player update | 5.360 ms | 5.450 ms |
| Mean draw | 5.440 ms | 5.474 ms |
| Worst draw (input 1571) | 29.196 ms | 29.145 ms |
| Recorder-inclusive footprint | 6,449,152 B | 6,473,728 B |
| FLEX submitted window, inputs 4000–5000 | 31.162 fps | 31.137 fps |
| Boss submitted window, inputs 23000–24000 | 31.057 fps | 30.818 fps |

The transition improves by 6.017 ms in production; whole-route fps is
essentially unchanged. Mean costs and the boss window are slightly worse.
The measured footprint increases by 24,576 bytes despite unchanged allocation
count (6,338) and grid storage. Static end falls by 128 bytes and observed
used-memory peak falls by 16 bytes; allocator arena peak grows by 24,704 bytes.
This is a measured total-footprint tradeoff, not a claim of zero RAM impact.
No memory cap is raised. Local windows count submitted frames over progress
timestamps and are separate from drained completed fps. Other hitches remain.

## Shared T2 and saves

The production T2 AV/Pak replay passes 33,927 exact states, all 23,937 completed
frames, 30.974400 fps and 6,301,696 bytes. Residency and audio counters pass:
24,662,016 captured AI bytes, zero clips, underruns or audited cache mismatches.
All four AV images are pixel-identical to candidate 19 and were inspected.
The writer earns two 11,707-byte SV05 generations with asset ID 78d03c25 and
flags 31, loads generation 2 for the round trip, and preserves the unrelated
512-byte sentinel. The entire physical Pak matches candidate 19 byte for byte:
SHA-256 ca9127e315378f2e2486f457d85beb14b4fe148290bb3a613fdf214e653535f5.
Fresh-process newest and corrupt-newest fallback readers each pass 7,080
exact states and clean audio counters, preserving their media unchanged. All
16 actual reader images match candidate 19 and each other and were inspected.

## Reproduction and limits

Private diagnostic roots under `build/n64/diagnostics/` are
`temple-transition-hitch-20261122-{1,2,3}` and
`temple-grid-source-20261122-1`. The last contains the frozen source manifests,
production and transition recipes, captures and result JSON. Source manifests
cover 633 runtime/tool/test/format files. The host suite passes 113 tests.
The public asset-free ROM is `make -C n64/engine n5_grid_bounds.z64` with the
pinned SDK environment; run it through `scripts/n64/run_ares.py` in a fresh
ignored output directory.

The first synthetic N64 setup traps inside nextafterf at zero before either
builder executes: the resulting subnormal operand is unsupported by VR4300.
That failed run remains retained. The corrected generator keeps exact signed
zero and uses nearby normal values around zero, with true adjacent floats at
other boundaries. No SDK or FPU mode changes. The old failing ROM also proves
the new runner detects the actual exception in 0.75 seconds. Banner-only and
post-DONE exceptions have focused host regressions. An initial host link used
stale Command Line Tools; setting SDKROOT to the current Xcode SDK corrected
the environment without source changes.

The previous candidate's dense main/secret, controls and secondary-emulator
results retain their original scope. They are not newly executed or claimed
pixel-identical for this change. Physical hardware, controller input, audio
listening, GUI save/load, owner acceptance and full campaign N5 remain open.

## Candidate 20 delivery

The clean package has 587 source hashes matching e6d2d73 and merged code,
193 staged assets byte-identical to candidate 19 and an empty worktree diff.
The ROM is 5,046,272 bytes with SHA-256
12d8da4a7c788d2f97d5ee353a8d2cfaa595ad902bd31573feaf478f26e1eddd.
Both the full package under the isolated worktree and the real root Finder
shortcut are `build/n64/playtests/temple-polish-20261122-20/Launch Temple.command`.
The root guide identifies the full private saves directory. Candidate 19 and
all older folders remain intact; candidates 16–20 share the save format.

The actual Finder shortcut starts owned ares PID 58737. Its first ROM load
renders NGCAVE at TIME 0:12 without reload or a pre-created empty observer.
The saved `Montezumas-Return-Temple 2026-11-22 06-20-59.png` at TIME 0:24 was
inspected. Normal Quit unloads the ROM; a second Quit exits ares, confirmed by
the app inventory. This proves the launch/capture/quit flow, not physical
controller operation, listening or GUI save/load acceptance. Those stay open.
