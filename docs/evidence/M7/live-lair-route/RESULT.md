# Native Lair of the Lavalord

The native headless host started the normal U.S. retail `UN.LEV` directly.
The fixture supplies only original keyboard input and reads the resulting
player and bouncer telemetry. It does not change the level, inventory,
physics, or actor state. This direct start exercises the original gameplay
from `ASTARTT` with campaign mode off.

```sh
scripts/verify_native_feedback.py build/lair-opening-recheck \
  --route scripts/fixtures/lair.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB' --seconds 27
```

The player crossed the first bouncer, rode both lifts in `STBASK2T`,
jumped back to the upper hallway, and touched the switch. The original
engine disabled `BOUNCEA` and enabled `BOUNCEB`. The powered plate then
launched the player onto the upper ledge at y `29.62`, where the player
collected two pearls. The route continued through `STBHAL2T`, dropped
from the upper bridge approach in `BEGINT`, and climbed the west slope.
The final jump collected the original fuse and awarded 100 points. At
tick 3,666 the game reported 1,100 points, 58.0% health and all three
lives. An additional trace with `MONTE_ENTITY_ANONYMOUS_ROOM=BEGINT`
showed the fuse placement disappear at the pickup. The native host
reported no undeliverable calls.

Private evidence: `build/lair-verified-b/{report.json,campaign.csv,entities.csv,keys.csv,run.log}`
and the anonymous entity trace in `build/lair-fuse-b/entities.csv`.
This run stops before returning the fuse to its socket, opening the bridge,
or finishing the stage.

The same normal map also ran from the opening through the first half of
the fuse return loop. After the pickup, the player went east below the
bridge, caught the horizontal rope in `ROPPILT`, traversed it, and dismounted
into `TICTACT`. The fixture read the original blades' positions to time
the eight jumps and used ordinary attacks against both guards. The player
crossed the two bouncers in `BOHALLT`, rode the circular platform in
`SPIRBRIT`, and reached `DONKSPIT` at tick 6,863 with 7,100 points,
11 treasures, and all three lives. The bridge is still closed at this point.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT \
scripts/verify_native_feedback.py build/lair-return-recheck \
  --route scripts/fixtures/lair_return.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*' \
  --seconds 69 --close-on-stop
```

Private evidence: `build/lair-return-verified-a/`. The anonymous trace
emitted objects from exactly the two requested rooms. A separate probe
reached `DONKEYT` and stopped against the blocker before its north exit;
the supplied retail files put the required carrot in `BOUNCE` on the
opposite side of `SPIRBRIT`.

The original alternate `UNX` boss layout was also completed separately.
The player moved up the hallway as each new mine was thrown, pushed the
mines toward the Lavalord, and backed away before they exploded. The
original death action awarded 5,000 points. The player crossed the opened
door and fell into `UNDONEX`; at tick 2,237 the original finish action
set the exit flag and dispatched results state 4. All three lives remained.
The native host reported no undeliverable calls. This direct boss start
does not demonstrate a normal route to the boss or earn an unlock.

```sh
scripts/verify_native_feedback.py build/lair-boss-recheck \
  --route scripts/fixtures/lair_boss.py --guest-args='-wun.wpr unx' \
  --clock-step 8 --entity-ids='PLAYER,HOT,LAVABALLPARENT' --seconds 23
```

Private evidence: `build/lair-boss-verified-a/`.

A second normal route took the original `SPIRBRIT` platform east. The
player used the `BINK` plate to return above the starter lip, crossed all
four timed `UPPLATST` lifts, and reached the upper ledge at y 25.08. The
player descended through `UPPLADOT`, crossed the guard hall and entered
the `BOUNCE` carrot room at tick 8,853 with 7,100 points and all three
lives. The original carrot was still inside its glass enclosure at this
checkpoint.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT \
scripts/verify_native_feedback.py build/lair-carrot-room-recheck \
  --route scripts/fixtures/lair_carrot.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*' \
  --seconds 125 --close-on-stop
```

Private evidence: `build/lair-carrot-room-verified-a/`.

The player also collected the original carrot on the normal map. The
fixture pushed the movable block toward the entrance, caught the rope
that raises to the entry ledge, jumped onto the block, and carried
forward momentum over the glass. The retail pickup awarded 100 points
and lowered the glass from y 6.04 to y 1.36. At tick 10,057 the player
had 7,200 points and all three lives. The native host reported no
undeliverable calls. This run ends inside the lowered glass; it does not
deliver the carrot to Francis or open the bridge.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE \
scripts/verify_native_feedback.py build/lair-carrot-pickup-recheck \
  --route scripts/fixtures/lair_carrot_pickup.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SLID,REPE' \
  --seconds 155 --close-on-stop
