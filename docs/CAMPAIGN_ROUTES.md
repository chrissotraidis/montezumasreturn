# Retail campaign routes after Temple

These notes use the normal `monte.ga0` campaign and its original room,
portal, placement, and object resources. Coordinates are world `(x, y, z)`.
They are landmarks; some need a moving platform, jump, climb, or fight.
Native startup traces confirmed the rooms listed as starts. In Cat Caves,
[native keyboard input](evidence/M7/live-cat-caves/RESULT.md) reached the
first key, opened its blade door, and took that key back across the wind
platforms to the first main door socket. A separate branch crossed the
turtle pool, collected two pearls, earned the second key in
`CPPUSHZ`, and used its escape hatch and the two ropes to collect
the separate wind key. The route carried that key through `CHURLZ`
and `FTHALLZ`, climbed the wind platforms, and used it to unlock the
original elevator route into the third keyholder chamber. A continuation
defeated all three keyholders, returned to `DWAYZ`, installed all
three keys, crossed the original balloon room, and defeated the three
Jaguars to trigger the normal `ENDIT` finish.

```sh
scripts/audit_campaign_route.py > build/campaign-route.json
scripts/audit_campaign_route.py --stage 2 --path DWAYZ PUSHZ
```

The report includes all directed links, original polygon vertices, the file
that supplied each polygon, and exact finish and Boss Start boxes. Its
shortest room paths ignore collision, locked gates, and vertical mechanics.
Collect a treasure before the checkpoint to make Boss Start available.

| Stage | Original start and handoff | Checkpoint | Actual finish |
| --- | --- | --- | --- |
| 2 · Cat Caves (`rec`) | `SEEYA`, falls to `DWAYZ` | `Z` | `ENDIT` near `(247.35, −35, 366.66)` |
| 3 · Lair of the Lavalord (`un`) | `ASTARTT`, settles at `(−75.42, 22.90, 15.98)` | `SURFACET` | `UNDONE` near `(−68.41, 35, 150.58)` |
| 4 · Dragonfly Dungeon (`water`) | `WENTER`, travels into `HICHAIR` | `BMIKES` | `WATEND` near `(−21.04, −12, −64.59)` |
| 5 · Monkey Madness (`platter`) | `INAPE`, falls into `APE` | `TAYCRIB` | `GONER` near `(−83.92, −70, 5.10)` |
| 7 · Spikes 'n' Skulls (`t2`) | `INCOME`, falls into `FOYA` | `SWITCHD` | `T2DOWN` near `(165.27, −38, 76.56)` |

### 2 · Cat Caves

1. Land in `DWAYZ`. Go west through `LEDHALLZ → LTHALLZ → BLOWHALZ →
   WTPNHALZ → STALFALZ → CCBHALLZ`. The shipped `rec.rec`
   confirms the route to `STALFALZ` and visits treasure side room `SCHNOZRZ`.
   The second attempt in that recording defeats `LTTONY` in `LTHALLZ` and
   continues west through the portal near `(131.8, 40.2, 299.0)`.
   `BLOW2Z` has pearls; a coin in `CPPUSHZ` is at `(55.36, 23.64, 348.19)`.
2. Defeat and collect the three interchangeable `KEY` drops: `RPKING` in
   `RPPUSHZ` `(62.61, 35.27, 278.99)`, `CPKING` in `CPPUSHZ`
   `(55.26, 29.14, 350.74)`, and `PZKING` in `PUSHZ`
   `(−15.54, 46.87, 235.44)`. From `CCBHALLZ` take `CURVCAVZ → CKWHALLZ`
   and use the bumper near `(63.05, 29.52, 270.71)` to reach `RPPUSHZ`.
   Then take `CKWHALLZ → TURTLE → CFHALLZ → CPPUSHZ`. The return loop
   is `CPPIPEZ → BUNCHALZ → CHURLZ → FTHALLZ → BLOWHALZ → LTHALLZ →
   LEDHALLZ → DWAYZ`. Pick up the separate `BLOWKEYZ` in `BUNCHALZ`
   `(87.73, 32.62, 345.75)`. It moves the `BLOWSLID` obstacle when used
   in `BLOW2Z` near `(53.25, 36.62, 235.80)`, on the `CCBHALLZ →
   BLOW2Z → PUSHZ` branch.
3. Walk into all three `DWAYZ` sockets at y `39.27`, z `312.42`, x
   `151.40`, `153.40`, and `155.40`. Each `DOORZONE.OAT` instance consumes
   one `KEY`, shows its installed key, and disables its matching `DOOR0/1/2`.
   All three rotating door bodies occupy the same opening; the light changes
   after two keys, so use the socket visuals to check all three.
