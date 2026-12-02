# Lair boss timing and normal-entry room viewer

A native campaign run resumed from a copy of the earned Cat profile, entered UN at
ASTARTT and reached UNDONE. The campaign CSV records the exit at tick 35,310
with 21,200 points and three lives. The controller's report stops five ticks
earlier, during the fall into the finish.

With MONTE_ENTITY_CLIP_IDS=HOT and MONTE_ENTITY_FACTORY_STATE=1, the ordered
entity census records ten HOTTOSS entries followed by ten mine births. Births
followed clip entry by 3.254–3.263 simulated seconds. All ten products retired
after 8.003–8.012 seconds. Two distinct mines existed together. All 5,518
active factory samples had zero period. The authored clip-entry action sends
PRODUCE after 3.25 seconds and the product lifetime is eight seconds.
The observed peak is a lower bound on required storage.

Recheck the private run in the lair-cobra worktree with
`python3 n64/tools/check_lair_mines.py build/lair-normal-cobra-01`.
The checker uses address sets within each tick so reused addresses and
simultaneous objects with the same ID do not collapse into a single mine.

The UN viewer-only conversion contains 36 rooms. The n1_room test now selects
the first authored room on levels without CANNY. The diagnostic ROM booted in
ares at ASTARTT, rendered the stone corridor and finished at frame 21. The
private image, emulator log and result are under build/lair-viewer-test-01.
Lair gameplay conversion still requires animation-triggered detached mine
production, object motion and ownership, boss interaction and a normal exit.

## N64 boss animation selection

The portable timeline reads the three finite cobra default clips and their
weights, excludes the previous selection at MAX_REPEAT 1, and finishes each
clip's authored traversal count. The existing persisted animation state carries
the choice, random state, revision, frame and loop count. The converter writes
AP02 for a weighted cobra binding and retains AP01 for legacy bindings alone.

The focused MIPS ROM uses the normal UN animation conversion and runs 50,000
16-ms simulation steps in ares. It checked every selection and completed clip
duration against the authored 4 s, 8 s and 115/30 s timelines, allowing two
updates for the final frame and selection. It recorded 46 beckons, 42 breathing
clips and 74 throws. An earlier low-bit random draw disproportionately selected
beckon; scaling the entire random word passed. This checks the authored weight
rules using the port's RNG. Exact PC random sequences and combat interrupts
remain open. The ROM exercises timeline code without drawing frames.

Reproduce from the worktree with a fresh ignored output directory:

```bash
out="$PWD/build/lair-timeline-new"
local/n64/venv/bin/python n64/tools/lair_timeline_assets.py local/audit-disc/DATA/un.wpr "$out/fs/t1"
source scripts/n64/env.sh
make -C n64/engine -j8 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" n5_lair_timeline.z64
mv n64/engine/n5_lair_timeline.z64 "$out/"
local/n64/venv/bin/python scripts/n64/run_ares.py "$out/n5_lair_timeline.z64" "$out/ares"
```

## Animation-triggered mine lifecycle on MIPS

The scoped n5_lair_mines ROM uses the actual converted UN event graph, animation
program, four detached mine lineages, streamed room collision and object poses.
The throw's authored entry message goes through the delayed event queue, then
the normal factory allocator and movable actor update. The four slots include
two spare lineages beyond the observed native peak. Exhaustion is explicit.

In ares, three mines appeared within one 16-ms update of the 3.25-second delay,
two lived concurrently, and three retired within one update of eight seconds,
with zero rejected productions. The check reset the runtime and restored a
byte-identical 11,390-byte snapshot with a throw pending, and an 11,384-byte
snapshot with both mines alive. The same run then completed the retirements.
This is an in-memory snapshot check, separate from a Controller Pak file test.

Reproduce with the timeline staging command above plus `--encounter`, and
build and run `n5_lair_mines.z64` in a fresh directory. Private results are
in build/lair-mines-01/ares-02. The ROM selects HBOSS visibility for this
check. Player movement into HBOSS, cobra orientation, combat interrupts,
explosion actions, scene lighting and a playable Lair exit still need proof.
The previous particle-clock conversion failure is resolved. Conversion with
scene lights now encounters a twelve-key flash controller. With baked lights,
the next rejected feature is an actor-attached bumper. All 180 host tests pass.

## Normal Lair cartridge and earned fuse

Full UN.LEV conversion with scene lighting now succeeds. Its 36 rooms use
68 textures, seven music tracks and 73 streamed effects. The scene color
controller preserves each interval of the twelve-key flash, including the
repeated red tail and final wrap. The BOUNCE room's movable rigid body owns
two triangular bumpers. They use its current and previous attachment frames.

The live build with n5_level_play accepts Controller 1 input through the shared
gameplay loop. The private little-endian image at build/lair-play-01/Lair.n64
booted in a fresh ares process and advanced over 20 simulated seconds with three
lives. Its SHA-256 is 6370357eb63e154d20711a69c9c246b43c3a3c5e49e405ceed86e2e8135cb648.
The bounded unattended check ended the emulator after observing ordinary live
execution. This particular candidate predates the spiral platform correction.

