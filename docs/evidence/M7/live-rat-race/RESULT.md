# Rat Race: original normal route and finish

Native ARM64 macOS ran the original U.S. retail `CHRIST` map from its
normal `WELCOME` start. The controller supplied ordinary movement and
jump keys. It jumped past the opening guards onto the east ramp, crossed
the two low entrances, and used the three ramps in `F` to enter `FLEFT`.

In `DROPS`, the controller read the positions of the four panels on each
original leaf and jumped to the next leaf before the panels folded. The
last jump reached the high east walkway. The player crossed `TOVAT` and
entered `VATOR` at tick 2,748 with 70% health and all three lives. The
native host reported no undeliverable calls.

```sh
scripts/verify_native_feedback.py build/rat-opening-recheck \
  --route scripts/fixtures/rat_opening.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*' --seconds 40 --close-on-stop
```

Private evidence: `build/rat-opening-recheck/`. This direct normal-map run
ends at the lift room and does not record a campaign result or unlock.

In `VATOR`, the player rolled the first weight onto the floor switch,
lowering the lift. The second weight was freed from the corner and rolled
into the lowered cage. It held the cage at the bottom after the first
weight was removed from the switch. The player jumped into the centered
opening, rolled the second weight off, rode the rising cage, and jumped
to the upper walkway. At tick 5,306 the player entered `TOPVAT` with 70%
health and three lives. The trace shows the elevator at its lower stop
under each weight in turn and then rising past y 30. The native host
reported no undeliverable calls.

