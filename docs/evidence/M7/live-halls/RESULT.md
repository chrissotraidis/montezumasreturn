# Native normal Halls of Montezuma finish

The native feedback fixture started the unmodified retail `WOOD` layout
in `DROPIN`. Original gameplay dropped Max into `WSTART`, and
ordinary keyboard input took him through `SOLVE`, `T0`, `L2`, and
`TTOO`. The controller went around the north end of the full-height
divider and entered `ROTATE` at 20.48 stage seconds. It then jumped
onto the first original tilting deck and rode the upward motion of
all three decks to the west shelf. The controller landed there at
`(−27.84, 0.58, −197.85)` at 30.19 seconds with a gem, 1,000 points,
three lives, and full health.

A continuation turned north into `LLEEV`, turned west again into
`ROOTER`, and reached the launch shelf near
`(−32.45, 0.58, −202.36)` at 34.34 seconds. Both runs closed through
the original message loop. This is a direct start of the normal retail
layout; the stage profile handoff and finish are not established.

```sh
scripts/verify_native_feedback.py build/native/halls-opening   --route scripts/fixtures/halls_opening.py --guest-args='-wwood.wpr wood'   --entity-ids=PLAYER --clock-step 8 --seconds 40 --close-on-stop
```

Private evidence: `build/native/halls-cross-03/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`
and `build/native/halls-cross-04/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.

The Rooter continuation followed the six original moving deck transforms.
It boarded the first deck from the east shelf, transferred across the
next two decks, and jumped to the far ledge. Max entered `LLEAV` at
tick 4,364 (69.87 stage seconds), still at full health with all three
lives. On the second deck, standing south of center during the bar's
sweep prevented it from pushing Max off.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER \
scripts/verify_native_feedback.py build/native/halls-rooter \
  --route scripts/fixtures/halls_rooter.py --guest-args='-wwood.wpr wood' \
  --entity-ids=PLAYER --clock-step 8 --seconds 56 --close-on-stop
```

Private evidence: `build/native/halls-rooter-verified/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.

The normal cross run continued from `LLEAV` into `FASTLANE` and
boarded its three faster original decks. Steering west first when
jumping ahead of the rotating bars kept enough momentum to reach
the next platform. Max landed on the west shelf at 88.01 seconds
and reached `OUNDIE` through `OTOUND` at 91.40 seconds.

The original archer lost all 12 health to punches, awarding 2,000
points and lowering the bars. Max rode `UNUP` and jumped east from
its inner edge. The cross disappeared from the original entity trace
at tick 6,732 (112.95 stage seconds), awarding 1,000 additional points.
Max had 4,000 points, three lives, and 50% health when the original
message loop closed.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE,OUNDIE \
scripts/verify_native_feedback.py build/native/halls-cross \
  --route scripts/fixtures/halls_cross.py --guest-args='-wwood.wpr wood' \
  --entity-ids='PLAYER,OUNDIEAR' --clock-step 8 --seconds 85 --close-on-stop
```

Private evidence: `build/native/halls-cross-native-02/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
This run establishes original cross acquisition, not the cube branches
or normal stage finish.

The full cross branch used the normal route back through the three
bridges, collected another gem and a watermelon in `ROTATE`, and
carried the cross into `RAMPS`. Four jumps from the original rising
ramps put Max on the `RAMPUP` socket platform. At tick 11,370
(224.358719 stage seconds), the original socket enabled `SCROSS`,
disabled `BLZONE` and `BLOCKER`, and enabled the rising `NBLOCKER`.
The fixture walked around the solid socket pedestal and entered
`RAMPOUT` at tick 11,688 (229.448776 seconds) with 9,000 points,
three lives, and 75% health. The guest closed through the original
message loop with no undeliverable calls.

The tested `wood.wpr` matched the extracted retail archive byte for
byte (SHA-256
`9e63a3b19c7e843d230039cb4ecb14229d1bcddd4623a32f73653ed42ba94da5`).

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE,OUNDIE \
scripts/verify_native_feedback.py build/native/halls-cross-return \
  --route scripts/fixtures/halls_cross_return.py --guest-args='-wwood.wpr wood' \
  --entity-ids='PLAYER,OUNDIEAR,SCROSS,BLZONE,BLOCKER,NBLOCKER' \
  --clock-step 8 --seconds 510 --close-on-stop
```