In a separate instrumented ROM the earned prefix drove the switches and
lifts, took the powered bouncer to the ledge, earned both pearls and the fuse,
and reached ROPPILT. The 4,291 inputs yielded 4,292 matching host/MIPS states,
three lives, 1,100 points, 30.84 completed frames/s and 4,970,496 bytes peak
footprint. The mixer produced 2,404,352 frames, with zero clipped samples or
underruns and zero mismatches across 30,720 audited samples.
See build/lair-fuse-01/{parity.json,ares/log.txt} in the private worktree.
The 42 Temple frontend images also match the merged Temple HUD revision,
including one save and two exact restores. The host suite passes 181 tests.

The portable route now distinguishes a horizontal rope in ordinary feedback
telemetry. Pumping east before release reaches TICTACT, and keeping footing
on the ninth tile reaches BOHALLT. The native route then exposed a geometry
error in SPIRBRIT: the authored orbit had a fourth nested vertical sine that
the previous three-slot converter silently omitted. A fixed offset immediately
followed by a rotation can share one transformation record without sharing
two clocks. This preserves the orbital translation, counter-rotation and
vertical sine independently. The host route with the corrected geometry rode
the platform to THALLT, climbed four lifts and reached the BOUNCE room.

The private orbit replay (`build/lair-orbit`) confirmed the same crossing
on the emulated N64. All 9,733 host/ROM states matched exactly. The run
finished with three lives and 5,100 points, rendered 6,512 frames in
208.289 seconds (31.26 fps) and peaked at 5,253,120 bytes. The mixer
streamed 6,673,920 frames with no clips or underruns.

## Carrot, Francis and the balance gate

The native BOUNCE trace records two sphere centres 1.23–1.26 units apart
horizontally with Max 0.30 lower during a sustained push. The block coasts
after release. The portable runtime now exchanges normal momentum with
authored movable spheres and applies a small overlap correction. The host
and MIPS replay pushed the block north and west, used its attached bumper,
collected the 100-point carrot and carried it to Francis. Francis cleared
the north doorway. In the private `build/lair-push` run all 15,548 states
agreed, with three lives and 5,200 points. The final captured view shows
the balance weight, HUD and BASKTETT room.

BASKZONE names the movable BASKPUSH as its activator. Now the runtime tests
the named object's position against the moving zone. Max can cross the beam
without tipping it. Movable spheres also query authored bumpers after each
physics substep, excluding bumpers in their own subtree. This launches the
weight onto the west beam, tips the beam and lowers the door. The portable
ball lands farther west than the native run, about 0.85 units near the lowered
end. A controller-only host replay crossed the door into EXBASKT.

With a fresh private stage populated by `scripts/n64/assets.sh un UN.LEV`
(scene lighting enabled), run `n64/tools/sim_feedback.py fixtures.lair_n64_complete`
with the native normal-entry campaign dt stream, first-room spawn and UN level
name. Copy its applied input stream to `temple.bin` in a separate diagnostic
filesystem and build `n5_level_prefix_av.z64`. Private run
`build/lair-balance` reproduced all 16,872 states through the lowered door,
rendered 11,868 frames in 379.657 seconds (31.26 fps) and peaked at
5,634,048 bytes. Audio submitted 12,158,976 frames with zero underruns and
zero clipped samples. The host suite passed 181 tests.

The later host replay fought GBASK, returned to the fuse socket, crossed
the restored bridge and climbed seven platforms. It used the rising horizontal
rope to launch off the west bumper onto the upper east ledge of PENDROPT.
It entered ROBOINGT with three lives, 9,200 points and 70% health. Native
combat/score parity, the spinning bouncer, normal boss fight and exit remain
open. The standalone Controller 1 cartridge has no input recording. Its
private little-endian image is `build/lair-live-balance/Lair.n64`, SHA-256
`25f1b694ec74e0aec8fd3281975c94595ed142c552de0734475404ae7a60e3cd`.
The standalone image cold-booted in ares and advanced 25 simulated seconds
with three hats (31.14–31.35 fps in the stationary opening samples).
The current Temple frontend regression reproduced all 42 prior framebuffers
byte-for-byte and performed one Pak write and two loads. Its freshly
converted Temple asset fingerprint differs from the delivered demo, so
cross-revision Pak loading requires its own check.

## Normal entry to HBOSS

Only CONNIE in the audited retail archives uses a room-level BASEFILE in
the object list. COPPER.OAT expands inline to moving platforms, each with
its own COPLATE path parameters. The same expansion is used by rendering,
collision, scripts, animation and factory discovery. The ordinary route
now rides four conveyor platforms and takes the exit rope to HBOSS. The
normal-entry cartridge replay in `build/lair-conveyors` matched all 30,249
host states through 621 seconds, with three lives and 14,200 points. It
rendered 19,419 frames over 647.781 seconds (29.98 completed fps). Peak
footprint was 6,371,328 bytes. There were no audio underruns, clipped
samples or audited sample mismatches.