```

Private evidence: `build/lair-carrot-pickup-verified-a/`.

The healthy normal route added two melons from the floor of `SPIRBRIT`.
The player entered the central lift from the north, rode it up, and
continued over all four timed lifts to take the carrot. On the return,
the player jumped past the guard without taking damage, used the switch
and crossed all six `FLATSLIT` platforms. The route jumped across the
spiral passage's center and onto its north arm, then rode the moving
platform to the west exit. In `DONKEYT`, the player placed the carrot
behind Francis, which enabled the original `SCARROT` object and moved
Francis aside. The player crossed into `CANHALLT` with 7,700 points,
41% health and all three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE \
scripts/verify_native_feedback.py build/lair-francis-recheck \
  --route scripts/fixtures/lair_francis.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS' \
  --seconds 195 --close-on-stop
```

Private evidence: `build/lair-francis-verified-a/`.

The next normal route entered `BASKTETT` through its small door, walked
down the inclined launch ramp, and rode the original bouncer onto the
beam. The player jumped across the narrow end of its diagonal divider,
went around the weight, and reached the east side without displacing it.
At tick 16,033, the original player was at y 14.34, with 7,700 points,
41% health, and all three lives. This run ends before opening the large
balance gate or returning to the fuse socket.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE \
scripts/verify_native_feedback.py build/lair-basket-recheck \
  --route scripts/fixtures/lair_basket.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASKPUSH' \
  --seconds 205 --close-on-stop
```

Private evidence: `build/lair-basket-verified-b/`.

The balance gate also opened on the normal map. The player pushed the
weight off the beam and rolled it around the east side of the launcher
to its flush north entrance. The original launcher sent the weight back
onto the west side of the beam, which tilted and lowered the door.
The retail door moved from y 11.98 / z 6.59 to y 10.03 / z 3.46.
All three lives remained. The launcher orientation can also be seen
in [an original PC playthrough](https://www.youtube.com/watch?v=FIUQ0ZBRX9g&t=192s).

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE \
scripts/verify_native_feedback.py build/lair-balance-gate-recheck \
  --route scripts/fixtures/lair_balance_gate.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASK*' \
  --seconds 235 --close-on-stop
```

Private evidence: `build/lair-balance-gate-verified-a/`.

The player then used the launcher again and landed on the lowered door
ramp. The route crossed into `EXBASKT`, returned via the second
`STBASK2T` lift, and used the still-powered `ASTARTT` plate to reach the
drop shaft. The original melon restored health before the fall. At tick
19,120 the player reached the lip of the upper fuse approach, with 7,700
points and all three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE \
scripts/verify_native_feedback.py build/lair-fuse-return-recheck \
  --route scripts/fixtures/lair_fuse_return.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASK*' \
  --seconds 255 --close-on-stop
```

Private evidence: `build/lair-fuse-return-verified-a/`.

A short jump through the shaft doorway returned the player to
`BEGINT`. After knocking the guard into the pit, the player placed the
fuse in the original socket. The game awarded 500 points and disabled
the socket trigger at tick 19,391. The player then crossed the original
rotating bridge and entered `RETHALLT` with 9,200 points and three lives.
The original two melons beyond the bridge raised health from 27% to
77% before the player entered the platform shaft in `FHITT`.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE \
scripts/verify_native_feedback.py build/lair-bridge-recheck \
  --route scripts/fixtures/lair_bridge.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASK*,FUSE*,BEGIN2' \
  --seconds 270 --close-on-stop
```

Private evidence: `build/lair-bridge-verified-a/` records the bridge
crossing into `RETHALLT`. `build/lair-bridge-fhitt-a/` includes the
continuation into the original seven platform shaft.

After crossing the bridge and collecting the two melons, the player
climbed the original `FHITT` shaft. The first jump landed on platform
2; the player then jumped onto both vertical lifts and used the moving
slabs between them. The top landing was y 19.60 on platform 7. The next
jump crossed into `PENDROPT` at tick 22,198 with 9,200 points, 77% health
and all three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE,FHITT \
scripts/verify_native_feedback.py build/lair-shaft-recheck \
  --route scripts/fixtures/lair_shaft.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASK*,FUSE*,BEGIN2' \
  --seconds 285 --close-on-stop
```

Private evidence: `build/lair-shaft-verified-a/`.

The player jumped east from the final shaft platform and caught
`PENDROPT`'s original rising horizontal rope. Four gems along the route
awarded 2,000 points. The player released on the westward swing, hit
the inclined bouncer, and landed on the upper east ledge. The
`ROBOINGT` spinning bouncer then launched the player onto its southern
ledge. The route entered `CONNIE` at tick 23,272 with 11,200 points,
77% health and all three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE,FHITT \
scripts/verify_native_feedback.py build/lair-bouncers-recheck \
  --route scripts/fixtures/lair_bouncers.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASK*,FUSE*,BEGIN2,PENROPE' \
  --seconds 300 --close-on-stop
```