Private evidence: `build/native/halls-cross-return-04/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
This run stopped before either cube or the stage finish.

The east branch continuation went from the earned cross gate into
`FLIP`. It jumped from each of the four original rotating paddles
at the rising part of its turn and reached `CLOW` at tick 12,680
(245.33 stage seconds), still with three lives and 75% health.
The tested matrix trace matched the four authored .55-scale paddles.
Without matrix tracing the original entity CSV header was unchanged.

```sh
MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE,OUNDIE,FLIP \
scripts/verify_native_feedback.py build/native/halls-flippers \
  --route scripts/fixtures/halls_flippers.py --guest-args='-wwood.wpr wood' \
  --entity-ids='PLAYER,OUNDIEAR,SCROSS,BLZONE' \
  --clock-step 8 --seconds 500 --close-on-stop
```

Private evidence: `build/native/halls-flippers-native-01/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
`MONTE_ENTITY_MATRIX=1` appends nine model basis components for the
original path model class. Its matrix starts at object offset `0x128`,
before its translation at `0x14c`. Other object classes have empty
matrix fields. This is read-only telemetry; the native fixture sends
the same keyboard commands as ordinary play.

The Crepe continuation jumped onto the raised near edge of the original
`CREPEE` board. Its triggered turn threw Max to the upper floor.
He skirted the upper guard, went through `L01`, and reached the
`WHEELS` launch ledge at tick 13,739 (262.30 stage seconds).
A watermelon restored Max to 80% health; he retained three lives
and 9,000 points.

```sh
MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE,OUNDIE,FLIP \
scripts/verify_native_feedback.py build/native/halls-crepe \
  --route scripts/fixtures/halls_crepe.py --guest-args='-wwood.wpr wood' \
  --entity-ids='PLAYER,OUNDIEAR,SCROSS,BLZONE' \
  --clock-step 8 --seconds 500 --close-on-stop
```

Private evidence: `build/native/halls-crepe-native-01/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.

The Wheels continuation read the six original orbiting deck positions
and used ordinary jumps to transfer between them. It reached `ROUND`
at tick 15,235 (286.22 stage seconds) with all three lives, 80% health,
and 9,000 points.

```sh
MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE,OUNDIE,FLIP,WHEELS \
scripts/verify_native_feedback.py build/native/halls-wheels \
  --route scripts/fixtures/halls_wheels.py --guest-args='-wwood.wpr wood' \
  --entity-ids='PLAYER,OUNDIEAR,SCROSS,BLZONE' \
  --clock-step 8 --seconds 500 --close-on-stop
```

Private evidence: `build/native/halls-wheels-native-01/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.

The next run went below the curved tunnel divider in `ROUND`, then
jumped while moving uphill to `TSQ`. It dropped through `JUMPER` and
held the original downhill momentum in `SKIING`. Jumping near z
`−158.62` reached the far lip; a jump one update earlier hit its face
and fell. Max landed at 303.86 stage seconds and entered `KILLER` at
306.92 seconds.

Approaching the east pedestal activated `KILLMASK` and woke `KILLAR`.
Max defeated the archer with original combat controls, earning 2,000
points, disabling `KILLMASK`, and lowering the west cube. He jumped
from the pedestal lip and collected the east cube at tick 18,203
(342.28 stage seconds). Its entity disappeared and the score rose to
17,500. The run retained all three lives and 60% health. It closed
through the guest message loop with no undeliverable calls. The other
cube and the stage finish remain to be verified.

```sh
MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE,OUNDIE,FLIP,WHEELS,KILLER \
scripts/verify_native_feedback.py build/native/halls-east-cube \
  --route scripts/fixtures/halls_east_cube.py --guest-args='-wwood.wpr wood' \
  --entity-ids='PLAYER,OUNDIEAR,SCROSS,BLZONE,KILLAR,KILLMASK' \
  --clock-step 8 --seconds 520 --close-on-stop
```

