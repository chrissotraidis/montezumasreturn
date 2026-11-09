# Live retail Temple route on macOS

An Apple M2 running macOS 27.2 (26B123) launched the ARM64 app from
the pinned [U.S. retail V1.29W ISO](../../../INPUTS.md). The build included
the live pacing fix (`bf3a323`). This run used a fresh copy of the disc's
game directory with the disc's FMV-off configuration. Player `Y` was
created through the original UI, then Temple was started from the
campaign map using **Level Start**. The original campaign flag was on,
the replay flag was off, and the application received ordinary macOS
key events. No room, score, action, or progression state was injected.

| Original event | Observed result |
| --- | --- |
| Opening fall and NGCAVE stone jumps | Traversed CANNY, FUNNEL, NGCAVE and the rocking slab; entered NSHOOT through the high portal. |
| ENTER pressure buttons | Each original button awarded 100 points. The player crossed the eye gate into DROP. |
| FLEX bird fight | Two defeats added 500 points each. The original bridge enabled and the player crossed it to CURVE. |
| ENTERT and HOLLY | Continued through the next hall and dropped into FALL through the floor opening. |
| FALL hazard and respawn | Original skull hazard killed the player. Lives changed from 3 to 2, health returned to full, and the player respawned in CANNY with 1,200 points. The previous button and bird progress remained set on the return trip. |

The furthest live point was the lower cavern ramp in FALL. The attempt
did not beat Temple or earn a campaign unlock. The
[private completion fixture](../native-progression/RESULT.md) verifies
what happens after an original finish action separately.

Private evidence: `build/native/campaign-paced/ticks.csv`,
`flex.png`, `entert.png`, and `ROUTE.md` in the same run directory.
Relevant trace rows: score 100 at tick 23,996, 200 at 24,374, 700 at
29,417, 1,200 at 29,461, CURVE at 37,903, FALL at 42,744, and the
respawn at 58,684. These ticks follow one early menu-driven restart.

The separate [feedback driver](../../../../scripts/verify_native_feedback.py)
repeated the original route from a fresh profile and continued through the
lower cavern to Waterway. It sent ordinary key events and read original
state after each tick. In this run the clock was pinned for reproducible
test timing. At tick 8,667 the player still had three lives, earned the
first pearl and 1,700 total points, and had not completed the level.
The retail save still had no unlock. The guest handled a normal close
after the test released its keys.

```sh
scripts/verify_native_feedback.py build/native/temple-waterway-check \
  --route scripts/fixtures/temple_waterway.py --clock-step 8 --seconds 42
```

Private output: `build/native/temple-waterway-probe/`.

A longer run with the same test clock crossed the two moving floats,
defeated the original Waterway George, and went through both side ramps.
It pressed the west plate, jumped over the rising obstacle on the way
back, and reached the east gate before the original timer expired. It
stayed on the high bridge and entered the Exit chamber with 3,200 points,
one treasure and all three lives. This still stops short of the boss.

```sh
scripts/verify_native_feedback.py build/native/temple-rope-recheck \
  --route scripts/fixtures/temple_to_rope.py --clock-step 8 --seconds 53
```

Private output: `build/native/temple-rope-check/`.

The input test continued in the Exit chamber by jumping just outside the
rope and moving into it from the side. Original locomotion mode 4 began
at game time 211.62, with player height −45.943. Holding Up reached
height −32.228 at 215.78 while still attached. Turning around the rope
and releasing with Ctrl landed on the high starting pad at height
−35.169. The original treasure there brought the score to 4,200.

```sh
scripts/verify_native_feedback.py build/native/temple-climb-recheck \
  --route scripts/fixtures/temple_rope_climb.py --clock-step 8 --seconds 100
```

Private outputs: `build/native/temple-climb-check/` and
`build/native/route-pad-01/`.

Another normal campaign run entered the west doorway into DRUM at floor
height. Three original bounces took the player to the west rim, then the
high path back into EXIT. The player jumped onto the west pillar with
5,200 points, full health and three lives. The pillar sank and the
original `NORTHBRIDGE` object's height rose above −44. This verifies
the first bridge switch through its intended side room.

