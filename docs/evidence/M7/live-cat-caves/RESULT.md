# Cat Caves: normal level completion

Native ARM64 macOS ran the normal, unmodified Cat Caves map from the pinned
[retail disc](../../../INPUTS.md). The game was started directly with its
original `-wrec.wpr rec` command line. A private driver fed ordinary keyboard
events based on the game's read-only telemetry. There was no replay mode or
game state injection. These direct starts exercise the original map without
an active campaign profile.

The route landed in `DWAYZ`, defeated `LTTONY` for 4,000 points, crossed the
two moving platforms in `BLOWHALZ`, triggered and climbed all five falling
stalactites in `STALFALZ`, followed the narrow `CURVCAVZ` ramp, and used the
`CKWHALLZ` bumper to enter `RPPUSHZ`. It then defeated `RPKING`, collected
the key it dropped, and crossed back through the blade door into `CKWHALLZ`.

The original enemy kill raised the score from 4,000 to 6,500. The active
key became inactive on the tick that raised the score to 6,600 and disabled
`CRUNCH`. Both blade objects moved two world units apart from their closed
positions. The short route reached `CKWHALLZ` at tick 7,005 with all three lives.

```sh
scripts/verify_native_feedback.py build/native/cat-first-key \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 55 \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*' \
  --route scripts/fixtures/cat_caves.py
```

Private evidence from the command above:
`build/native/cat-first-key/{report.json,keys.csv,campaign.csv,entities.csv}`.

The longer route brings the key back across both wind platforms to the
original `DWAYZ` socket near x 153.40. At tick 10,027 `ZONE0` stopped accepting
the key and the installed `KEY0` appeared; at tick 10,088 the matching
`DOOR0` stopped blocking. The other two locks stayed active. The controller
finished in `DWAYZ` at tick 10,341 with all three lives and 6,600 points.
This shorter branch ends after installing the first key.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BLOWHALZ \
scripts/verify_native_feedback.py build/native/cat-main-socket \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 80 \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,DOOR*,ZONE*' \
  --route scripts/fixtures/cat_caves_socket.py
```

The environment flag adds anonymous moving platforms to the read-only
trace. The route sends only keyboard events. Private evidence is in
`build/native/cat-main-socket/{report.json,keys.csv,campaign.csv,entities.csv}`.

## Alternate boss layout

The disc's independent `RECX` start contains the original three
Jaguars. The player beat the first Jaguar, jumped over the floor lip
under its raised cage, and lost a life to the second Jaguar. The
original respawn retained the 5,000 points and open first cage. From
there the player defeated the next two Jaguars, crossed the exit
door, and fell into ENDITX. At tick 4,039 the original zone set
state 4 and the exit flag with 15,000 points and two lives. No campaign
unlock was earned in this alternate layout.

```sh
scripts/verify_native_feedback.py build/native/cat-boss-recheck \
  --route scripts/fixtures/cat_caves_boss.py --clock-step 8 --seconds 44 \
  --guest-args="-wrec.wpr recx" --entity-ids="PLAYER,JAG*,CAGEY*,BYECAT"
```

Private output: `build/native/cat-boss-check/`.

An independent branch from the same stock start takes the first key west
from `CKWHALLZ` into `TURTLE`. Max jumps from the entry bank onto the narrow
shelf, rides and jumps across five moving shells, and uses the last shell's
bounce to reach the far shore. The original game awarded two pearls. The
controller stopped at tick 10,343 at `(42.79, 29.44, 329.10)` with all three
lives and 7,600 points. This branch does not visit the main key socket.
At tick 10,271, the original final shell changed the vertical velocity from
−4.27 to +9.88 just before Max reached the far bank.

```sh
scripts/verify_native_feedback.py build/native/cat-turtle \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 100 --close-on-stop \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,UNDTURTLE' \
  --route scripts/fixtures/cat_caves_turtle.py
