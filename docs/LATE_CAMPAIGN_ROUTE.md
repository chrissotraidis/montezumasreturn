# Retail campaign routes: stages 6–9

These routes use the normal U.S. retail levels from the supplied disc. They
follow room links and placed triggers in the original `LEV`, `POR`, `RAT`, and
`OAT` files. Positions are approximate world `(x, y, z)` landmarks; they are
not player targets or a record of completed play. The room lists omit short
detours for health and treasure. Collect some treasure before each checkpoint
if testing Boss Start. Use the normal starts for a campaign playthrough.

### 6 · Aztec Circus (`FLINGY`)

1. In `FIVEJUMP`, touch the four pads at y about `0.7–1.7`, in a loop around
   `(x,z)` `(7.76,−71.78) → (−4.37,−71.78) → (−4.37,−59.90) →
   (7.76,−59.90)`. Each press expires after 16 seconds; the counter needs
   all four active. Then take `TURNCAN → CIRFLIN2 → CFHOOK → BOINGRM →
   PHALL3 → HEADER → HALLA → FLING`, using the ropes and bouncers.
2. The exit gate in `FLING` needs `DUHKEY`. Take `DROPHALL ↓ BIGSWING →
   SWHALLA → BFLY → QSPIRE → BUFTRICK → BASHOOT2`. Roll the ball from its
   resting point `(31.28,−5.70,110.47)` into the launcher basket at
   `(32.61,−7.09,108.34)`. The switch near `(27.18,−5.78,106.85)` drives
   the basket up to about `(32.61,−2.60,118.33)`. Time the shot against the
   west gong at y `−1.51`, z `128.36`, moving between x `32.61` and `38.61`.
   The hit raises the west barrier. Reload the ball from the east and time
   a second shot for the south gong at z `128.36`, oscillating around x
   `32.61`. Reload from the west for the third shot; the east gong
   swings around x `29.61` and raises the blocker on the high return
   catwalk. The south route connects `BSHALL → SQUIRTUP → ROLLERM →
   BLADHALL → THWACK ↓ FINSLIDE → FANBOUNC` and returns to the high east
   doorway of `BASHOOT2`. The high west doorway leads to `PADKEYHA → LAVA`.
   [The native input test](evidence/M7/live-aztec-circus/RESULT.md) verifies
   all three gong hits, the original Glen fight, the wedge lift, the roller,
   the Thwack stones, the fan return across the catwalk, and the paddle
   and bridge to the west key. The launcher checkpoint retains the
   opened gates and the first Glen's damage.
3. In `LAVA`, move through the cage trigger at x `−35.36..−32.87`, z
   `119.67..125.39`, y `1.41..4.90`. It raises the cage near
   `(−41.89,0.40,122.13)` and wakes Glen. The lava trigger for Glen lowers
   the cage; the attached key moves from about y `6.65` back down to
   `3.40`. The native route uses jump kicks to knock Glen off the bridge,
   then jumps into the lowered cage. The native return crossed the paddle
   again and used the key's reopened north exit from `BASHOOT2` to
   `BUFTRICK`, climbed the spiral, and crossed the butterfly bridge in
   reverse. The wing frames are open; jump from the ends of their
   supporting middle strips. Ride the four return swings and jump
   north across the ramp opening into `DROPHALL`. In `FLING`, the jet
   near `(13.44,−3.89,10.85)` lifts Max back toward the arm and long rope.
   The native run used the key at `(24.90,14.33,22.08)` to open
   `SWINGHAL`.
4. In `SWINGHAL`, slide south near x `24.84`; release the keys past z
   `35.5` so the far-wall bumper sends Max back into the lower pad.
   When the lower pad lifts him near z `29.1`, steer south again to the
   middle bumper at z `30.6` and ride it up to the exit shelf. Jump west
   near z `36.5` into `TOCHICK`, then walk west to `HELP`.
   Press the button near `(6.94,5.2,33.32)`, then `(6.90,5.2,39.29)`,
   then `(7.94,5.2,36.31)`. From the center button walk to x `5.69`,
   then jump in sequence onto the three rising blocks near x
   `4.15`, `1.76`, and `−0.78`, keeping z near `36.31`. They
   reset on a timer; Glen can also trigger the buttons. Jump west to
   the floor sensor near `(−3.75,7.46,36.4)` to start the wind.
   Stay near `(−3.68,36.42)` in X/Z while it carries Max through
   `GONE2` into `TOBOSS`. The normal input run verified this ascent.
   Collect the watermelons on the raised path in `TOBOSS` and jump
   west over the threshold near x `−21.50`, z `36.12`. Follow
   `SHORT` into `KGROOM`.
