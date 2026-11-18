# Feather factories and movable constructor correction

Status: **PASSED for this slice; N4 remains partial.**
Engine source `108c3d6` (factory/physics implementation `e391333`), based on PR #32 (`3698883`), on MacBook Air M2,
macOS 27.2.1, ares 148. ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All converted assets, native traces, inputs, images and ROMs remain ignored.

## Behavior and correction

Native constructor telemetry establishes OBJSTR's five vectors as position,
linear velocity, Euler rotation, angular velocity and scale. The prior slice
mistook the fourth vector for launch velocity. Native GGEM starts at zero
velocity; its rising motion comes from cached floor penetration forces. The
new `MR64FC02` stores all four motion vectors. Default children of animated
actors now use their first model part, including body offset. Both initial
EAGFACT positions match native exactly; basis error is below 0.0000017.
GGEM's constructor frame differs by at most 0.0000019 units per component.
Explicit joint attachments retain precedence.

`MR64EV03` adds PREDEATH and honors nested action delays. The two eagle
PREDEATH lists switch their feather factories on, then off after 0.3 seconds.
`MR64PT01` loads F2 physical/model templates: one production attempt every
0.001 seconds, 1-in-16 chance, two-second life, authored launch/spin, radius,
mass, drag, bounce, friction and collision flags. A correlated random draw
supplies scale. Native and portable RNG sequences differ; birth-count parity
with native is not claimed. Pool capacity is 1,024, proven against all attempts
succeeding in both finite bursts plus tick margins; runtime rejects a tick
above 0.1 seconds or an exhausted bound. No per-birth allocation occurs.
Per-slot double-buffered F2 matrices use existing textures and geometry.

Shared passive movement runs ten substeps: velocity projection against contact
planes, cached penetration forces, queued bounce, radius-based speed cap,
quadratic drag, gravity, friction and pitch/yaw spin limits. Punchable F2
products accept the portable strike impulse without health/rewards. Native
orientation yaw has the opposite sign to portable visual yaw; roll is ignored
by this gravity-up orientation. The gem retains its non-punchable flag.
Initial native response fixtures pass; later contact differences remain below.

The nested BIRDEXP FLIC_ZONE enable/disable delays now compile too; its
image movie remains under the accepted movie deferral.

The initial census remains 429 nonplayer objects, seven enemies, nine
controllers and 84 treasures. Storage now contains 432 event objects, 254
body frames, 58 models, ten actor slots and 100 pickups, including dormant
products. Existing HUD treasure totals exclude templates.

## Proofs and reproduction

Activate the private environment and SDK from N64_RESUME, then run:

```sh
bash scripts/n64/particles.sh <fresh-label>
bash scripts/n64/factory.sh temple <fresh-full-label>
bash scripts/n64/factory.sh guard <fresh-guard-label>
bash scripts/n64/factory.sh gem <fresh-gem-label>
bash scripts/n64/check.sh <fresh-baseline-label>
```

The opening cache regenerates from the disc/isolated prior source as described
in the factory lifecycle evidence. SHA-256 remains
`463c6ff88f22acfe65ac4cb47e385c6e75d21f8de40302ad6302e021c8907947`.
No player/enemy outcomes are supplied to the gameplay replay.

- `campaign/feather-gameplay-1`: 5,000 real input ticks, 5,001 exact player
  state rows and 19,878 exact particle/clock/counter records. Both emitters
  produce: 22 plus 17, all 39 expire, peak 22, zero pool rejections.
  Host/ROM float tolerance is 0.000002; measured error is zero. The wrapper's
  first comparison failed only because `sim_feedback --max-ticks` omitted
  the final completed state row. The limit now retains that row; rerunning
  host comparison passes without changing the ROM or its input recording.
- `campaign/feather-temple-full-1`: all 25,885 rows exact, native room/score/
  kill/life order retained; SEEYA state 4, 12,700 points, eight collected
  treasures, two hats after one death. Logic average/worst 17.898/83.068 ms,
  draw 10.283/30.874 ms, heap 3,727,536 bytes. These unsynchronized diagnostic
  timings include local spikes, not an every-room 30-fps claim. AI audio
  frames 19,608,064, peak 16,499, RMS 1681.7966, zero clips/underruns;
  955 effects, six steals and zero rejections. Thirteen music requests and
  fifteen pickup cue bindings pass.
- `campaign/particle-gem-contact-1`: 15,524 exact rows and 522 lifecycle
  rows, guard reward followed by gem collection at 5,700. This first physics
  proof predates the connected feather renderer; committed regressions below
  supersede it for final integrated source.
- `feather-snapshots-bridge*`: eight reset/load checkpoints at ticks 1, 4065,
  4495, 7000, 12000, 18000, 24000 and 25885 preserve 13,192–13,204 bytes,
  all derived body transforms and the complete 25,885-row route exactly.
  A first manual invocation omitted SOUTHBRIDGE/NORTHBRIDGE telemetry and
  its feedback route timed out; restoring the required fixture telemetry
  passes. This was not a snapshot field mismatch.

The committed guard/gem regressions (`feather-{guard,gem}-committed`)
retain 1,862/15,524 exact rows and 132/522 lifecycle records. Fire regression
retains 954 exact rows and 60 damaging substeps (0.0144 health). Attachment
regression retains 1,251 exact rows and 48 matrices within 0.000002 components.
The seven-ROM `feather-baseline` passes, N3 routes 5/5 and host 63/125;
`n4_walk` averages 16.780 ms with a 41.289-ms outlier. Thirteen bundles,
streamed music and effects convert repeatably. The native Mac rebuild and
opening-ledge smoke (`ref/feather-native-smoke`) pass.