```

A continuation of the pool route bends around the wall in `CFHALLZ` and
enters `CPPUSHZ`. Max loses one life, resumes at the original chamber
respawn point, then defeats `CPKING` for 2,500 points. The active key drop
becomes inactive on the tick that awards another 100 points. The original
`PREVENT` hatch blocker deactivates a second later. The controller stops at
tick 12,212 with 10,200 points, two pearls, and two lives. This branch
earns the first and second keys but does not use them at the main door.

```sh
scripts/verify_native_feedback.py build/native/cat-second-key \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 130 --close-on-stop \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,CPKING,PREVENT' \
  --route scripts/fixtures/cat_caves_second_key.py
```

From the chamber, the route collects the coin under the hatch, dives
beneath the ceiling in `CPPIPEZ`, and swims up the east ramp into
`BUNCHALZ`. Max climbs the lower rope, jumps onto the upper rope, and
dismounts onto the shelf holding `BLOWKEYZ`. The wind key disappears on
the tick that awards its 100 points. The controller stops at tick 13,744
with 13,800 points, eight treasures, and two lives. This key is distinct
from the three keys for the main door.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BUNCHALZ \
scripts/verify_native_feedback.py build/native/cat-wind-key \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 150 --close-on-stop \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,CPKING,PREVENT' \
  --route scripts/fixtures/cat_caves_wind_key.py
```

The return climbs the upper rope again, dismounts onto the east ledge,
and enters `CHURLZ`. The stock cart flings Max over the lava, awarding
five more pearls before landing on the far ramp. He walks through
`FTHALLZ` and boards the lowest south platform in `BLOWHALZ`. The route
stops there at tick 15,423 with 16,300 points, thirteen treasures, and
two lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BUNCHALZ,BLOWHALZ \
scripts/verify_native_feedback.py build/native/cat-wind-return \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 185 --close-on-stop \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,CPKING,PREVENT' \
  --route scripts/fixtures/cat_caves_wind_return.py
```

The wind gate route climbs from the lowest south platform to the
main east and west platforms, then returns over the five lowered
stalactites. In `BLOW2Z` the real socket consumes the separate wind
key, disables `BLOWACT`, and awards 500 points. Max drops into the
opened wind channel and rides the current to `BLOW2UP`. The elevator
rises from y 28.99 to above y 44.7 and Max steps into `PUSHZ` at
tick 19,719 with 16,800 points, thirteen treasures, and two lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BUNCHALZ,BLOWHALZ \
scripts/verify_native_feedback.py build/native/cat-wind-gate \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 235 --close-on-stop \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,CPKING,PREVENT,BLOWACT,BLOW2UP' \
  --route scripts/fixtures/cat_caves_wind_gate.py
```

The three-key route continues into `PUSHZ` and crosses its original
chamber trigger, waking `PZKING` and closing the entrance. Max defeats
the third keeper for 2,500 points and collects the original drop for
100 more. On the pickup tick the original `KMASK` also deactivates.
The route walks out through the reopened east door onto `BLOW2UP` at
tick 20,621, with all three door keys earned, 19,400 points, thirteen
treasures, and two lives. This run ends before installing the keys.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BUNCHALZ,BLOWHALZ \
scripts/verify_native_feedback.py build/native/cat-third-key \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 270 --close-on-stop \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,CPKING,PREVENT,BLOWACT,BLOW2UP,PZKING,PZKEY,KMASK' \
  --route scripts/fixtures/cat_caves_third_key.py
```

The main-door route keeps more health by retreating after each kick
in `PUSHZ`. It rides the upper wind channel back and clears the gate
hardware before braking, landing safely at the east shelf. It crosses
the earlier rooms and platforms in reverse, then places each key at
its original socket in `DWAYZ`. `KEY0/1/2` appear, `ZONE0/1/2` stop
accepting keys, and `DOOR0/1/2` deactivate. The run stops in front of
the original doorway with 22,400 points, nineteen treasures, two lives,
and 50% health.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BUNCHALZ,BLOWHALZ \
scripts/verify_native_feedback.py build/native/cat-main-door \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 330 --close-on-stop \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,CPKING,PREVENT,BLOWACT,BLOW2UP,PZKING,PZKEY,KMASK,DOOR*,ZONE*' \
  --route scripts/fixtures/cat_caves_main_door.py
```

