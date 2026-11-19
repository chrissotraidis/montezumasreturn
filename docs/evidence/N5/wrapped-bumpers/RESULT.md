# Wrapped object attributes and authored return/drum bumpers

19 November 2026. N5 component; full T2 and the assembled full game remain open.

## Source and implementation

The guard-support host continuation stalled at FUNNEL's return pad near
(79.505, 0.129, 22.733). Native launches upward there and enters ELBOW.
Two FUNNEL room entries store placement in OBJSTR and BASEFILE/shape/response
inside OBJATTRIBS. The parser retained the wrapper but attribute resolution
never recognized their object type, so neither became a bumper.

The private source inventory,
`build/n64/inventory/objattribs-wrappers-20261119-1.json`, finds sixteen such
wrappers: two T2 bumpers, twelve Temple drum bumpers, one HAMMER child light
and one REC room light. Only OBJSTR/OBJATTRIBS outer shapes are supported;
ambiguous/mixed/duplicate wrappers fail explicitly. Both flat property and
merged-tree resolution normalize the wrapper before BASEFILE inheritance.
Outer placement wins, named/list identity is retained, and cached input trees
are not mutated. Nested child resolution uses the same normalization.

T2 now exports 24 bumpers, including both FUNNEL velocity records. T1 exports
twelve drum bumpers with their authored -15 response. Newly converted drum
skins obey NOCOLLIDE: DRUM has 115 ordinary collision triangles instead of
127, and no TRI_DRUM flags. Rendering retains the visual skins. The old
texture-name bounce adapter remains only as runtime compatibility for older
converted assets; new assets use the existing generic bumper operator.
The response operator and save record format are unchanged. A conservative
nearby-candidate cache is added after the performance failure described below.
It retains authored processing order, rebuilds on pose changes or when the
query sphere leaves its selection box, and invalidates on reset. The candidate
vector shares the bumper allocation. Exact per-bumper tests still decide
contacts; disabled ancestors are tested at use time.

Asset identities deliberately change: T1 42a2fe06→73e7bfc3 and
T2 bca83885→af09ac61. Earlier-asset saves are not interchangeable. T2X retains
all fourteen binary bundles/save ID exactly, as recorded in
`build/n64/inventory/t2x-wrapped-assets-20261119-1.json`; its prior component
proof is separate and is not claimed as a fresh replay here.

## Normal T2 entry and return

Reproduce with the private Python/Xcode environment from N64_RESUME, then
`bash scripts/n64/funnel.sh <fresh-label>`.

`build/n64/level-runs/t2-wrapped-final-20261119-2` passes:

- 16,557 exact portable player/swim states, 82,785 puzzle-target rows,
  115,899 exact inventory counts and 87,621 bumper-state rows within 0.000002.
- Ordinary start through the WORKS buttons, BOPPER, both hidden keys, guard,
  raised bars, FUNNEL launch, ELBOW and MCEAST. HDKEY1 stock changes
  0→1 at tick 10,434 and 1→2 at tick 16,027.
- Nine matching launches/cues: four BALL, four BOPPER and one FUNNEL.
  The pair exports as events 56/57, velocity mode -40 each; normal input
  activates event 57 at tick 16,418 near (76.015030, 0.724006, 22.695761),
  with upward velocity 24.708946 after the player speed cap.
- An actual 17,662-byte snapshot/reset/load/rewrite on that impact tick
  retains serial 1 and the airborne continuation. Six host restores use
  17,662–17,668 bytes; ticks 16,425 and 16,500 follow the impact.
- All 57 framebuffer captures inspected in five contact sheets, including
  the pad approach/airborne return and final MCEAST corridor.
- Audio: 9,297,408 frames, peak 14,939, RMS 1385.1476, zero clipping or
  underruns, and zero mismatches in 61,440 audited samples.

It ends at stage 360.063354 with 11,000 points, twelve treasures, three lives,
no deaths, 0.1 health and full air. The private 4,358,144-byte ROM SHA-256 is
`32314326b35e71ad2a8aef2ff00ebf614eeb9e813db131de322d6f3b047061ce`.
All seventeen binary bundles match the separate conversion exactly;
`build/n64/inventory/t2-wrapped-assets-repeat-20261119-2.json` records that check.

