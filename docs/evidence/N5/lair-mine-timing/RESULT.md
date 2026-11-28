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