```sh
scripts/verify_native_feedback.py build/native/temple-drum-recheck \
  --route scripts/fixtures/temple_drum.py --clock-step 8 --seconds 125 \
  --entity-ids="PLAYER,EAGLEX*,WATGEO,GOG,NORTHBRIDGE*,SOUTHBRIDGE*,DRUMRAT"
```

Private output: `build/native/route-24/`.

The original alternate boss layout also completed by ordinary key input.
This was the stock `T1X` level selected with the original command line,
independently of the normal Temple route. The player pressed the boss
button, fought Gog, and lost one life. Gog retained his damage across
the respawn; further attacks defeated him and awarded 5,000 points.
The resulting door allowed entry to the treasure hall. The player
collected its treasure and dropped into SEEYAX. At tick 3,528 the game's
own action zone set the exit flag and transitioned to results state 4
with 6,000 points and two lives. The direct start had campaign mode
off and earned no unlock.

```sh
scripts/verify_native_feedback.py build/native/temple-boss-recheck \
  --route scripts/fixtures/temple_boss.py --guest-args="-wt1.wpr t1x" \
  --clock-step 8 --seconds 32
```

Private output: `build/native/temple-boss-check/`.

## Normal Temple completion and earned unlock

The combined route started at CANNY after creating a fresh player through
the original front end. It ran the original campaign with replay off.
Only held keys came from the private driver. The test clock was pinned
to eight milliseconds per present; these are game times.

| Game time | Original result |
| --- | --- |
| 257.97 s | Rode Jeffer's platter and Whiz walkway; returned through the high east portal. |
| 265.18 s | The east pillar had started raising SouthBridge. |
| 318.47 s | The three west drums and high return led to the west pillar, which started raising NorthBridge. |
| 345.24 s | Climbed the rope, jumped beside it, and crossed both raised bridge segments. |
| 360.43 s | Entered PLACE and earned the original Boss Start checkpoint with 6,700 points and seven treasures. |
| 399.43 s | Lost one life to Gog and respawned at the earned checkpoint. |
| 421.98 s | Defeated Gog for 5,000 points, opening the final door. |
| 437.32 s | Original SEEYA action set the exit flag and results state 4 at tick 26,110; two lives and 12,700 points before results bonuses. |

The original save writer stored the checkpoint, 20,700 best score after
results bonuses, and the first unlock. The earned save SHA-256 was
`d6871b2dd9aa4e62305d73a0d4bcb7f119c26e4636e8ba300eee0b4b5a348ab4`.
A fresh native process copied that file byte for byte, selected the
newly unlocked Cat Caves through the original map, and reached its
starting room. It then repeated the first-key route from that earned
save, installed the key in the original socket, and stopped in DWAYZ
at tick 10,341. This establishes the first campaign handoff.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=JEFFER \
scripts/verify_native_feedback.py build/native/temple-campaign \
  --route scripts/fixtures/temple_complete.py --clock-step 8 --seconds 195 \
  --entity-ids="PLAYER,EAGLEX*,WATGEO,GOG,NORTHBRIDGE*,SOUTHBRIDGE*,DRUMRAT,JEFFRAT"

MONTE_ENTITY_ANONYMOUS_ROOM=BLOWHALZ \
scripts/verify_native_feedback.py build/native/cat-earned-socket-check \
  --resume-profile build/native/temple-campaign/profile \
  --menu scripts/fixtures/menu_cat_caves.keys \
  --route scripts/fixtures/cat_caves_socket.py --clock-step 8 --seconds 120 \
  --entity-ids="PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,DOOR*,ZONE*" --close-on-stop
```

Private outputs: `build/native/temple-complete-03/`,
`build/native/cat-earned-entry/`, and `build/native/cat-earned-socket/`.
The tracked Temple fixture reproduced all 26,110 original gameplay rows
and the exact save bytes in `build/native/temple-campaign-recheck/`.
Only the elapsed host timestamp differed.
