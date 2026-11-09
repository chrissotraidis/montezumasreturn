# Dragonfly Dungeon: original dive and air shaft

A native ARM64 macOS run on Apple M2, macOS 27.2 (26B123), used the
[pinned U.S. V1.29W disc](../../../INPUTS.md) and the original
`-wwater.wpr water` direct start. The feedback fixture sent only keys
at eight milliseconds per present; it did not use replay mode or
write game state. This tests the underwater opening separately from
the earned campaign.

The original fall passed from WENTER to HICHAIR, collected the five
opening pearls, and entered locomotion mode 2. In this mode Up and
Down change pitch; Ctrl propels the player. The input route took the
submerged opening into DRAIN, swam deeper to reach ARCH, braked and
turned upward below the air shaft, then entered BREATH and DOME.
The player's air returned to full at the DOME surface at tick 1,825.
All three lives remained, with 2,500 points and about 61% health.

```sh
scripts/verify_native_feedback.py build/native/dragonfly-drain-recheck \
  --route scripts/fixtures/dragonfly_drain.py --clock-step 8 --seconds 50 \
  --guest-args="-wwater.wpr water" --entity-ids="PLAYER" --close-on-stop
```

Private output: `build/native/dragonfly-drain-check/`.

A longer run crossed the east bank to ZING. At the bottom of the shaft
the original launcher wall sent Max west at about 25 world units per
second. Holding direction too soon cut that rebound short. Releasing
the keys until the ramp kicked Max upward, then steering onto three
alternating bumpers, reached the central platter. The original disc
at (2.04, 27.218, −11.246) disappeared after tick 3,038; the platter
remained and the player stood at height 27.608 with three lives. The
pickup did not award score.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING \
scripts/verify_native_feedback.py build/native/dragonfly-disc-recheck \
  --route scripts/fixtures/dragonfly_zing.py --clock-step 8 --seconds 55 \
  --guest-args="-wwater.wpr water" --entity-ids="PLAYER" --close-on-stop
```

Private output: `build/native/dragonfly-disc-check/`.

The longer route rebounded out of ZING, climbed around the DOME bank,
and entered WRITE. A dive reached the original bubble switch, which
disabled the upward force. The second disc at
(−34.282, −16.148, −14.224) disappeared after tick 4,399. The player
surfaced, climbed onto the bridge, and returned to TOWRITE at tick
4,898 with full air, three lives, and both original pickups recorded.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE \
scripts/verify_native_feedback.py build/native/dragonfly-write-recheck \
  --route scripts/fixtures/dragonfly_write.py --clock-step 8 --seconds 87 \
  --guest-args="-wwater.wpr water" --entity-ids="PLAYER,FBZOO,FZONE" --close-on-stop
```

Private output: `build/native/dragonfly-write-check/`.

The next input run brought both discs back through DOME, BREATH, ARCH
and DRAIN, then surfaced and walked around the HICHAIR pool. It
installed the west disc, lost one life to the dragonflies, and
respawned from the original entrance. The west socket stayed set and
the remaining disc survived. The player installed it in the east
socket, then both lift models changed height. At tick 8,292 both
original discs were active, both socket zones were inactive, and
the player had two lives and 90% health.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE \
scripts/verify_native_feedback.py build/native/dragonfly-sockets-recheck \
  --route scripts/fixtures/dragonfly_sockets.py --clock-step 8 --seconds 160 \
  --guest-args="-wwater.wpr water" --close-on-stop \
  --entity-ids="PLAYER,FBZOO,FZONE,DISCSL,DISCSR,RUSTL,RUSTH,PLATCOUNT,ZONEL,ZONER"
```

Private output: `build/native/dragonfly-sockets-check/`.

The next run swam onto the low lift, jumped to the second lift when
it was near the low point of its path, and rode it above the pool.
The player landed on the upper slab, then made a second jump through
the north doorway into TSQUARE. The original room changed at tick
9,143 with two lives and about 76% health.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE \
scripts/verify_native_feedback.py build/native/dragonfly-lifts-recheck \
  --route scripts/fixtures/dragonfly_lifts.py --clock-step 8 --seconds 152 \
  --guest-args="-wwater.wpr water" --close-on-stop \
  --entity-ids="PLAYER,FBZOO,FZONE,DISCSL,DISCSR,RUSTL,RUSTH,PLATCOUNT,ZONEL,ZONER"
```

Private output: `build/native/dragonfly-lifts-check/`. Both town
square key branches and the campaign exit remain in progress.

The west branch reached STREAMER and crossed the original river. The
current carried Max back on a swimming attempt. The successful route
jumped across three sinking stones, the center bank, two more stones,
and the far bank. Max reached L at stage time 264.23 seconds with two
lives, 2,500 points, and 76% health, the same as at the start of the river.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE \
scripts/verify_native_feedback.py build/native/dragonfly-streamer-recheck \
  --route scripts/fixtures/dragonfly_streamer.py --clock-step 8 --seconds 220 \
  --guest-args="-wwater.wpr water" --close-on-stop \
  --entity-ids="PLAYER,FBZOO,FZONE,DISCSL,DISCSR,RUSTL,RUSTH,PLATCOUNT,ZONEL,ZONER,SINKER*"
