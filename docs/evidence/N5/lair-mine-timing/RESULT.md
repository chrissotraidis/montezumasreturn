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
