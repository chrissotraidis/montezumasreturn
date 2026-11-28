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