Private evidence: `build/native/halls-east-cube-native-02/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.

The next normal run repeated the east cube pickup and jumped over the
raised exit lip into `FALLING`. It dropped to the lower corridor and
reached `TOUT` at 351.93 seconds with the cube. Jumps carried Max through
all three original rotating rings to `TOCONMAN`; he reached the
`CONMAN` conveyor launch shelf at tick 19,293 (368.45 stage seconds),
with three lives, 41% health and 17,500 points.

```sh
MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE,OUNDIE,FLIP,WHEELS,KILLER \
scripts/verify_native_feedback.py build/native/halls-ring \
  --route scripts/fixtures/halls_ring.py --guest-args='-wwood.wpr wood' \
  --entity-ids='PLAYER,OUNDIEAR,SCROSS,BLZONE,KILLAR,KILLMASK,RINGER,CONNIE' \
  --clock-step 8 --seconds 520 --close-on-stop
```

Private evidence: `build/native/halls-ring-native-01/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.

The north branch crossed all three conveyor decks after the original
portal reversed their motion. It collected both exit watermelons and
boarded all three Geer decks with ordinary jumps. Max landed on the
west lip beside the descending elevator and entered `TOUND` at
tick 21,154 (413.11 stage seconds) with 91% health.

In `UNDIE`, the original `UNDIARCH` lost all 12 health and awarded
2,000 points. His death lowered the cube, which disappeared when Max
jumped into it at tick 21,986 (436.81 seconds). The normal run then
had both cubes, 20,500 points, all three lives and 31% health. This
proof stops at the pickup; its attempted return via the pit could
not board the south elevator after the original portal parked it high.

```sh
MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE,OUNDIE,FLIP,WHEELS,KILLER,GEER,UNDIE \
scripts/verify_native_feedback.py build/native/halls-north-cube \
  --route scripts/fixtures/halls_north_cube.py --guest-args='-wwood.wpr wood' \
  --entity-ids='PLAYER,OUNDIEAR,SCROSS,BLZONE,KILLAR,KILLMASK,CONNIE,GEERP,GEERP2,UNDIARCH,UNDENT,CUBPLAT' \
  --clock-step 8 --seconds 580 --close-on-stop
```

Private pickup evidence: `build/native/halls-north-return-native-01/{run.log,keys.csv,campaign.csv,entities.csv}`.

A subsequent unmodified `WOOD` run carried the two cubes back across
all three Geer decks, the reversed conveyors, and the rings. Holding
forward through the last Geer landing kept Max on the moving deck.
Both untouched east shelf watermelons in `ROTATE` raised health from
16% to 66%. The original sockets filled at ticks 26,403 and 26,532,
enabling the rotating boss door. Max timed a jump past the blade and
entered `MROOM` at tick 27,413 (565.12 seconds), with 20,500 points and
all three lives. Four face kicks took Montezuma down to 6.018 health.
That run ended when the feedback controller held movement across a
death; the original game cleared its key state and the remaining
lives expired. It proves both cube sockets and the normal arena entry.

```sh
MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE,OUNDIE,FLIP,WHEELS,KILLER,GEER,UNDIE \
scripts/verify_native_feedback.py build/native/halls-boss-door \
  --route scripts/fixtures/halls_north_return.py --guest-args='-wwood.wpr wood' \
  --entity-ids='PLAYER,OUNDIEAR,SCROSS,BLZONE,KILLAR,KILLMASK,CONNIE,GEERP,GEERP2,UNDIARCH,UNDENT,CUBPLAT,CUBE1,CUBE2,MBDOOR,WSTMASK' \
  --clock-step 8 --seconds 340 --close-on-stop
```

Private normal arena-entry evidence: `build/native/halls-complete-native-02/{run.log,keys.csv,campaign.csv,entities.csv}`.