A second host run represents HOT as a physical cobra controller. From
its spawn it falls 1.8 units to its native resting height of 55.178.
Detached mine spheres collide with Max. HOTTOSS entry schedules the
authored 7-second explosion and 7.9-second shutoff, and only the named
receivers take damage. HOT's death onset grants the authored 5,000
points and the following death actions open the finish. On a new run from
ASTARTT, the ordinary controller returned the mines and reached UNDONE
in 39,077 updates. The host finished at 19,200 points with three lives,
versus 21,200 on the native normal-entry reference. The native combat,
boss facing, stun, bite and effects still need fidelity work. The private
inputs and state rows are in `build/lair-entry-01/feedback-29.*`.

## Earned cartridge exit on 28 November

At revision `5728e7e`, the private test cartridge in
`build/lair-boss-play/lair-complete.z64` used all 39,077 ordinary input
updates from feedback-29. Stage from the authored entrance as above, build
`n5_lair_complete.z64` and run it with `scripts/n64/run_ares.py`. The exit
gate requires three lives, the 5,000-point Lavalord award and UNDONE. Ares
reported success. The final framebuffer shows UNDONE, 19,200 points, three
hats and 17/129 treasure. All 39,078 states including spawn matched the
host with zero maximum position error. `parity.json` and `audio.json` in
the same private directory hold the independent checks.

The cartridge completed 24,082 frames in 831.510 seconds (28.96 fps) and
peaked at 6,780,928 bytes on an 8 MiB system. Audio submitted 26,634,240
frames, with zero clips, underruns or mismatches in 30,720 audited samples.
Ticks 27,000–28,000 took 22.81 seconds for 500 completed frames (21.92 fps).
Normal-entry completion passes. Pacing, native score, and physical play
remain open.

The separate interactive little-endian cartridge at
`build/lair-live-exit/Lair.n64` has SHA-256
`f52f93e21d5aa20f6673a9062452e345e4f25042f6f859b316ba963adbeb4c72`.
A fresh ares profile booted the actual .n64 file and advanced beyond 25
stage seconds with three hats. The full route above used the replay build.

## Turning cobra and returned mines

The native cobra controller (00480234) turns toward Max within its activation
distance and restores its horizontal anchor under displacement. UN authors a
0.35 radian/second turn limit. The portable controller follows the shortest
yaw arc. The ordinary route waits on the bridge centerline and lines up behind
each oncoming mine before running it back toward HOT. The host finished in
38,092 input updates with three lives. Ares matched all 38,093 states exactly
and passed the normal boss award and exit gate in `build/lair-facing`.
It completed 23,590 frames in 816.792 seconds and peaked at 6,703,104 bytes.
All 26,163,712 audio frames passed the counter check, with zero clips or
underruns. The full host suite passed 183 tests. Stun, bite, native score
and the 30 completed-fps target remain open.

### Repeated collision queries in Lavalord's room

The slowest measured Android HBOSS interval in the full campaign covered
176 inputs beginning at 39,141. The host ran 3,520 passive actor substeps
there. In 1,565 of them, the same actor queried collision at the same room
and bit-identical position as its previous substep. This branch reuses the
contact planes, support and texture in that case. The reuse lasts at most
one ten-substep actor update. Forces, velocity projection and bumper
responses still run each substep.

An ordinary Lair replay supplied the starting save. In 24 paired host runs
with alternating execution order, median actor time over the interval fell
from 836 to 654 microseconds. Across all timed simulation sections, the
median paired reduction was 7.98%. Both reductions occurred in all 24 pairs.
The 177 restored and subsequent save snapshots matched byte for byte.
The combined snapshot SHA-256 was
`f812a23b3d71bc0d78ee2b01a77b67d147b25edaee94c8727de4eec9b8da0dcb`.

Across standalone Temple, nine regular stages and nine bonuses, the host
replayed 535,935 inputs with matching player and entity output and matching
end-of-route snapshots in all 19 comparisons. The nine regular stages also
matched their recorded reference rows. All 241 unit tests passed. The
cartridge frame-rate comparison remains pending.

The paired virtual Android CXD4 cartridges each restored the earned boss
note and matched all 177 reference states with zero position error. The
four complete 320 × 240 framebuffers matched pixel for pixel. Over 176
inputs, actor CPU time fell from 938,461 to 722,238 microseconds (23.0%).
The 89 completed frames took 5.092 s before and 4.854 s after, or 17.48
and 18.34 fps. The improvement is local to this measured boss interval.
It remains below the 30 fps target. This comparison uses the instrumented
cartridges on the virtual device; physical pacing remains unmeasured.

The optimization is now in the development build. Its interactive standalone
and assembled ROMs passed their 213-file and 2,736-file audits, and the full
241-test suite passed on the integrated source. The private transfer ZIP
passed its byte-order, options and archive readback checks.
