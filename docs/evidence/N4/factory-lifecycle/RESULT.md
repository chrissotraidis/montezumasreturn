# Factory lifecycle — gameplay products pass in ares

Status: **PASSED for this gameplay slice; N4 remains partial.** Engine source
`bb97b05`, based on `ae050ed` (PR #31), tested on MacBook Air M2/macOS
27.2.1 with ares 148. Source ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
The new real Pak/reboot and integrated AV/profile proofs remain pending.

## Later constructor correction

The [feather slice](../feather-factories/RESULT.md) supersedes this slice's
launch/frame interpretation: OBJSTR's second vector is linear velocity and
its fourth is angular velocity. The native gem constructor starts at zero
velocity; cached floor penetration forces produce the later upward motion.
Default children of animated actors use the first body part, including its
body offset, rather than the physical anchor alone. The prior gameplay
proofs below remain historical results; use the newer formats and commands
for current builds.

## Implementation

The converter validates three interactive, death-only factories. GFACT and
GFACT2 have product trees equal to their initial guards except root placement;
those lineages reuse their slots after recursive removal. GGEM gets a dormant
physical actor/pickup/body/event template. The initial census remains 429
nonplayer objects, nine controllers, seven enemies and 84 treasures. Converted
storage has 430 event objects and 246 body frames, including the template and
previously discarded factory frames. Two F2 feather products remain explicitly
reported and unimplemented; 22 point-sound factories retain the effects backend.

`MR64FC01` holds three 32-byte records (112 bytes including the header).
`MR64AC04` uses 124-byte actor definitions. Factory production queues during
DEATH actions, then drains after recursive removal and pose synchronization.
Spawn resets health, motion, controller clocks, child enabled/path state and
animation programs, and advances a lineage generation. Occupied slots fail
instead of overwriting a live object. Products use the factory's current
physical frame; the fourth OBJSTR vector is linear launch velocity.

Authored death lifetimes now run before DEATH actions: 1.7 seconds for walkers
and 0.5 for eagles. Passive bodies use ten substeps, environmental collision,
friction and drag; the produced gem also bounces. Native air-controller corpses
retain drag-only flight during die time. `check_corpse_motion.py` compares ten
successive native velocity transitions from `temple-full-2`: maximum error
0.000000365, versus 0.238129 for adding gravity (tolerance 0.0001). This does
not establish matching pre-death AI paths or every collision.

Snapshots are now `MR64SV02`, including generation and both death clocks;
Pak ownership checks share that version constant. The factory bundle is part
of the save asset ID. Old asset/version media is not overwritten. HUD totals
exclude the dormant gem, while snapshot validation allows the additional
collectible treasure. Actual Pak/reboot proof must be repeated on fresh media.

## Ares evidence

All three committed runs build fresh converter output. Actual player state
rows match the host at tolerance 0.000002, with zero position error.

| Private run | State rows | Lifecycle rows | Heap used | Outcome |
| --- | ---: | ---: | ---: | --- |
| `factory-guard-committed` | 1,862 | 132 | 3,110,672 | New guard, health 6, generation 2 |
| `factory-gem-committed` | 15,524 | 522 | 3,230,720 | Physical gem collected, score 5,700 |
| `factory-temple-committed` | 25,885 | separate probes above | 3,308,008 | SEEYA state 4, score 12,700 |

All lifecycle fields agree: generation, alive/enabled state, enabled-child
count, timers, position, velocity, yaw and health. Synthetic ordering checks
also require recursive removal before a slot can accept production.

The complete ROM preserves all 28 native room transitions, 14 score changes,
four kills and the 3 → 2 hat loss/regeneration; all thirteen music requests
and fifteen pickup cue bindings pass. Actual AI counters report 13,028,864
frames, peak 21,496, RMS 1678.2793, zero clipping/starvation; effects play
953 cues with eleven steals and zero rejected streams. Guard/gem also have
zero clipping/starvation. These are unpaced diagnostic runs, not a repeat of
the synchronized final performance/AV gate. Full-run logic averages 9.857 ms
(worst 79.303), draw 10.572 ms (worst 40.846); local hitches remain.

The actual guard birth and gem birth PNGs were inspected. The inspection
view changes only a copied camera, leaving player/seen state intact;
`camera_only=1` lines identify it. The complete screenshot also shows
TEMPLE COMPLETE, score 12,700, two hats and 8/84 treasures. Private images:
`factory-guard-committed/ares/frame-918.png`,
`factory-gem-committed/ares/frame-7642.png`, and
`factory-temple-committed/ares/frame-12950.png`. Native birth timing and
placements are trace comparisons; these inspection views do not claim
matching native camera/pixels.

ROM SHA-256 values (files remain private):

- Guard: `3bc4aafb35f97cdd3f75f4563ea4d62a3b873965402b481a6fe042c7b799ffd5`.
- Gem: `72529047724e3d1798937b7373f05a160975728b4a7ace15f42f9e431cb7e22a`.
- Complete: `71c3b0c0444376e6047f5bdf054775260470da538a8c951ca5774cd348dd1bf5`.

`factory-committed-baseline` passes all seven ROMs and twelve deterministic
bundles, N3 routes 5/5 and host recording 63/125. `n4_walk` averages 16.796 ms,
worst 43.330, heap 3,044,056 bytes. Contact and attachment regressions pass
all 954/1,251 state rows, 60 fire substeps/0.0144 health and 21 matrices
(maximum component error zero).

## Host and native evidence

All paths below are ignored. Disc-derived data, ROMs and traces stay private.

- Native `torch-replacement-tracked`: GCGEORGE2 replacement 1.679972 seconds
  after zero health, with restored health 6. Native `secret-gem-tracked`:
  guard reward 1,500, physical gem, then 1,000 points and one treasure;
  displayed total remains 84. These are the preceding slice's native proofs.
- `factory-guard-observed*`: key-only GCGEORGE death at 1731, replacement at
  1837, delay 1.696079 seconds, health 6. Birth position
  (-13.6659, 29.4919, 162.1934). Four actual save/reset/load checkpoints
  before death, during die time, at birth and afterward preserve 12,420 bytes
  and all derived transforms. Different guard/path from the native probe.
- `factory-gem-follow*`: SECGEO zero health at 15171; reward and gem birth
  at 15276; collection at 15394. Score 3,200 → 4,700 → 5,700, one new treasure.
  The portable guard dies across the JEFFER boundary; the fixture follows
  the actual gem, independently of its current room. Native AI paths differ.
- `factory-gem-snapshot*`: save/reset/load at death, birth and collection;
  all gameplay continues unchanged.
- `campaign/factory-lifecycle-host-final/air-*`: 25,885 state rows, SEEYA
  state 4, score 12,700, eight treasures, two hats after one death. All 28
  room transitions, 14 score changes, four kills and life changes match
  native order. Seven save/reset/load checkpoints preserve every derived
  frame, using 12,420–12,432 bytes. Player rows exactly match the preceding
  successful host integration. This is **host/host**, not host/ROM parity.
- `factory-determinism.json`: twelve bundles byte-identical on two complete
  converter runs. Initial census and native rest attachments still pass.
- `factory-tests-final.log`: 30 tests pass. Synthetic factory checks cover
  die-time retention, recursive removal before birth, restored generation/
  health/children/launch velocity, occupied-slot rejection and OFF handling.
  `factory-build-final-host.log`: baseline and campaign/factory ROMs compile.

## Input fixture changes and failures

Adding death delays changes arrival at moving platforms. Three adjustments
to the FALL skull feedback policy failed: the original policy lost a hat,
then tighter phase tolerance and a wider centering window still failed.
The untouched previous controller recording preserves the opening crossing,
but replaying its entire route fails at Waterway's later-opening gate.
The successful method replays its first 10,000 key/dt samples while advancing
the feedback fixture, then follows feedback controls. The TOJAG approach now
continues until the room transition rather than assuming a timed walk suffices.
No player/actor state or reward is injected.

Opening: `build/n64/campaign/fire-zone-temple-complete/temple.bin`, SHA-256
`463c6ff88f22acfe65ac4cb47e385c6e75d21f8de40302ad6302e021c8907947`.
It is the private PR #31 recording. `factory_opening.sh` regenerates it from
an isolated source archive at `b64749e`, sharing only read-only inputs and
ignored tooling/audio caches. The regeneration passed with the identical
hash (`factory-opening-regenerated-2.log`), including native event order.
The first helper attempt inherited an SDK path outside the archived root;
using the archive-local SDK path fixes its dependency-relative hash check.
`temple.sh`, `pak.sh` and `factory.sh` now prepare/verify this cached opening
automatically; `MR64_TEMPLE_OPENING` can select another copy with that hash.
Automatic default-cache preparation also passes, and a host run using that
cache plus the Pak runner's seven snapshot checkpoints produces byte-identical
controller input and all 25,885 unchanged state rows (`factory-default-route*`).
A fully independent feedback-only skull crossing remains desirable.

The original second-guard probe hit another known AI/collision difference:
the guard fled up geometry beyond Max's strike height. A jumping variant
still could not finish it. The first guard succeeds with the same key-only
policy; this is not proof of native-identical retreat navigation.

Two ares factory launches produced no boot output and timed out after 180
seconds. Native app inspection reported a locked Mac, but the known fire ROM
still passes (`factory-lock-control`, 10.18 host seconds), ruling out lock as
the cause. The new probe accidentally called its completion check before
harness initialization. That code error is corrected; all fresh proofs above
pass. Relative harness output paths now resolve absolutely so settings discovery does not depend on ares's cwd.

## Resume

Use fresh labels:

```sh
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
export PATH="$PWD/local/n64/venv/bin:$PATH"
bash scripts/n64/factory.sh guard factory-guard-ares
bash scripts/n64/factory.sh gem factory-gem-ares
bash scripts/n64/temple.sh factory-temple-ares
bash scripts/n64/check.sh factory-baseline
```

The guard/gem ROM emits lifecycle rows for comparison with the host:
identity generation, alive/enabled state, child enabled count, timers, position,
velocity, yaw and health. The screenshots and native timing were reviewed for
this slice. Repeat actual Pak/reboot and integrated AV evidence after the remaining N4 work.

Still pending: native body-depth death rendering, F2 feathers/PREDEATH bursts,
ambient factory chance semantics and sound/cue cache resets for reused
lineages, AI phase review, room/neighbour residency,
secondary emulators and final integrated performance/AV/Pak/restart audit.