The two weights and lift can be seen in the [original PC playthrough](https://www.youtube.com/watch?v=_Avsm3BcnWk&t=155s).

```sh
scripts/verify_native_feedback.py build/rat-lift-recheck \
  --route scripts/fixtures/rat_lift.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2' \
  --seconds 75 --close-on-stop
```

Private evidence: `build/rat-route-m/`.

The player crossed the skull corridor above the lift, jumped onto the
footstep in `WASHER`, and boarded all three original rotating platforms.
The controller used their live positions to time each jump. The final
jump reached the north ledge, and the player entered `SWEEP` at tick
6,388 with the same 70% health and all three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=WASHER \
scripts/verify_native_feedback.py build/rat-washer-recheck \
  --route scripts/fixtures/rat_washer.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2' \
  --seconds 85 --close-on-stop
```

Private evidence: `build/rat-washer-a/`.

The player took the original bumper up to the moving `SWEEP` rope and
released onto the first crossbeam. Four more jumps cleared the corridor,
including a brief landing on a moving rod. The route then followed the
descending `TOWELL` and `TOOWELL` passages into `INTOIT`, circled the
raised well, and used its west bumper to clear the rim. The original
`ATEKEY` awarded 1,000 points during the drop into `PURDIE` at tick 7,792.

The player used `PURDIE`'s return bumper, walked around the well rim, and
crossed `RESET` to the high north ledge in `DROPS`. At tick 8,296 the
player carried the key, had 6,000 points and 54% health, and retained all
three lives. The native host reported no undeliverable calls.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=WASHER \
scripts/verify_native_feedback.py build/rat-key-return-recheck \
  --route scripts/fixtures/rat_key_return.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2,ATEKEY' \
  --seconds 100 --close-on-stop
```

Private evidence: `build/rat-key-f/`.

From the north ledge, the player returned to the east walkway and waited
for the three original leaves to line up in reverse. The trace shows
three separate landings at y 7.993, 6.990, and 5.998. The player jumped
back to the west ledge, restored health with the north melon, and
returned through `FLEFT`, `F`, and `THEREST` to `WELCOME` at tick 10,272
with the placement key, 6,200 points, and all three lives. The native
host reported no undeliverable calls.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=WASHER \
scripts/verify_native_feedback.py build/rat-back-recheck \
  --route scripts/fixtures/rat_back.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2,ATEKEY' \
  --seconds 120 --close-on-stop
```

Private evidence: `build/rat-back-recheck/`.

The player jumped onto the foot of the first WELCOME ramp and then used
the seven original rising ramps. Taking the outside edge on the last
ramp cleared the bouncing skull. The route entered `SPIBOUND`, caught
the vertical `SPIRAL` rope, climbed down without fall damage, and went
around the columns to the key socket. `ATE` activated, `SPDOOR` lowered
by one world unit, and `DOORHI` rose by one world unit. The player
entered `TOSPIND` and stopped at tick 12,291 with 10,200 points, 53%
health, and all three lives. No undeliverable host calls were reported.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=WASHER \
scripts/verify_native_feedback.py build/rat-socket-recheck \
  --route scripts/fixtures/rat_socket.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2,ATEKEY,ATE,SPDOOR,DOORHI' \
  --seconds 320 --close-on-stop
```

Private evidence: `build/rat-socket-recheck/`.

The player entered `SPINDY` and pressed the original floor button. It
lowered `SCORE` for 12 seconds. The player turned, crossed all three
plinths, and returned over the three launch ramps without stopping between
landings. The original bumper carried the player through the timed gate
and onto the upper shelf at y 4.61. Two melons restored full health before
the player descended through `SLIDE` to `BUMHALL`. The independent fixture
stopped at tick 14,557 with 12,100 points and all three lives. No undeliverable
host calls were reported.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=WASHER \
scripts/verify_native_feedback.py build/rat-spindy-recheck \
  --route scripts/fixtures/rat_spindy.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2,ATEKEY,ATE,SPDOOR,DOORHI,SCORE,SPID' \
  --seconds 335 --close-on-stop
```

Private evidence: `build/rat-spindy-recheck/`. The timed route is also
visible in the [original PC playthrough](https://www.youtube.com/watch?v=_Avsm3BcnWk&t=455s).

The player jumped over the `BUMHALL` return bumper, entered `CIRCK`,
and collected the floating ring with a running jump over the shaft.
The original pickup awarded 1,000 points. The player landed in `LOCRICK`
and inserted the ring into the lower socket. `RINGKEY` activated and
started the rocking `DPLANK`. The separate ring fixture stopped at tick
15,310 with 13,100 points, 79% health, and three lives.

The continuing run jumped onto the low east end of `DPLANK` from the
higher `LOCRICK` ledge. It crossed to the west end, waited until it rose
past y −26.25, and jumped over the protective bars. At tick 16,232 the
original `CONKEY` pickup awarded another 1,000 points and started
`KEYRAISE`. The player held the flower key at 14,100 points, 67% health,
and all three lives. No undeliverable host calls were reported.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=WASHER \
scripts/verify_native_feedback.py build/rat-conch-recheck \
  --route scripts/fixtures/rat_conch.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2,ATEKEY,ATE,SPDOOR,DOORHI,SCORE,SPID,RINGER,RINGKEY,CONKEY,DPLANK,KEYRAISE' \
  --seconds 365 --close-on-stop
```

Private evidence: `build/rat-ring-recheck/` and `build/rat-back-o/`.

The player rode `KEYRAISE` and jumped over the east side of the
protective bars to reach the `SHOOT` passage. The original SHOOT lift
traveled from y −31.43 to y −4.43 and launched the player above its upper
floor. Max jumped clear, passed through `MRBOT`, and reached the west
shelf of `MRBUMP` at tick 17,499. The run then landed on original plates
`BUMP0`, `BUMP2`, `BUMP5`, and `BUMP8`, using their movement and flip
impulses to gain height, and reached `MRTOP` at tick 18,106 with 14,100
points, 47% health, and all three lives. Both standalone runs closed
without undeliverable host calls.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=WASHER \
scripts/verify_native_feedback.py build/rat-bumps-recheck \
  --route scripts/fixtures/rat_bumps.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2,ATEKEY,ATE,SPDOOR,DOORHI,SCORE,SPID,RINGER,RINGKEY,CONKEY,DPLANK,KEYRAISE,SHOOTER,BUMP*' \
  --seconds 410 --close-on-stop
```

Private evidence: `build/rat-shooter-recheck/` and `build/rat-bumps-recheck/`.

From `MRTOP`, the player returned to the upper `CIRCK` chamber and
restored full health with its three melons. The return jump crossed the
raised lip into `BUMHALL`. The player went around the horizontal bumper
and jumped into it from the east; its original impulse and the second
bumper lifted Max back up `SLIDE`. The player crossed the lower
`SPINDY` plinths in reverse and returned through `TOSPIND` to the floor
of `SPIRAL`. The repeat stopped at tick 19,959 with the flower key,
14,700 points, 33% health, and all three lives. No undeliverable host
calls were reported.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=WASHER \
scripts/verify_native_feedback.py build/rat-spiral-return-recheck \
  --route scripts/fixtures/rat_spiral_return.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2,ATEKEY,ATE,SPDOOR,DOORHI,SCORE,SPID,RINGER,RINGKEY,CONKEY,DPLANK,KEYRAISE,SHOOTER,BUMP*' \
  --seconds 480 --close-on-stop
```

Private evidence: `build/rat-spiral-return-recheck/`.

## Timed return to WELCOME

The normal route carried the conch key to the floor of `SPIRAL`, then
pressed the original ceiling switch. Max mounted the first ramp and
cleared the final roofed jump 7.22 seconds after the switch moved its
collision blocker. He landed on the broad balcony at +8.18 seconds,
collected its melon, then returned to `WELCOME` with the key. The isolated
repeat matched original tick 21,104 (413.69 stage seconds), with 14,900
points, 58% health, and all three lives. There were no undeliverable
host calls.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=WASHER \
scripts/verify_native_feedback.py build/rat-spiral-ascent-recheck \
  --route scripts/fixtures/rat_spiral_ascent.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2,ATEKEY,ATE,SPDOOR,DOORHI,SCORE,SPID,RINGER,RINGKEY,CONKEY,DPLANK,KEYRAISE,SHOOTER,BUMP*,SPBLOX' \
  --seconds 560 --close-on-stop
```

Private evidence: `build/rat-spiral-ascent-recheck/`.

## Conch socket, rotating flowers, and normal arena

From `WELCOME`, the player took the south fork. The original `CONCHE`
socket activated at tick 22,571 and raised both rings of six rotating
seats. The player jumped across the west balcony gaps and from its south
lip onto the first ring. He jumped backward between seats to go around
the north end of the wall and transferred to the east ring. He used
the same technique to reach the east balcony, then walked through the
original `LIL` door to `RBOSS` at tick 25,250 (491.48 stage seconds).
All three lives and full health remained, with 15,300 points. The
normal boss island was reached at tick 26,004. The verifier also
checks the actual normal-map boss award and result before accepting a
full run.

Private first-try route evidence: `build/rat-complete-direct-recheck/`.

## Full normal Rat Race finish

The input route started at `WELCOME`, completed both forks and all three
key sockets, crossed the rotating flowers, and mounted the original
`RBOSS` island. Max jumped toward the Boss Rat, landed on its back, and
kicked until the rat's health fell below zero at tick 27,033. The original
death action awarded 5,000 points at tick 27,103. Max waited beside the
hatch until the original script raised it, walked into its opening, and
fell through `RATEND`. At tick 28,810 (555.98 stage seconds), the game
set `exit_flag=1` and dispatched results state 4 with 20,300 points,
100% health, and all three lives. The trace verifier passed. The result
was `christ`, `level_mode=0`, `replay=0`, and `campaign_enabled=0`;
the direct normal start does not test the campaign unlock.

The private native executable was Mach-O arm64 on an Apple M2
(Mac14,2; macOS 27.2 build 26B123). The original U.S. disc and software
executable match the hashes in [Original game behavior](../../../GAME_BEHAVIOR.md).

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=WASHER \
scripts/verify_native_feedback.py build/rat-complete-recheck \
  --route scripts/fixtures/rat_complete.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --seconds 470 \
  --entity-ids='PLAYER,LEAF*,PDPUSH*,PULV2,PDBUTT2,ATEKEY,ATE,SPDOOR,DOORHI,SCORE,SPID,RINGER,RINGKEY,CONKEY,DPLANK,KEYRAISE,SHOOTER,BUMP*,SPBLOX,GOLD,CONCHE,BOSSRAT,HATCH'
```

Leave `--close-on-stop` off. The controller releases the keys in the
exit shaft so the original finish and save routines can run. For an
earned campaign recheck, replace the direct arguments with
`--resume-profile PATH --menu scripts/fixtures/menu_rat.keys`. The
verifier then also checks index `7 → 8` (Halls of Montezuma), the
Rat Race score and time, and Boss Start availability in the original
profile.

The independent rerun using the final controller released its keys at
tick 28,767, then reproduced the original finish at tick 28,810. The
route verifier passed and there were no undeliverable host calls.

Private evidence: `build/rat-complete-results-recheck/` (independent rerun)
and `build/rat-complete-leap-recheck/campaign.csv` (first full result).

## Original alternate arena and exit

A separate native `CHRISTX` rehearsal mounted the island using the north
wedge. Jumping toward the original Boss Rat let Max land on its back,
where repeated kicks defeated it at 35.34 stage seconds. Its original death
action awarded 5,000 points. Max remounted the island after the death
knockback and waited beside the hatch. The original hatch rose at 62.43
seconds, and Max dropped into `RATENDX`. At tick 3,571 (64.93 stage
seconds), the original results dispatcher recorded state 4 with
`exit_flag=1`. Full health and all three lives remained. There were no
undeliverable host calls. This boss-only rehearsal does not earn a campaign
unlock.

```sh
scripts/verify_native_feedback.py build/rat-boss-recheck \
  --route scripts/fixtures/rat_boss.py --guest-args='-wchrist.wpr christx' \
  --clock-step 8 --entity-ids='PLAYER,BOSSRAT,HATCH' --seconds 150 --close-on-stop
```

Private evidence: `build/rat-alt-leap-close-recheck/`. An earlier ground
attack rehearsal used a life and reached the same exit at tick 7,910
(`build/rat-alt-boss-i/`).