Private evidence: `build/lair-bouncers-verified-a/`.

The player crossed the lava room on its original stones. The fixture's
takeoff and landing targets came from the retail room mesh, and all
movement and jumps used original keys. The ninth jump reached the south
ledge and collected its melon; at tick 24,911 the player entered
`LOWHOPT` with 11,200 points, full health and all three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE,FHITT \
scripts/verify_native_feedback.py build/lair-stones-recheck \
  --route scripts/fixtures/lair_stones.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASK*,FUSE*,BEGIN2,PENROPE' \
  --seconds 315 --close-on-stop
```

Private evidence: `build/lair-stones-verified-a/`.

The original `HOPHALLT` pad launched the player onto the crossbar at
y 39.41. The player caught its horizontal rope, swung south, and jumped
to the ledge. At tick 25,635 the player stopped on `WAVE`'s entrance
lip with 12,200 points, full health and all three lives.

The player jumped across all three original floating rocks, timing
the second rock's rise and taking the final jump while the third rock
was near its high point. At tick 26,175 the player landed on the
`ROPINTT` entry ledge at y 38.83, with the same score, health and lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE,FHITT,WAVE \
scripts/verify_native_feedback.py build/lair-wave-recheck \
  --route scripts/fixtures/lair_wave.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASK*,FUSE*,BEGIN2,PENROPE' \
  --seconds 350 --close-on-stop
```

Private evidence: `build/lair-maze-a/` records the high hall and wave
crossings and the first rope grab in the maze.

In `ROPINTT`, the player caught the lower horizontal rope, released it
on the northward swing to grab the vertical rope, and climbed to
y 44.49. The next jump caught the high horizontal rope. The final
release reached `TBOUNCET` at tick 27,245, with 12,200 points, full
health and all three lives. The original movement trace records
horizontal, vertical, and horizontal rope modes in order.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE,FHITT,WAVE \
scripts/verify_native_feedback.py build/lair-maze-recheck \
  --route scripts/fixtures/lair_maze.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASK*,FUSE*,BEGIN2,PENROPE' \
  --seconds 360 --close-on-stop
```

Private evidence: `build/lair-maze-b/`.

The player braked onto the higher half of the inclined `TBOUNCET`
pad. It launched the player north at 12.74 world units per second
at tick 27,403, clearing the lava without damage. The route picked up
the upper gem, entered `CONNIE` at its high east door, landed on the
first conveyor, and jumped three gaps against the platforms' eastward
motion. At tick 28,789 the player stood on the fourth conveyor at
x −57.63, y 38.21, with 13,200 points, full health, and three lives.
The [original PC crossing](https://www.youtube.com/watch?v=jgxScsPGI7g&t=24s)
shows the same launch pad and conveyor route.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE,FHITT,WAVE,CONNIE \
scripts/verify_native_feedback.py build/lair-upper-recheck \
  --route scripts/fixtures/lair_upper.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASK*,FUSE*,BEGIN2,PENROPE' \
  --seconds 360 --close-on-stop
```

Private evidence: `build/lair-upper-b/` records the direct normal-map
run through the fourth conveyor. `build/lair-upper-c-earned/` repeats
this route from the Lair unlocked by the original Cat Caves win.

The normal campaign run then jumped from the fourth conveyor to `REPE`,
rode it upward, and swung west to the upper exit shelf. It collected
three gems and used the original launch pad to enter `SURFACET` at tick
29,272. The game saved Boss Start there, with 16,200 points at 605 seconds.

The player entered `HBOSS` with full health and used the original movement
keys to push the Lavalord's exploding mines back toward him. The original
death action awarded 5,000 points at tick 34,721. The player then crossed
the opened door and fell into `UNDONE`. At tick 35,310 the original finish
action set the exit flag and dispatched results state 4 with 21,200 points
and all three lives. The retail save writer recorded a best score of
32,700, a best time of 709 seconds, and unlock index `2 → 3` (Dragonfly
Dungeon). The save SHA-256 was
`6858e71aa1fd79f4b6006f78bb0167fcf53282984238f51815601101245b3d84`.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE,FHITT,WAVE,CONNIE \
scripts/verify_native_feedback.py build/lair-complete-recheck \
  --resume-profile build/native/cat-earned-complete-02/profile \
  --menu scripts/fixtures/menu_lair.keys --route scripts/fixtures/lair_complete.py \
  --clock-step 8 --seconds 235 \
  --entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS,BASK*,FUSE*,BEGIN2,PENROPE,HOT,HBOSSPARENT,LAVABALLPARENT,SURFDOOR'
```

Private evidence and earned profile: `build/lair-upper-e-earned/`.
Allow the original game to dispatch the results after the controller
releases the keys; omit `--close-on-stop` for this run.