## Empty-pool performance correction

The first integrated loop scanned all 1,024 slots at all ten substeps even
with no active products. Source `108c3d6` returns early when the pool is empty
and every emitter is OFF. OFF countdowns already freeze, so this changes no
state. `feather-idle-committed` passes all 5,001 player rows and 19,878 particle
records; comparison against the pre-optimization run also has zero error.
Opening logic average falls from 19.061 to 11.731 ms, end heap 3,580,520 bytes.

`campaign/feather-idle-temple` passes all 25,885 rows, native event order,
regeneration, music and pickup cue checks. Logic average falls from 17.898
to 10.376 ms; worst is 87.869 ms. Draw average/worst is 10.500/37.983 ms,
end heap 3,728,664 bytes. AI frames 13,481,472, peak 22,615, RMS 1672.7790,
zero clips/underruns; 955 effects, eleven steals, zero rejections. These are
unsynchronized diagnostic figures; actual AI capture lengths and channel
steals can differ with CPU pacing. Repeat synchronized AV/performance gates
with final integrated source. No every-room sustained-30-fps claim is made.

All 31 tests pass again. Rebuilding the seven baseline ROMs after restaging
their ordinary filesystem gives **identical SHA-256** to the already-passed
`feather-baseline` ROMs. An initial comparison used the full campaign's larger
`temple.bin` instead, so six filesystem-bearing hashes differed; restaging
with `assets.sh t1` restores the exact baseline input set and all seven match.

Version `MR64SV03` persists actor orientation/spin/contact caches and particle
emitter countdown, RNG and produced count. Active two-second particles are
transient and clear on load. Synthetic snapshot tests cover that policy,
cache round trips and corruption atomicity. Real version-3 Pak/reboot proof
is still pending. Thirty-one tests pass, including synthetic OFF countdown,
period/chance, finite expiry, bound failure and deterministic restart checks.

## Native observations and visual review

Private constructor/frame/orientation traces are under
`ref/temple-feather-{frames,kinematics,orientation}-1` and
`ref/secret-gem-{constructor,sweep}-1` inside `build/n64/`.
`check_factory_frames.py` verifies initial factory frames.
`check_movable_reference.py <native-directory> <private-output-directory>`
replays only a native initial state and substep sizes through portable
physics; it is explicitly a response fixture, not key-only gameplay proof.

For the first feather's first ten frames, maximum position error is zero at
native telemetry precision, velocity error 0.00000012, yaw/pitch error under
0.0000064. Across all 81 observed frames, later contact/tick differences reach
0.042458 units, 1.226671 velocity and 0.050256 yaw. Gem initial 100 substeps
agree within 0.000523 vertically and 0.014122 velocity; across 632 native
calls later vertical error reaches 0.236020 and velocity 4.882205. These later
contacts are not passed as native trajectory parity. The old private sweep
CSV called velocity columns `target_y/reached_y`; the audit header now correctly
uses `target_vy/reached_vy`.

The native key-only feather census saw 37 movable products, first appearing
one frame after health reached zero, visible about 1.95 seconds. A denser
native capture (`ref/temple-feather-visual-1`, `--frame-every 10`) was inspected,
including `frame_8600.ppm`: green fragments settle in FLEX. Ares actual
`feather-gameplay-1/ares/frame-2033.png` and `frame-2252.png` were inspected:
both bursts render the F2 fragments. These two portable views use an explicitly
logged inspection camera; simulated player position and seen rooms are unchanged.
Native body-depth death rendering still differs, as does the live AI route.

## Remaining N4 work

Correct point-sound factory 1-in-N scheduling and reset sound/cue caches on
lineage reuse; render native BODY TARGET_SCALE_DEPTH; finish AI animation/
damage phase review and current-room/neighbour residency; recheck secondary
emulators; repeat integrated AV/performance, real Pak/reboot and restart gates.
No N4 completion or N5 work is claimed by this slice.

## Selected private hashes

- Native feather constructor CSV:
  `07a62f549e17cc203ccae872be91af6e5bdf52a145c50d051c4ebce1237d9f98`.
- Native feather entities CSV:
  `7770c543a3d0257ecf71fccc531851ce6fa0b02e5444af355b4b33f99a409bfd`.
- Native gem substep CSV:
  `c856d3e6e8c4d88cd0b8454dab43a7993128d2dd65a5042e957f4503e9f13762`.
- Optimized burst ROM (`feather-idle-committed`):
  `3d6848371922f1f387ae890697d3b18a2635a64005797fb0ce7c06cad4141810`.
- Optimized complete ROM (`feather-idle-temple`):
  `cac8c74433982f0698ab1fbd265a8de4e9badce51a2f07ebaba5352560f0c6a3`.
- First committed burst ROM (`feather-committed`):
  `9e743a9471f3560e181ae4cdb8299e84de56d8cd82e29c2f2aaa88e1170ae587`.

Every gameplay proof directory holds the full bundle/input/ROM SHA-256 list,
source commit, worktree stat, converter/build log, ares configuration/result,
actual PNGs, audio counters and comparison JSONs. Game-bearing outputs remain
private and are never attached to a PR.