A centered jump clears the installed key and low lip into `SNAKE`.
Max follows the chute into `BALLYUP`, brakes above its lowest pad,
and uses that bounce to reach the west pad. The second bounce reaches
the east shelf and the actual `BALLY` balloon handle. The game reports
horizontal rope mode 5 while Max rides east to x 179.23 at tick 26,706,
with 22,400 points, nineteen treasures, two lives, and 50% health.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BUNCHALZ,BLOWHALZ \
scripts/verify_native_feedback.py build/native/cat-balloon \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 360 --close-on-stop \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,CPKING,PREVENT,BLOWACT,BLOW2UP,PZKING,PZKEY,KMASK,DOOR*,ZONE*,BALLOON' \
  --route scripts/fixtures/cat_caves_balloon.py
```

The balloon's first route is too low to pass the beam. Max slides south
along the handle, drops onto the middle platform, and jumps onto four
moving risers in sequence. The empty balloon drifts west, so the first
riser must be taken on its next available cycle. From the high bridge
Max grabs the balloon again at `(196.19, 18.15, 322.18)` in original
rope mode and rides east above his earlier approach. The run reached
`(209.73, 9.68, 322.18)` at tick 28,579, with 22,400 points and two
lives. The [original Windows footage](https://www.youtube.com/watch?v=nqN9x6C7ugY&t=250s)
shows the same dismount and second grab.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BUNCHALZ,BLOWHALZ,BALLY \
scripts/verify_native_feedback.py build/native/cat-high-balloon \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 380 --close-on-stop \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,CPKING,PREVENT,BLOWACT,BLOW2UP,PZKING,PZKEY,KMASK,DOOR*,ZONE*,BALLOON' \
  --route scripts/fixtures/cat_caves_high_balloon.py
```

On the second ride, the balloon clears the low beam. Max slides north
along the handle, drops onto the far platform, and jumps across four
sideways moving platforms. The last bumper sends him onto the exit
shelf. Approaching `BALDOOR` makes it rise from y 4.89, and the original
portal leads to `Z`. At tick 30,095 Max was at `(247.20, 4.02, 330.62)`
with 22,400 points, nineteen treasures, two lives, and 64% health after
collecting the first checkpoint fruit.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BUNCHALZ,BLOWHALZ,BALLY \
scripts/verify_native_feedback.py build/native/cat-checkpoint \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 360 --close-on-stop \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,CPKING,PREVENT,BLOWACT,BLOW2UP,PZKING,PZKEY,KMASK,DOOR*,ZONE*,BALLOON,BALDOOR' \
  --route scripts/fixtures/cat_caves_checkpoint.py
```

The full route takes both fruits, drops into `NEWJAG`, and defeats the
three original Jaguars in order. The first two deaths raise the cages;
Max jumps their floor lips, then walks through the opening after the last
Jaguar. The game awarded 5,000 points for each defeat. In
`build/native/cat-second-36/campaign.csv`, the original `ENDIT` trigger
set `exit_flag=1` and `state=4` at tick 33,808, with 37,400 points,
nineteen treasures, three lives, and `replay=0`. The fixture used live
feedback from the original start through the exit.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BUNCHALZ,BLOWHALZ,BALLY \
scripts/verify_native_feedback.py build/native/cat-complete \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 390 \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,CPKING,PREVENT,BLOWACT,BLOW2UP,PZKING,PZKEY,KMASK,DOOR*,ZONE*,BALLOON,BALDOOR,JAG*,CAGEY*,BYECAT' \
  --route scripts/fixtures/cat_caves_complete.py
```

The controller stops supplying keys while Max falls. Allow the original
game to dispatch the result before closing, and omit `--close-on-stop`
for this run.

A second process, `build/native/cat-earned-complete-02`, reopened the
profile earned by the original Temple win, selected Cat Caves from
the original map, and repeated this route from `SEEYA`. The same exit
recorded 37,400 gameplay points, and the result saved 48,400 best score,
732 seconds, and unlock index `1 → 2` (Lair of the Lavalord). The live
respawn at `Z` works, but this traversal did not save a separate Boss
Start record for Cat Caves. The verifier checks the saved score, time,
and Lair unlock.