4. Hop through the south opening `(153.58, 40.52, 314.26)`, then follow
   `SNAKE ↓ BALLYUP → BALLY → Z → NEWJAG`. In `BALLYUP` land on the low
   center pad, steer west to the second pad, and bounce across to the east
   shelf. Jump from the shelf in `BALLY` to catch the balloon's handle.
   Dismount south onto the middle deck before the low beam. Climb the
   four risers promptly and catch the drifting balloon from the high
   bridge. Dismount north onto the far deck, jump across four sliders,
   and steer from the final bumper onto the exit shelf. `BALDOOR`
   opens as Max approaches `Z`.
   The original `NEWJAG.RAT` chains `JAG0`,
   `JAG1`, `JAG2`: the first two deaths raise `CAGEY0/1` and enable the next
   cat; the last opens `BYECAT`. Each Jaguar starts with eight health.
   Follow increasing Z through the south portal `(247.35, −7.58, 363.22)`
   and drop into the `ENDIT` finish box.

### 3 · Lair of the Lavalord

1. In `ASTARTT`, the `ROTBUTT` at `(−52.77, 25.06, 16.15)` starts
   `ROTBOUNC`, the rotating bouncer plate at `(−64.63, 23.24, 16.15)`.
   Head toward `STBHAL2T` via the upper passage centered at
   `(−50.80, 30.40, 30.66)`, then drop into `BEGINT`. The south route is
   `RETHALLT → FHITT ↑ PENDROPT → ROBOINGT → CONNIE ↑ SURFACET`.
   `STBHAL2T` contains pearls and gems; `BEGINT` has a gem near
   `(−43.55, 4.64, 60.82)`.
2. The `BEGINT` bridge puzzle is `FUSE` at `(−69.82, 1.04, 51.59)` →
   `FUSEZ` socket near `(−43.45, 4.54, 46.62)` → rotating `BRID`.
   `BRIDZT.OAT` consumes the fuse and starts the bridge after one second.
   `PENDROPT` has a stationary climb rope and two moving ropes. The moving
   `LREPE` grab bar in `CONNIE`, initially near `(−60.75, 42.24, 111.42)`,
   reverses on grab/release; use it to approach the upper `SURFACET` portal
   at `(−68.50, 48.37, 111.67)`.
3. Enter `SURFACET` to enable `HBOSSPARENT` and reach `HBOSS` south at
   `(−68.41, 57.18, 118.40)`. `HOT` is the lava boss, initially centered
   around `(−68.42, 57.04, 130.80)`. Its death disables the `ENDMASK` link
   block and starts `HDOOR` at `(−68.42, 55.84, 143.01)`. Cross that opening
   into `UNDONE` and drop. The carrot/`FRANZONE` interaction is on a separate
   `DONKEYT` branch; it is not part of this bridge-to-boss route.

### 4 · Dragonfly Dungeon

1. `HICHAIR` has pearls on the opening descent and exits to `TSQUARE` near
   `(−16.70, 37.68, 6.02)`. Its lower gear puzzle uses `DISC`: pick one up
   in `WRITE` `(−34.28, −16.15, −14.22)`, and another on the `ZPLAT` in
   `ZING` near `(2.04, 27.22, −11.25)`. `HICHAIR ↓ DRAIN → ARCH → BREATH →
   DOME` links to these rooms. The left/right `SPINNER` sockets sit near
   `(−24.83, 6.59, 18.50)` and `(−8.24, 6.59, 18.50)`. Their values 1 and 2
   drive `PLATCOUNT`; both engaged start `RUSTL` and `RUSTH` together.
2. Collect both `OCTKEY` pickups. The east branch is `TSQUARE → DELUXE →
   BELLE → VENT → SNICK → CIRCA → JOINT → NJ → TOKEY1 → STATUES`; the key
   is at `(102.25, 26.14, −83.91)`. The west branch is `TSQUARE → STREAMER
   → L → SHSWING → TOKEY2 → NICKPIT`; the key is at `(−45.19, 36.44,
   −116.44)`. The branch graph is bidirectional but each room may have
   moving platforms or enemies; `NICKPIT` has a floor and walkway puzzle.
   The original pipe also links `DIVE ↓ PLUNGE → PLDOWN → PL2DOWN →
   PL2UP → PLUP ↑ GUN → JOINT`. Native input has verified the swim to
   GUN; the air supply is tight on this route.