```

Private output: `build/native/dragonfly-west-03/`.

The next run passed the hall guard and used the three original BOOTY
bouncers in SHSWING. The last jump caught the horizontal rope. Max
swung toward the high bank and jumped off, then crossed TOKEY2 and
entered NICKPIT at tick 12,460. The approach restored his health to
100%; two lives remained. The key and return from NICKPIT are separate
from this verified approach.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE \
scripts/verify_native_feedback.py build/native/dragonfly-nickpit-recheck \
  --route scripts/fixtures/dragonfly_nickpit.py --clock-step 8 --seconds 225 \
  --guest-args="-wwater.wpr water" --close-on-stop \
  --entity-ids="PLAYER,FBZOO,FZONE,DISCSL,DISCSR,RUSTL,RUSTH,PLATCOUNT,ZONEL,ZONER,SINKER*,BOOTY*,LNICK,SHNICK"
```

Private output: `build/native/dragonfly-nickpit-02/`.

Max then crossed the original NICKPIT walkway and jumped to the west
octagonal key. The key disappeared at tick 12,890, and the original
game awarded 1,000 points. The walkway started retracting in that
same tick and moved 15 units. The platform at the end also lowered,
dropping Max into the guard pit with two lives and full health. The
subsequent fight attempt did not clear both guards.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE,NICKPIT \
scripts/verify_native_feedback.py build/native/dragonfly-west-key-recheck \
  --route scripts/fixtures/dragonfly_west_key.py --clock-step 8 --seconds 240 \
  --guest-args="-wwater.wpr water" --close-on-stop \
  --entity-ids="PLAYER,FBZOO,FZONE,DISCSL,DISCSR,RUSTL,RUSTH,PLATCOUNT,ZONEL,ZONER,SINKER*,BOOTY*,LNICK,SHNICK,NICKPIT*,PIT*"
```

Private output: `build/native/dragonfly-west-pickup-01/`.

A separate input run entered DIVE from TSQUARE and swam through
PLUNGE, PLDOWN, PL2DOWN, PL2UP, and PLUP to surface in GUN on the
east branch. It reached the surface at tick 11,630 with full air,
two lives, 13,000 points and 11% health. The last portion of the
swim exhausted the air supply. This proves the pipe route and
its connection to the east branch; it does not prove the east key.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE \
scripts/verify_native_feedback.py build/native/dragonfly-pipe-recheck \
  --route scripts/fixtures/dragonfly_pipe.py --clock-step 8 --seconds 230 \
  --guest-args="-wwater.wpr water" --close-on-stop \
  --entity-ids="PLAYER,FBZOO,FZONE,DISCSL,DISCSR,RUSTL,RUSTH,PLATCOUNT,ZONEL,ZONER,OC*,FANFORCE,GNICK"
```

Private output: `build/native/dragonfly-pipe-03/`.

For the lift investigation, a private room diagnostic kept the original
VENT collision mesh and lift objects, used an entry camera in the pool,
and omitted unrelated rooms. A native input recording was played through
the pinned original Win32 executable in CrossOver. Both executions put
Max at `(31.378529, 28.961016, 1.424556)` against the lift at tick 258 and
matched the same sampled position on the subsequent dive at tick 312.
This comparison checks the obstruction under those inputs. It does not
establish that this is the intended route out of the pool.

Private output: `build/native/vent-isolate-minimal-01/`.

## Earned campaign through TSQUARE

The original profile saved by the Lair of the Lavalord completion
was copied unchanged to a fresh native process. The original map
selected Dragonfly Dungeon. This run adjusted the DOME jumps to the
player's surface motion and confirmed the second disc disappeared
before leaving WRITE. Both original sockets were active before and
after a death. From the pool respawn Max swam straight to the first
lift, transferred to the high lift, and reached TSQUARE at tick
9,612 with two lives, 88% health, and full air. The original campaign
index was 3, with mode 0 and replay disabled.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE \
scripts/verify_native_feedback.py build/native/dragonfly-campaign-recheck \
  --route scripts/fixtures/dragonfly_campaign.py --clock-step 8 --seconds 310 \
  --resume-profile build/lair-upper-e-earned/profile --menu scripts/fixtures/menu_dragonfly.keys \
  --entity-ids="PLAYER,FBZOO,FZONE,DISCS*,RUST*" --close-on-stop