5. King George has ten health and ignores ordinary attack damage. Lure him
   across the pendulum hammer and touch the lit button to swing it. The
   buttons alternate: start at x `−38.45`, z `27.22`, then use z `45.02`.
   Go around the guard posts and jump onto each button from behind.
   The smaller Georges can respawn; the King's death opens `KGLITTLE`.
   Cross the low-x opening and drop down `ENDIT` around x `−47.39`, z
   `36.12` until the finish triggers at y `52.45..69.11`.

### 7 · Spikes 'n' Skulls (`T2`)

1. `INCOME` drops into `FOYA`. Kill the skull guard there; its death
   clears the east link. Take `WORKS → BENDER ↑ BEACH → BALL → BOPPER →
   LILINK → MCEAST → HOEAST → ENDOR`. Pick up `SKEY` from the balcony
   at `(92.84,13.22,28.27)` before dropping toward the bull.
2. Backtrack to `BEACH → MZENTER` and walk into the lock near
   `(59.73,14.12,−17.14)` with `SKEY`. The shortest maze link sequence is
   `MZRIGHT → MZT → MZEXIT → MAZER`. Take the brass ring at
   `(57.97,17.67,−48.29)`. The original west ramp reaches solid keyhole
   barriers. Two `HDKEY1` pickups in `HDKEE` and `WELL` operate the
   barriers on either side of the ring. The guarded `HDKEE` key is at
   `(63.44,0.78,30.97)`. The wall button at `(73.81,0.24,32.87)` opens
   its bars from the south. The second key is at `(86.60,−3.42,46.94)`
   in `WELL`, reached through `DUH → DIVER → CROSS`. Use both sockets
   on one side to raise the barriers and walk up that ramp.
3. Take `ELBOW → MCWEST → HOWEST` to the west upper balcony in `ENDOR`
   and collect `WATKEY` near `(85.24,13.22,42.43)`. Return to
   `ELBOW → FUNNEL → SKALLEY → DUH`. Dive through `DIVER → UP → GASP →
   TANK` with the water key. Its socket is near
   `(87.69,−7.95,32.86)`; the wheel blocks the submerged passage to
   `UPTO` until it moves. `UPTO` leads up into lower `ENDOR`.
4. Touch the original floating platform initially at
   `(89.01,3.72,30.46)` with the brass ring. The platform and
   `ENDBLOCK` begin moving and the bull's nose ring becomes available.
   Grab its horizontal handle near `(89.04,5.50,39.78)` to open the
   door and remove the south link mask. Its path lowers the handle
   toward y `2.89`.
5. Take `SLIDE → ESCAPE → LEAVE → CONVOY ↓ SWITCHD ↓ SKBROOM`. There is a
   checkpoint and gem in `SWITCHD`. Enter the arena to wake and defeat
   `SKB0`, `SKB1`, and `SKB2` (five health each). Their deaths count;
   the spawned `SKFELLA` skulls are hazards. Ten seconds after the third
   counted death, the exit door starts opening. Cross east around
   `(162.39,−16.26,76.56)` and drop through `T2DOWN`.

### 8 · Rat Race (`CHRIST`)

1. From `WELCOME`, go through `THEREST → F → FLEFT → DROPS → TOVAT →
   VATOR`. Push either ball onto the plate centered near
   `(118.52,1.19,−21.98)` so it keeps the lift active while you step off.
   Ride up to `TOPVAT → WASHER → SWEEP → TOWELL → TOOWELL → INTOIT`.
   Drop into `PURDIE` and collect `ATEKEY` near `(128.25,9.68,−51.77)`.
   Return via `RESET → DROPS → FLEFT → F → THEREST → WELCOME`.
2. Follow the other branch through `SPIBOUND → SPIRAL`. Touch the socket
   near `(50.35,−2.88,14.61)` with `ATEKEY`, then follow `TOSPIND →
   SPINDY → SLIDE → BUMHALL → CIRCK`. Pick up `RINGER` around
   `(3.98,2.37,8.60)`. Go down to `LOCRICK`; the socket near
   `(2.06,−29.26,8.33)` consumes `RINGER` and sets the rocking plank in
   motion. Cross to `KEY1` and take `CONKEY` at `(−11.96,−30.00,8.34)`.
   Picking it up starts the return lift; the `SHOOT → MRBOT → MRBUMP →
   MRTOP → CIRCK` side of the loop also links back to the upper rooms.
3. Return to `F`, take `FRIGHT → FLOWER`, and step into the flower's
   key zone near `(121.01,4.95,−3.82)`. `CONKEY` opens the petals; pick
   up health here if needed. Pass through `LIL` into `RBOSS` to save at
   the checkpoint and wake the boss.