3. Back at `TSQUARE`, go north to `DIVE`. Use the keys on `OCTZ1` first
   (socket around `(−2.11, 0.87, −13.20)`) then `OCTZ2` (moving socket starts
   around `(−2.11, 3.36, −25.87)`). The second enables `FANFORCE` and opens
   `OCTDOOR` high above at `(−2.04, 36.88, −25.45)`. Ride the route to
   `DROPIN ↓ DROPIT ↓ BMIKES`.
4. Start with `BIGMIKE` at `(−20.89, 7.30, −55.73)`; its death creates
   `MMIKE0/1`. The two medium enemies release `LMIKE0–5`. The six small
   deaths add to `OPENWATER`; at six it starts `WEXIT` after two seconds.
   Go toward decreasing Z through the north portal at
   `(−21.04, 8.64, −62.04)` and drop into `WATEND`.

### 5 · Monkey Madness

1. The spawn drops into `APE`, but its west exit is the locked `UPJAW`.
   Go east through `TOAPE → APEFACE → FIRSTUP → PLATRO → HUBEAST → HUB →
   HUBBOT → GLASSES`; the double-arrow pickup is near
   `(−0.04, −20.88, 5.96)`. Early treasure is in `FIRSTUP` and `PLATRO`.
2. The verified exit with the arrow uses the four moving ledges in
   `GLASSES → LOWUPTRI → UPTRI`. The map then links through `OBHALL →
   OBHALL2 → TOOTHBAR`. The other branch runs through `HUBBOT → HUB →
   HUBNORTH → UPHEAD → TOOTHBAR`, but requires getting back up the
   drop shaft. The `TARZ` socket (roughly `x −4.82, y 24.99, z 36.39`) consumes the
   double arrow, starts `SINKT`, and enables `TLIZ1/2`. Fight both lizards
   at the far side to change `LZCOUNT` and reopen `TLOCK`. `TOOTH1` sits
   under `SINKT`, the sinking platform whose
   placement is `(−4.96, 15.06, 58.63)`.
3. `TOOTH2` is in `CIRCDRP`, near `(−58.08, 8.29, 27.12)`. The room graph
   links it to `SANDLAND` via `FIGHTSLD`. A second approach is through
   `APEFACE → APECANON → FIRECATC → CATCHALL → CIRCDRP`. `STICKNUM = 3`
   opens the cannon's `SPDOOR`: bring the `SPHEAD` pickups from `APEFACE`
   `(−27.71, −6.82, 17.55)`, `UPHEAD`, and `LONGPOKE`. The
   other `TOOTH2` asset in `FIGHTDRP.RAT` is not a room in `PLATTER.LEV`.
4. Return `FIGHTSLD → SANDLAND → APEFACE → TOAPE → APE`. Seat each tooth
   in the jaw zones near `(−50.7, −9.14, 4.7)` and `(−50.6, −9.14, 5.7)`.
   `TOOTHNUM = 2` starts `UPJAW`. Cross west `GONE2 ↓ TAYCRIB`; defeat
   `TAYLOR` (15 starting health). Its death starts `PILLDOOR` and enables
   `PILLGEM`. Drop through the `PILLDOOR` opening into `GONER`. `DOWNDROP`
   also has a finish action but has no incoming link in the normal room graph.

### 7 · Spikes 'n' Skulls

1. From `FOYA` go `WORKS → BENDER ↑ BEACH`. From `BEACH` the boss route
   heads east through `BALL → BOPPER → LILINK → MCEAST → HOEAST → ENDOR`.
   `ENDOR` contains the `SKEY` at `(92.84, 13.22, 28.27)`, used at the
   `OPENSK` socket in `MZENTER`. Return to `BEACH` and take the north
   `MZENTER → MZRIGHT → MZT → MZEXIT → MAZER` branch for the brass `RING`
   at `(57.97, 17.67, −48.29)`. `MAZER` also has sockets consuming the
   two `HDKEY1` pickups found in `HDKEE` and `WELL`.
2. The `DINGDONG` sensor is a child of the `APPROACH` platform in `ENDOR`.
   Inserting the ring starts `APPROACH` and `ENDBLOCK` and reveals
   `BULLRING`. Grabbing `BULLRING` disables `BULLMASK` on the south link
   and raises `BULLDOOR`. A separate `WATKEY` in `ENDOR` works the `TANK`
   wheel in the connected lower water rooms.
3. Proceed `SLIDE → ESCAPE → LEAVE → CONVOY ↓ SWITCHD ↓ SKBROOM`.
   `SWITCHD` has a gem before the boss and an earlier pearl is in `WORKS`.
   The `WAKEZONE` activates the final fight. Defeat `SKB0/1/2`;
   `SKCOUNT = 3` opens `SKDEND`. Cross the east portal at
   `(162.39, −16.26, 76.56)` and drop into `T2DOWN`.