```

The original trace is in `build/native/dragonfly-earned-west-key-06/`.
The campaign finish and fourth unlock remain in progress.

The earned run crossed STREAMER by leaving its first sinking stone
earlier. It rode the SHSWING rope, picked up the west octagonal key at
stage time 289.91, and defeated both original pit guards with standing
punches. Both guards reached zero health, their death awards took the
score from 3,500 to 7,500, and the original pit floor began to rise.
One ordinary respawn during the fight preserved the key and first
guard's defeat. A separate run repeated the same route and rode the
floor back to height 35.83.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE,NICKPIT \
scripts/verify_native_feedback.py build/native/dragonfly-campaign-west-recheck \
  --route scripts/fixtures/dragonfly_campaign_west.py --clock-step 8 --seconds 345 \
  --resume-profile build/lair-upper-e-earned/profile --menu scripts/fixtures/menu_dragonfly.keys \
  --entity-ids="PLAYER,FBZOO,FZONE,DISCS*,RUST*,SINK*,PIT*,NICKPIT*" --close-on-stop
```

Private output: `build/native/dragonfly-earned-nickpit-02/` (tick
14,702, one life, full health). The return exploration is in
`build/native/dragonfly-earned-return-01/`.

## Separate original boss layout

The original `WATERX` layout starts above the Dragonfly arena.
Ordinary kicks and punches defeated the big enemy, both medium
enemies, and all six small enemies. The original exit door rose
3.5 units. A separate jump cleared the raised sill, and the player
dropped into WATENDX. The engine registered the finish at tick 10,882
with two lives, 63% health, and 2,500 points. The alternate layout
does not unlock anything in the campaign.

```sh
scripts/verify_native_feedback.py build/native/dragonfly-boss-recheck \
  --route scripts/fixtures/dragonfly_boss.py --clock-step 8 --seconds 150 \
  --guest-args="-wwater.wpr waterx" \
  --entity-ids="PLAYER,BIGMIKE,MMIKE*,LMIKE*,WEXIT,OPENWATER"
```

Private output: `build/native/dragonfly-boss-06/`.

The earned west return used a second jump from the raised pit floor
to reach TOKEY2. The original SHSWING current carried Max toward the
lower doorway. He jumped out of the water, returned through L, crossed
all the STREAMER stones in reverse, and climbed the approach ramp to
jump onto the TSQUARE shelf. Turning before entering SHSWING reduced
damage from the guard. Tick 16,880 returned to the junction with the
west key, one life, 90% health, and 7,500 points. The profile was the
unchanged Lair result when this run began.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE,NICKPIT \
scripts/verify_native_feedback.py build/native/dragonfly-campaign-return-recheck \
  --route scripts/fixtures/dragonfly_campaign_return.py --clock-step 8 --seconds 345 \
  --resume-profile build/lair-upper-e-earned/profile --menu scripts/fixtures/menu_dragonfly.keys \
  --entity-ids="PLAYER,FBZOO,FZONE,DISCS*,RUST*,SINK*,PIT*,NICKPIT*" --close-on-stop
```

Private output: `build/native/dragonfly-earned-return-08/`.

The earned run continued from TSQUARE into DIVE. Keeping Max centered
during the fall entered the original PLUNGE shaft without fall damage.
He swam through the pipe, moved the original block up the GUN ramp,
jumped through the raised doorway, and used the eleven original
bumpers to reach the high NJ shelf. The campaign trace at tick 21,270
still had one life, 54% health, and the west key. No level reload,
save edit, or direct launch was used between the branches.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE,NICKPIT,DIVE,GUN,NJ,JOINT \
scripts/verify_native_feedback.py build/native/dragonfly-campaign-east-recheck \
  --route scripts/fixtures/dragonfly_campaign_east.py --clock-step 8 --seconds 410 \
  --resume-profile build/lair-upper-e-earned/profile --menu scripts/fixtures/menu_dragonfly.keys \
  --entity-ids="PLAYER,FBZOO,FZONE,DISCS*,RUST*,SINK*,PIT*,NICKPIT*,GNICK,BOOTY*,BUMP*,MIKE*" \
  --close-on-stop
```

Private output: `build/native/dragonfly-earned-east-02/`.

## Earned normal finish

A fresh native process opened the unedited Lair result and selected
Dragonfly Dungeon through the stock map. Max took both discs and both
octopus keys, defeated the four branch guards, returned from the east
side, and gained an original extra life in CIRCA. Both SNICK bananas
restored health. The original VENT button raised its platform; a dive
under it returned through BELLE and DELUXE to TSQUARE. The two DIVE
sockets opened the skull, enabled the original fan, and unlocked the
route through DROPIN and DROPIT.

The original Boss Start save was available on entering BMIKES. Ordinary
combat defeated BIGMIKE, both middle dragonflies, and all six small
dragonflies, opening the raised door. The original WATEND trigger
registered `state=4` and `exit_flag=1` at tick 42,496, 1,000.50 stage
seconds. Max finished with one life, 50% health and 31,000 live points.
The saved result was 34,000 points at 1,000 seconds, advancing the
campaign from unlock index 3 to 4. The next native process reopened
that file to start Monkey Madness.

The successful run used the original ISO data and a private controller
with two paused input continuations: diving away from the VENT wall
and jumping over the DIVE fan lip. Those input recoveries are included
in the reusable `scripts/fixtures/dragonfly_campaign_finish.py` route.
The private evidence is `build/native/dragonfly-earned-finish-02/`.
