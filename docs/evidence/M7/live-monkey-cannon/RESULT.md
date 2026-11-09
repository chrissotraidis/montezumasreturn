# Monkey Madness cannon and tooth branch

An ARM64 macOS diagnostic used the US V1.29W `platter` rooms. It reordered the
entry room to `APEFACE`, placed Max near the stock third spearhead, and added
two copies of that spearhead nearby. Max collected all three with an ordinary
jump. The cannon and all rooms beyond it were unchanged.

Max followed the east side of the `APEFACE` ramp, entered `APECANON`, and
inserted all three spearheads. The three original decorations enabled and
`SPDOOR` moved from z 30.443 to z 31.653. Max crossed the opened doorway and
took the original rising ramp into `FIRECATC`. There he jumped between all
nine rotating decks, from the lowest standing height of y −2.02 to the
highest at y 5.98. He jumped onto the west ledge, crossed `CATCHALL`, and
entered `CIRCDRP` at (−51.66, 7.34, 46.21) without taking damage.

Private evidence: `build/native/monkey-cannon-probe-02/` and
`build/native/monkey-cannon-probe-04/`. The reusable input sequence is
`MonkeyCannonRoute.reach_tooth_room()` in `scripts/fixtures/monkey_cannon.py`.
The added pickups were only for this diagnostic; the route expects all
three original spearheads to be in inventory in a normal game.

In the original `CIRCDRP` room, Max rode the first orbit down to the
lower floor, climbed the recovery rope, and landed on the right button
to reverse the pair of platforms. He rode to the left button and opened
the original timed tooth door. The serrated wall stops a direct northward
jump from the left button. Instead, Max crossed the lower floor back to
the rope, hit the right button again, and boarded the northbound orbit.
Moving to its north edge before jumping put him on the tooth ledge while
the door was open. In the short diagnostic started at the right button,
the ledge landing was 12.69 game seconds after opening the door.

Max collected the actual second tooth for 100 points. The original floor
retracted, dropping him into `FIGHTSLD`. He slid to `SANDLAND`, jumped onto
its east ramp, and returned through `APEFACE` and `TOAPE` to `APE` with no
damage. In the separate tooth shelf test, the original right jaw tooth
became active after Max brought back this original pickup. The input
methods are `MonkeySecondToothRoute.take_second_tooth()` and
`return_to_jaw()` in `scripts/fixtures/monkey_second_tooth.py`.

Private evidence: `build/native/monkey-orbit-probe-10/` (original timed
button, orbit, pickup and return) and `build/native/monkey-tooth-return-01/`
(original second tooth installed). These diagnostics change the room
entry camera so the tests can repeat one puzzle without replaying the
whole level; the switches, moving platforms, tooth, and jaw are original.

A separate direct diagnostic loaded the stock `platter` level name, with
the entry camera at `APE` and one original-type pickup of each tooth
placed near Max. Both jaw teeth enabled, `UPJAW` lifted, and Max crossed
`GONE2` into the normal `TAYCRIB` arena. Taylor lost its original 15 HP to
ordinary punches and kicks. Max used one life and the original arena
respawn preserved Taylor's damage. Taylor's defeat opened `PILLDOOR`;
Max dropped into `GONER`, where the original engine recorded `state=4`,
`exit_flag=1`, `replay=0` at tick 3301, with 6,200 points and two lives.
This is a direct-stage finish, independent of the earned campaign save.

In the repeat, punches alone defeated Taylor without a respawn. Max
entered with three lives and full health, and reached the original
finish with all three lives and 30% health. The original finish appeared
at tick 2622. The reusable jaw and fight inputs in
`scripts/fixtures/monkey_jaw.py` use the punch sequence.

Private evidence: `build/native/monkey-jaw-probe-04/` (one respawn) and
`build/native/monkey-jaw-probe-05/{campaign.csv,entities.csv,keys.csv}`
(all lives retained).

## Earned normal campaign finish

The native process opened the exact Dragonfly Dungeon result and
selected Monkey Madness through the original map. The input route
collected all three spearheads, both teeth, and Taylor's gem.
The stock timer let Max enter the second-tooth room via the north
orbit before the door closed. The original jaw opened, the Boss Start
saved, and Taylor lost all 15 health to ordinary attacks. The exit
registered in GONER at tick 33,325, stage time 716.92 seconds.
Max finished with one life, 5.3% health, and 15,600 live points.
The original saved result was 16,100 points at 716 seconds and
unlocked Aztec Circus.

The complete route is `scripts/fixtures/monkey_campaign_finish.py`.
Use the original `scripts/fixtures/menu_monkey.keys` and
`--resume-profile` from the earned Dragonfly Dungeon run. Do not
close at the last control frame: the original results must save.
Private output: `build/native/monkey-earned-02/`.
