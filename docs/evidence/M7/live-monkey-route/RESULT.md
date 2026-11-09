# Monkey Madness: lava room and double-arrow key

On Apple M2 with macOS 27.2 (26B123), a native diagnostic used the
[pinned U.S. retail disc](../../../INPUTS.md) and its original
`-wplatter.wpr platter` start. It sent ordinary keys at eight
milliseconds per present, with replay off and no gameplay state
injection. No campaign unlock was earned.

The player fell into APE and jumped through the openings into TOAPE
and APEFACE. The lower floor is slightly below the first portal's
threshold; walking straight into it stops at the lip. From APEFACE
the player took the east entrance to FIRSTUP and jumped between five
alternating ledges. The player entered PLATRO at tick 1,718, at
height −2.376, with three lives and 1,500 points from three pearls.

The [original PC walkthrough](https://www.youtube.com/watch?v=EM6wKqZdHww&t=52s)
shows the alternating ledges. The landed positions above came from
the native retail run.

```sh
scripts/verify_native_feedback.py build/native/monkey-opening-recheck \
  --route scripts/fixtures/monkey_opening.py --clock-step 8 --seconds 45 \
  --guest-args="-wplatter.wpr platter" --entity-ids=PLAYER --close-on-stop
```

Private output: `build/native/monkey-opening-check/`.

The longer run boarded the original right float at its west
turnaround. Each of the four narrow crossbeams blocks the player
at deck height. The route jumped onto a beam, waited for the
eastbound float below, and stepped back onto it. The final jump
reached HUBEAST at tick 6,996 with three lives, seven pearls and
3,500 points.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO \
scripts/verify_native_feedback.py build/native/monkey-platro-recheck \
  --route scripts/fixtures/monkey_platro.py --clock-step 8 --seconds 70 \
  --guest-args="-wplatter.wpr platter" --entity-ids=PLAYER --close-on-stop
```

Private output: `build/native/monkey-platro-check/`.

The next run passed Chucky along the east wall, rode the first hub
lift, and used the central lift to reach the lower opening into
HUBBOT. Inside GLASSES the player walked across the low floor and
collected the original double-arrow at tick 8,943. The pickup awarded
100 points without costing any health. The player climbed back up the
entry ramp and crossed into HUBBOT at tick 9,541 with three lives,
3,600 points and 60% health. The lower hub lift was parked at its
upper endpoint, so this proves the pickup and ramp return only.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO,HUB \
scripts/verify_native_feedback.py build/native/monkey-glasses-recheck \
  --route scripts/fixtures/monkey_glasses.py --clock-step 8 --seconds 170 \
  --guest-args="-wplatter.wpr platter" --entity-ids=PLAYER --close-on-stop
```

Private output: `build/native/monkey-glasses-return-01/` and
`build/native/monkey-glasses-return-02/`.

An input-only run returned to the middle of the entry ramp with the
arrow. Max crossed the two orbiting ledges and the two linear ledges,
then jumped from the west orbiting ledge to the original west ramp.
The lower hub lift was unnecessary for this route. He crossed into
LOWUPTRI at tick 10,625 with three lives, 3,600 points and 60% health.
The prefix repeated in a separate run that climbed the next ramp and
jumped through the UPTRI portal at tick 10,831.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO,HUB,GLASSES \
scripts/verify_native_feedback.py build/native/monkey-glasses-west-recheck \
  --route scripts/fixtures/monkey_glasses_west.py --clock-step 8 --seconds 210 \
  --guest-args="-wplatter.wpr platter" --entity-ids=PLAYER --close-on-stop
```

Private output: `build/native/monkey-glasses-west-03/` and
`build/native/monkey-uptri-01/`.

The tower run waited beside the first lift so its underside would not
push Max out of the way. It boarded as the deck came down, then made
four timed jumps between the rising and falling lifts. The last jump
entered OBHALL at tick 11,821 with the arrow, 3,600 points, 60% health,
and all three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO,HUB,GLASSES,LOWUPTRI,UPTRI \
scripts/verify_native_feedback.py build/native/monkey-tower-recheck \
  --route scripts/fixtures/monkey_uptri.py --clock-step 8 --seconds 235 \
  --guest-args="-wplatter.wpr platter" --entity-ids=PLAYER --close-on-stop
```

Private output: `build/native/monkey-uptri-10/`.

From the top tower lift, Max jumped directly to the first upper float.
Moving right and then left on the float cleared two staggered blocks.
At the far end Max jumped to the solid west shelf, used the second
float, and reached TOOTHBAR. The original socket consumed the arrow
at tick 12,741: `TARB`, `TLIZ1`, and `TLIZ2` became active and the
`SINKT` platform started changing height. At the end of the run Max
had 6,600 points, 60% health, and three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO,HUB,GLASSES,LOWUPTRI,UPTRI,OBHALL,OBHALL2 \
scripts/verify_native_feedback.py build/native/monkey-toothbar-recheck \
  --route scripts/fixtures/monkey_toothbar.py --clock-step 8 --seconds 240 \
  --guest-args="-wplatter.wpr platter" --close-on-stop \
  --entity-ids="PLAYER,TAR*,SINKT,TLIZ*,LZCOUNT,TLOCK"
```

Private output: `build/native/monkey-toothbar-07/`.

## Separate original boss layout

A direct start of the original `PLATTERX` layout dropped Max into
Taylor's arena. Ordinary kicks and punches took Taylor from 15
health to zero. The original defeat awarded 5,000 points and opened
the finish shaft. Max picked up the gem and dropped into GONERX.
The original engine registered the finish at tick 2,535 with two
lives and 6,000 points. This alternate layout earns no campaign unlock.

```sh
scripts/verify_native_feedback.py build/native/monkey-boss-recheck \
  --route scripts/fixtures/monkey_boss.py --clock-step 8 --seconds 130 \
  --guest-args="-wplatter.wpr platterx" \
  --entity-ids="PLAYER,TAYLOR,TBUMP,BBUMP,PILLDOOR,PILLGEM"
```

Private output: `build/native/monkey-boss-01/`.

## First tooth from the original lower doorway

After using the arrow, Max backtracked into OBHALL2, jumped from the
upper shelf across the lava, then used the original OBHALL3 chute and
HUBTOP shaft. The HUBNORTH float took him to the lower UPHEAD shelf.
He picked up the spearhead and rode all three original lifts to the
lower TOOTHBAR doorway. Ordinary punches defeated both lizards and
reopened the gate. A second jump onto SINKT took the first tooth and
awarded 100 points. Max returned to UPHEAD at tick 17,191 with three
lives, 2% health, and 6,800 points.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO,HUB,GLASSES,LOWUPTRI,UPTRI,OBHALL,OBHALL2,OBHALL3,HUBTOP,HUBNORTH,UPHEAD,TOOTHBAR \
scripts/verify_native_feedback.py build/native/monkey-first-tooth-recheck \
  --route scripts/fixtures/monkey_first_tooth.py --clock-step 8 --seconds 275 \
  --guest-args="-wplatter.wpr platter" --close-on-stop \
  --entity-ids="PLAYER,TARB,THOLE,TLIZ*,TLOCK,SINKT,TOOTH*,LZCOUNT,SPHEAD"
```

Private output: `build/native/monkey-first-key-02/`.

## Return with all three spearheads

The unchanged normal layout was played from its entry through the first
tooth and all three spearheads. After the original respawn from the high
UPHEAD drop, Max returned across the north float. He jumped onto the
HUBSOUTH wedge, rode the LONGPOKE lift down, collected the spearhead, and
jumped back before the float pulled away. He returned through the Hub
and rode the original PLATRO float west, jumping over its four beams.
In FIRSTUP he descended on the north side of the offset ledges, entered
APEFACE and jumped from its central lip into the last spearhead. The
final row was tick 23,980 at 507.66 seconds, 7,000 points, two lives and
75% health. This direct start does not advance the campaign.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO,HUB,GLASSES,LOWUPTRI,UPTRI,OBHALL,OBHALL2,UPHEAD,HUBNORTH,TOOTHBAR,HUBSOUTH,LONGPOKE,APEFACE \
scripts/verify_native_feedback.py build/native/monkey-ape-key \
  --route scripts/fixtures/monkey_return_lava.py --clock-step 8 --seconds 395 \
  --guest-args='-wplatter.wpr platter' --close-on-stop \
  --entity-ids='PLAYER,DROPPER,LZCOUNT,SINKT,SPHEAD,TARB,THOLE,TLIZ1,TLIZ2,TLOCK,TOOTHNUM,ACHUCK'
```

Private output: `build/native/monkey-ape-key-02/`.