Native `build/n64/ref/t2-native-full-20261118-1` enters ELBOW at tick 17,321,
Y=11.8222265, then reaches MCEAST near X=85.5025482, Y=12.6714382 and
10,000 points. Portable enters ELBOW at tick 16,440, Y=11.988893 and reaches
MCEAST near X=85.510262, Y=12.659586 with 11,000 points. The independently
steered runs establish the same return outcome; timing, pickups, health,
paths and pixels are not claimed identical. The native run's later ESCAPE
failure remains a failure. Private comparisons:
`t2-funnel-native-transition-20261119-1.json` and
`t2-funnel-native-outcome-20261119-1.json` under `build/n64/inventory/`.

## Temple and save regression

`build/n64/campaign/t2-wrapped-pak-20261119-2` passes the complete Temple
writer route with 26,529 exact host/ROM states, native room/score/kill/life
order and regeneration. SEEYA finishes with 12,700 points, eight treasures,
two hats and one death. The authored drums change route timing from the
prior 26,321 states. All fourteen writer and four fresh-process captures were inspected.

The actual earned checkpoint at tick 24,001 is 13,852 bytes, below the
14,336-byte Pak ceiling. Save/reset/load succeeds; a fresh ares process
continues 2,529 exact states and finishes. The read-only Pak image remains
byte-identical (SHA-256
`dd0d054c3323d7f072a687a80e1f582a1d34ff5e3ef581a7ac806b62fabf9734`).
Seven independent host restores match the full controller recording.
Writer and reader audio both pass clipping, underrun and sample-cache checks.

`build/n64/runs/t2-wrapped-baseline-20261119-2` passes deterministic conversion
of fourteen core bundles plus optional bumpers, music/effects, all seven
baseline ROMs, N3 routes 5/5 and the unchanged 63/125 host-segment diagnostic.
The repeat checker now also compares presence/content of optional swimming,
bumper and inventory bundles.
`build/n64/campaign/t2-wrapped-controls-20261119-2` passes menus/restart,
missing/full media, corruption-generation fallback, incompatible data and
preservation of unrelated notes. Sixty-six tests pass in
`build/n64/t2-wrapped-tests-20261119-13.log`, including parser/collision,
bumper broadphase and body reactivation/animation/reset checks. The final
baseline retains the 63/125 whole-recording host diagnostic; it is not a
whole-native-replay pass. The n4_walk diagnostic is 38.032 ms average /
59.264 ms worst; the complete AV pipeline above is the performance gate.

## Current performance work

The authored drums initially regress the complete Temple AV pipeline below
30 fps. All failed captures remain under `build/n64/campaign/`; each completes
13,270 submitted frames and passes memory, sampling and retained-capture checks.
The old accepted N4 average does not prove current performance.

| Run suffix (`t1-wrapped-av-20261119-`) | Change | Completed fps | Verdict |
| --- | --- | --- | --- |
| 1 | Authored bumpers, initial implementation | 27.8844422 | FAIL speed |
| 2 | Conservative nearby bumper candidates | 29.7869703 | FAIL speed |
| 3 | Reuse static selection across poses | 29.4985858 | FAIL; trial removed |
| 4 | Move support helpers to world.c | 29.5538463 | FAIL; trial removed |
| 5 | Exact-yaw trigonometric cache | 29.6849192 | FAIL; trial removed |
| 6 | Damage-volume inverse/bounds cache | 29.5447913 | FAIL; trial removed |
| 7 | Skip already-settled previous-frame copies | 30.3627056 | PASS |

The retained bumper cache keeps authored order and exact narrow-phase tests,
rebuilds on pose changes or when the query sphere leaves its selection box,
and invalidates on reset. Its candidate vector shares the bumper allocation.
Focused tests cover a moving surface entering/leaving a stationary query,
changing radius and player movement. Player time falls from 183,243,108 μs in
run 1 to 156,316,507 μs in run 2. Run 6 lowers player time further to
152,268,727 μs but increases actor time by 5.78 seconds against run 2; its
5,642,240-byte footprint passes memory, while total elapsed 449,148,544 μs fails
speed. The damage cache is removed. Run 5's four AV windows were extracted
and inspected; they establish rendering/audio component evidence, not speed.

Private diagnostics avoid repeating complete timed captures without evidence:

| Diagnostic under `build/n64/` | Finding and disposition |
| --- | --- |
| `bumper-perf-20261119-3`/`-4` | Dry/wet physics specialization is slower; removed. No separate physics formula or extra triangle filter retained. |
| `inventory/support-layout-benchmark-20261119-1.json` | Grounded samples improve 4.6%/8.1%, empty-air sample worsens 4.7%; full run 4 still fails. |
| `bumper-perf-20261119-12` | Exact-yaw cache improves two constant-heading samples 7.3%/7.6%; full run 5 does not improve player cost. |
| `zone-perf-20261119-1` through `-4` | 100,000 damage queries improve 1,910,987→1,165,184→756,660→630,786 μs; this does not establish full-frame speed. |
| `diagnostics/zone-synthetic-20261119-1/result.txt` | 1,000,000 comparisons with pre-cache volume queries have zero differences, including rotated/nonuniform scales, moving centers and boundary corners; candidate still removed after run 6. |
| `pose-perf-20261119-1` | Skipping identity multiplication improves only 2.3%, with signed-zero bit differences; removed. |
| `pose-perf-20261119-2` | Complete local-path cache is bit-identical but 3.6% slower; removed. |
| `pose-perf-20261119-3` | Visible-room bitmask is bit-identical but improves only 0.65%; removed. |
| `pose-perf-20261119-4` | Phase timers identify substantial previous-frame copying even for inactive objects; instrumentation remains private. |
| `pose-perf-20261119-5` | Settled-frame flag reduces body updates 16,365,230→11,265,882 μs (31%) across 10,000 ticks; current and previous transforms are bit-identical for all 266 bodies. |

The retained body change tracks when `before` already equals `now`. Each pose
clears this derived flag; the next body step still copies once, including the
first inactive tick. Initialization, reset and progress refresh establish
both frames together. The flag uses existing body-struct padding and is not
serialized. Focused checks exercise reactivation, animation-driven motion,
refresh and reset. All 66 tests pass in
`build/n64/t2-wrapped-tests-20261119-13.log`.

Complete host CSVs and controller recordings are byte-identical in
`build/n64/diagnostics/t1-wrapped-settled-profile-20261119-1/settled-parity.json`
and its T2 counterpart: 26,529 Temple and 18,315 T2 states through the later
maze recovery failure. The complete `build/n64/campaign/t1-wrapped-av-20261119-7` passes: 437,049,326 μs,
13,270 submitted/completed frames, 5,629,952-byte footprint, native event order,
regeneration, residency, effects/music order and exact host/ROM replay. Player
CPU time is 134,030,227 μs; body work and actor behavior remain separate from
the framebuffer workload. All four actual AV windows (opening/enemy/boss/exit)
were inspected. Audio has 14,059,520 frames, peak 17,375, RMS 1691.7135, zero
clipping/underruns and zero mismatches in 30,720 audited samples. Final-kernel
T2 snapshot proof is the run recorded above; its host trace/controller input
and all seventeen binary bundles are identical to the first wrapped-bumper
run. The final-kernel Temple Pak proof is `t2-wrapped-pak-20261119-2`,
with all fourteen writer and four fresh-process frames inspected.

## Remaining work and retained failures

The initial 66-test run failed the old deliberate drum-skin exception;
`t2-wrapped-tests-20261119-1.log` is retained. That assertion is replaced by
nonsolid-skin/zero-legacy-flag checks now that authored bumpers exist.

The longer host `build/n64/diagnostics/t2-wrapped-profile-20261119-1` passes
FUNNEL and reaches the maze, then loses a hat at tick 18,220. Immediately
before regeneration it is in MZRIGHT near (63.615173, 14.069591, -27.970304),
health 0.004; it regenerates in BEACH with two lives, all 11,000 points and
twelve treasures retained. The fixture continues its obsolete waypoints and
fails its MZT-room check at tick 18,314. The next investigation is the maze
hazard approach and ordinary checkpoint recovery, not an inferred fall through
geometry. See `build/n64/inventory/t2-maze-recovery-failure-20261119-1.json`.


A later private timing probe, `build/n64/diagnostics/t2-maze-timing-20261119-1`,
waits on the observed first/second MZRIGHT skull phases and preserves 0.08
health through the maze. It reaches both hidden-key locks, the brass ring,
the existing ordinary BEACH recovery and WATKEY, then fails the TANK wheel
approach after 25,545 fixture ticks (final trace row 25,546). That is host-only
progress: add a reproducible fixture hook and prove the maze/ring in the
actual ROM before treating it as the next verified component. Private summary:
`build/n64/inventory/t2-maze-timing-20261119-1.json`.

FUNNEL's axis-radial force field remains unsupported and distinct from its
now-working launch bumpers. Texture animation triggers (T2 24, T1 12), moving
BOOJUMP bumper activation, inventory UI/BODY_FADEAWAY, level-specific surfaces,
fluid fidelity, CONVOY, T2 Pak capacity and every remaining campaign/bonus/UI/
assembly/performance/full-game gate remain open. No publishing or physical
hardware result is claimed.