4. Defeat the large rat `BRAT` (eight health), avoiding its leap and tail
   attacks. Its death disables the small-rat factories and signals the
   remaining little rats to die. All five little-rat slots count toward the
   hatch; they do not each require a separate player kill. Drop through
   the opened hatch at `(150.90,4.24,12.05)` into `RATEND`.

### 9 · Halls of Montezuma (`WOOD`)

1. Drop from `DROPIN` into `WSTART`. To get the cross, follow `SOLVE →
   T0 → L2 → TTOO → ROTATE → LLEEV → ROOTER → LLEAV → FASTLANE →
   OTOUND → OUNDIE`. In `TTOO`, circle the divider near z `−199.65`;
   its arms do not connect across the middle. Time the tilting decks
   and the two sets of orbiting decks. The [native route](evidence/M7/live-halls/RESULT.md)
   crossed all three bridges. Punch the archer in `OUNDIE` to lower
   the bars. Ride `UNUP`, then jump east from its edge around
   `(−114.54,5.40,−208.09)` to catch `CROSS` at
   `(−110.24,4.39,−208.09)`.
2. Backtrack over the same three bridges to `T0 → RAMPS → RAMPUP`.
   Jump near x `12.22`, `22.52`, `33.11`, and `43.67` as
   the four ramps lift Max. Use `CROSS` at the socket near
   `(52.97,18.44,−192.48)` to remove the blocker. Go around the
   pedestal near z `−193.50`; the native run verified the open portal
   into `RAMPOUT`. Follow `RAMPOUT →
   FLIP → CLOW → CREPE → L01 → WHEELS → ROUND → TSQ → JUMPER ↓
   SKIING → KILLER`. Keep the original downhill momentum and jump near
   z `−158.62`; jumping early hits the far lip. Approach the east pedestal around
   `(16.33,22.00,−190.29)` to wake the archer `KILLAR`; defeat him to
   lower the actual cube pedestal near `(−1.67,22.00,−190.29)` and
   unlock the way out. The native run verified the fight and cube pickup.
   Jump through the raised north exit and use `FALLING → TOUT` to return.
3. From `TOUT` go `TORING → RING → TOCONMAN → CONMAN`. The normal
   native run verified the three spinning rings; jump while moving
   north near z `−212.03`, `−217.03`, and `−222.03`. Continue through
   `TOGEER → GEER → TOUND → UNDIE`. The native route crossed the three
   reversed conveyors and the three Geer decks, exiting on the solid
   west shelf beside the lift. Defeat `UNDIARCH` around
   `(−12.04,2.33,−325.91)` and jump into the cube once it lowers to
   `(−12.04,1.58,−328.74)`. The normal native run earned both cubes.
   Cross the Geer decks, conveyors, and rings in reverse to return to
   `WSTART`. If low on health, detour to the east shelf of `ROTATE`;
   there are two watermelons at x `−5.13`, z `−199.34` and `−196.34`.
4. Use both sockets around x `−0.51`, z `−187.74` and `−182.20`. The
   second cube starts the east boss door rotating and closes the north
   branch. Face east at x `0.90`, z `−184.99` and time a running jump
   past the blade. The normal native run verified both sockets and
   entry through `TOBOSS → MROOM`. Jump-kick Montezuma's head, the only damageable
   body part; watch for projectiles and use the floor bounce or an opening
   after a cast for height. Montezuma starts with ten health. His death
   ejects `MBKEY` into the room. Pick it up, return to `WSTART`, and
   jump onto the raised hub walkway to insert it at `(−11.59,0.67,−184.83)`.
   Then approach the west doors through the enabled `ENDGAME`
   box at x `−27.93..−16.81`, z `−189.86..−179.80`. The [complete native
   run](evidence/M7/live-halls/RESULT.md) defeated Montezuma, collected
   the original key, and triggered this finish.

The [PC boss guide](https://gamefaqs.gamespot.com/pc/197982-montezumas-return/faqs/58822)
gives first-hand combat advice for a retail version. Some details differ
from the U.S. disc, especially King George. Recorded PC runs are available
for [Aztec Circus](https://www.speedrun.com/monte/runs/pyd5vqqm),
[Spikes 'n' Skulls](https://www.speedrun.com/monte/runs/yw1j8e3z),
[Rat Race](https://www.speedrun.com/monte/runs/2ywr53m4), and
[Halls of Montezuma](https://www.speedrun.com/monte/runs/pydnpqwm); any%
routes may skip puzzles. These recordings were not used to verify the route
above.