An isolated exit mechanics test used a private WPR copy with two
seeded cube pickups, a seeded boss key, and the original post-defeat
message that lowers the arena door. The retail archive was unchanged.
Ordinary keyboard input used the stock cube sockets, timed a jump
past the rotating boss door, carried the key back through the arena
door, and jumped onto the hub walkway. The stock key socket enabled
`MBKEYRING` and `ENDGAME`. Max coasted across the stock west finish
trigger after the controller released the keys; tick 2,209 showed
`WSTART`, `state=4`, and `exit_flag=1`. This establishes the exit
mechanics in isolation, not a stock boss defeat or campaign finish.

Private synthetic evidence: `build/native/halls-synthetic-boss-exit-04/{run.log,keys.csv,campaign.csv,entities.csv}`.

A second isolated test started inside the normal `MROOM` by changing
only the first room and camera of a private copy. The original boss,
attack and key actions were unchanged. Eleven face kicks reduced
Montezuma's health from 10 to −0.745. The original actor retained
damage after one death; Max respawned with two lives. The boss's
death awarded 10,000 points and produced its actual key. Max collected
it at tick 4,461 (81.33 seconds), raising the score to 11,000.

Private synthetic arena evidence: `build/native/halls-synthetic-normal-mroom-fight-01/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.

The complete run started from the unmodified retail `WOOD` opening,
earned the cross and both cubes, and repeated the stock arena entry.
The controller released and reapplied input after Max's one original
respawn. Eleven face kicks took Montezuma from 10 to −0.801 health.
His original death action awarded 10,000 points and an extra life at
tick 31,064. Max collected the key produced by the original factory
at tick 31,265, returned to the hub, and used the key socket. The
original west finish fired at tick 32,331 (661.576477 stage seconds),
with `state=4`, `exit_flag=1`, `level_mode=0`, `replay=0`, 31,500
points, three lives, and 70% health.

The ARM64 host used the same extracted retail `wood.wpr` and
`wmonte.exe`. The test sent ordinary keyboard events; it did not
alter the archive, inventory, actor health, or finish flag. This is
a direct start of the normal retail layout, so it does not establish
the previous campaign stage's profile handoff into Halls.

```sh
MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_AI_STATE=1 \
MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE,OUNDIE,FLIP,WHEELS,KILLER,GEER,UNDIE,MROOM \
scripts/verify_native_feedback.py build/native/halls-complete \
  --route scripts/fixtures/halls_complete.py --guest-args='-wwood.wpr wood' \
  --entity-ids='PLAYER,OUNDIEAR,SCROSS,BLZONE,KILLAR,KILLMASK,CONNIE,GEERP,GEERP2,UNDIARCH,UNDENT,CUBPLAT,CUBE1,CUBE2,MBDOOR,WSTMASK,MBOSS,MSLAMB,MBKEYRING,ENDGAME,MBKEY' \
  --clock-step 8 --seconds 820
```

Private complete-run evidence: `build/native/halls-complete-native-03/{run.log,keys.csv,campaign.csv,entities.csv}`.

## Original Montezuma fight in WOODX

Two native runs of the unmodified alternate layout landed the same 12
face kicks. Read-only actor state identified the stomp windup and the
boss's heading. The controller only pressed stock movement, jump, and
kick keys. After hits moved him outside his authored range, Max stepped
outward to let him move back before approaching again.

The last hit at stage time 85.75 seconds lowered `MBOSS` from 0.371 to
−0.625 health. The original death sequence awarded 10,000 points and
created its anonymous key at tick 4,719 near (20.059, 0.517, −177.880).
Max retained all three lives and 17.75% health. This alternate run
establishes combat and the key drop. The normal campaign finish remains
a separate check.

```sh
MONTE_ENTITY_AI_STATE=1 MONTE_ENTITY_ANONYMOUS_ROOM=MROOMX \
scripts/verify_native_feedback.py build/native/wood-boss-recheck \
  --route scripts/fixtures/halls_boss_fight.py --guest-args='-wwood.wpr woodx' \
  --entity-ids='PLAYER,MBOSS,MBKEYF,EXPLODE,DIZZY,MGEORGE,START,MSLAMB' \
  --clock-step 8 --seconds 180 --close-on-stop
```

Private output: `build/native/wood-boss-10/` and `build/native/wood-boss-11/`.
