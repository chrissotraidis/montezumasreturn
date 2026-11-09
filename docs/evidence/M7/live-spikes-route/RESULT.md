# Spikes 'n' Skulls: original route verification

The normal retail V1.29W stage, `T2`, ran natively on ARM64 macOS
from the original `INCOME` start. The private diagnostic supplied the
original directional and attack keys based on read-only telemetry. It
used the pinned, unmodified game data and no replay or state injection.

Max landed in `FOYA`, punched the 12-health `SKG_ENTER` guard, and
earned 1,500 points. The death released `FOYAMASK`, allowing him to
cross the actual door into `WORKS`. He stepped off the south side
of the ledge, dove to the lower `NBUTT`, and rose with the pool from
y 3.72 to 19.72. Near the top he swam north into the alcove and
approached the center of the upper button from the surface. The
original `WORKSMASK` and `EXITUP` turned off and `EXITDOWN` turned on.
Max reached the upper button at tick 3,038 with 1,500 points,
65% health, and all three lives.

```sh
scripts/verify_native_feedback.py build/native/spikes-opening \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 110 --close-on-stop \
  --entity-ids='PLAYER,SKG_ENTER,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR' \
  --route scripts/fixtures/spikes_opening.py
```

Private evidence: `build/native/spikes-opening-07/{keys.csv,campaign.csv,entities.csv,report.json}`.
This direct start verifies the opening mechanics; it does not earn a
campaign unlock.

From the upper button, Max dives through the alcove rim, swims down
the south side of the shaft to avoid the entrance ledge, then passes
under the ledge through the newly opened `WORKS` portal. He follows
the `BENDER` dogleg east and rises through its upper portal into
`BEACH`. At tick 4,326 he surfaced with a full air meter, 1,500
points, 65% health, and three lives.

```sh
scripts/verify_native_feedback.py build/native/spikes-beach \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 110 --close-on-stop \
  --entity-ids='PLAYER,SKG_ENTER,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR' \
  --route scripts/fixtures/spikes_beach.py
```

Max swam east to the dry shore and followed the long ramp to the upper
west deck. He jumped onto the moving platform, rode south, and jumped
to the original `BALL` shelf. The next room requires four actual
bounces over the spike floor; each pad sent Max upward before he steered
to the next one. He reached `LILINK` at tick 7,326 with all three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH \
scripts/verify_native_feedback.py build/native/spikes-boppers \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 100 --close-on-stop \
  --entity-ids='PLAYER,SKG_ENTER,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR' \
  --route scripts/fixtures/spikes_boppers.py
```

From `LILINK`, Max collected fruit, passed the two swinging hammers in
`MCEAST`, jumped the crusher plate in `HOEAST`, and entered the upper
east balcony of `ENDOR`. The `SKEY` pickup disappeared when Max
approached `(92.84, 13.22, 28.27)`. At tick 8,580 he was on the
balcony with 2,500 points, one treasure, full health, and three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR \
scripts/verify_native_feedback.py build/native/spikes-key \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 125 --close-on-stop \
  --entity-ids='PLAYER,SKG_ENTER,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0' \
  --route scripts/fixtures/spikes_key.py
```

Max brought the key back through the crusher and both hammers, jumped
the lip up to `LILINK`, and crossed all four spike pads in reverse.
He reboarded the beach platform from the `BALL` shelf and rode it
north to `MZENTER`. The original `SKINKEY` changed from inactive to
active at tick 11,069, with 2,500 points, one treasure, 94% health,
and three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR \
scripts/verify_native_feedback.py build/native/spikes-maze-lock \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 150 --close-on-stop \
  --entity-ids='PLAYER,SKG_ENTER,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,SKIN*' \
  --route scripts/fixtures/spikes_return.py
```

The maze route lets the original door rise, runs below the first
bouncing skull, jumps over the second, and takes `MZRIGHT → MZT →
MZEXIT → MAZER`. A jump clears the stationary skull in `MZT`. Inside
`MAZER`, the route keeps to the west ledge, then hops onto the north
ramp at tick 12,720 with 93% health and all three lives. The ramp leads
to the solid keyholes; the original hidden keys are needed to raise
those barriers before taking the brass ring.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR,MZENTER \
scripts/verify_native_feedback.py build/native/spikes-maze \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 135 --close-on-stop \
  --entity-ids='PLAYER,SKG_ENTER,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,SKIN*,RING,KEY1,KEY2' \
  --route scripts/fixtures/spikes_maze.py
```

The lower route branches west after bringing `SKEY` back through the
hammers. Max goes through `ELBOW`, drops through the floor opening
into `FUNNEL`, and stays clear of the center bumper to descend. He
follows the west wall around the bottom and takes the east passage
into `SKALLEY`. Four jumps across its gaps reach the south turn into
`DUH`. The run reached `DUH` at tick 10,218 with 4,000 points, four
treasures, full health, and three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR \
scripts/verify_native_feedback.py build/native/spikes-lower \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 155 --close-on-stop \
  --entity-ids='PLAYER,SKG*,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,HDBAR,HDBUT,FUNZONE' \
  --route scripts/fixtures/spikes_lower.py
```

Max walked down `DUH` and swam under the low `DIVER` roof, then
turned south into `CROSS`. He surfaced inside `WELL`, jumped up the
west step, and collected the original `HDKEY1` from the raised shelf.
The return dive followed the same rooms back to the east bank and
climbed into dry `DUH`. At tick 11,910 the run had 5,000 points,
six treasures, full health, and three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR,WELL \
scripts/verify_native_feedback.py build/native/spikes-well \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 175 --close-on-stop \
  --entity-ids='PLAYER,SKG*,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,HDBAR,HDBUT,FUNZONE,DUHAMM' \
  --route scripts/fixtures/spikes_well.py
```

The south route jumps the `DUH` hammer plate and takes the original
`SKALLEY2` passage. A short wait on the entrance ledge aligns the
three spikes so Max can jump the four gaps without being knocked
into the pit. The run entered `BOOJUMP` at tick 12,848 with 6,000
points, seven treasures, full health, and all three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR,WELL \
scripts/verify_native_feedback.py build/native/spikes-south \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 210 --close-on-stop \
  --entity-ids='PLAYER,SKG*,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,HDBAR,HDBUT,FUNZONE,DUHAMM' \
  --route scripts/fixtures/spikes_south.py
```

Max jumped from the south shelf onto the first rotating pad in
`BOOJUMP`. In this phase the second pad launches toward the entrance,
so he ran to the first pad's north edge and jumped past the second.
He crossed the original north portal into `HDKEE` at tick 13,314
with 8,000 points, nine treasures, full health, and three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR,WELL \
scripts/verify_native_feedback.py build/native/spikes-boojump \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 180 --close-on-stop \
  --entity-ids='PLAYER,SKG*,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,HDBAR,HDBUT,FUNZONE,DUHAMM' \
  --route scripts/fixtures/spikes_boojump.py
```

The four south stair jumps reached `HDBUT`. Its touch sensor moved
the original `HDBAR` objects at tick 13,686. The button wall ends this
branch; the bars open the separate north approach to the key. Max
returned down the stairs, crossed the rotating room in reverse, and
timed the four south gap jumps again. He reached the east ledge of
`SKALLEY2` at tick 14,762 with 8,500 points, ten treasures, full
health, and three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR,WELL,SKALLEY2 \
scripts/verify_native_feedback.py build/native/spikes-guard-return \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 195 --close-on-stop \
  --entity-ids='PLAYER,SKG*,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,HDBAR,HDBUT,FUNZONE,DUHAMM' \
  --route scripts/fixtures/spikes_guard_return.py
```

The original disc also contains `T2X`, an alternate start at the
skull arena. A separate input-only run defeated `SKB0`, `SKB1`, and
`SKB2`, observed their original door rise by 1.7 units, then jumped
through the raised doorway and walked along the chute to its drop.
At tick 2,890 the original `T2DOWNX` trigger set `exit_flag=1` and
`state=4`. This isolates the final fight and exit from the earlier
stage route.

```sh
scripts/verify_native_feedback.py build/native/spikes-boss \
  --guest-args='-wt2.wpr t2x' --clock-step 8 --seconds 65 \
  --entity-ids='PLAYER,SKB*,WAKEZONE,SKDEND,SKFELLA*,SKCOUNT' \
  --route scripts/fixtures/spikes_boss.py
```

The north route returns through `DUH` and jumps the four original
`SKALLEY` gaps westward. The bars are open when Max reenters
`HDKEE` from `FUNNEL`. He defeats the 12-health `SKG_GUARD`,
jumps to collect the second `HDKEY1`, and rides the center bumper
in `FUNNEL` back up into `ELBOW`. At tick 17,424 he reached the
upper `MCEAST` corridor carrying both keys, with 10,000 points,
ten treasures, 20% health, and three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR,WELL,SKALLEY2,SKALLEY,HDKEE \
scripts/verify_native_feedback.py build/native/spikes-guard-key \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 225 --close-on-stop \
  --entity-ids='PLAYER,SKG*,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,HDBAR,HDBUT,FUNZONE,DUHAMM' \
  --route scripts/fixtures/spikes_guard_key.py
```

The same stock-start route then crossed the four BOPPER pads in
reverse again and entered the maze with `SKEY`. Max used both
hidden keys on the west pedestals in `MAZER`: the first rose from
y 15.90 to 17.90 and the second from y 16.42 to 17.90. He jumped
through the cleared passage and took the original `RING` at tick
20,048. The trace shows the pickup became inactive. He had 10,000
points, ten treasures, 8% health, and three lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR,WELL,SKALLEY2,SKALLEY,HDKEE,MZENTER \
scripts/verify_native_feedback.py build/native/spikes-ring \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 250 --close-on-stop \
  --entity-ids='PLAYER,SKG*,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,HDBAR,HDBUT,FUNZONE,DUHAMM,SKIN*,RING,KEY1,KEY2' \
  --route scripts/fixtures/spikes_ring.py
```

On the way back, Max crossed the moving skull in `MZEXIT` and
jumped the stationary skull in `MZT`. Another skull took one life
in `MZRIGHT`; the original game respawned Max at the upper
`BEACH` ledge. The fixture took over from that position using the
same directional keys, crossed the beach platform and BOPPER pads,
and followed `ELBOW → MCWEST → HOWEST` through the west hammers
and crusher. Max took `WATKEY` from Endor's west balcony and
returned to `ELBOW` at tick 24,042 with 12,000 points, twelve
treasures, 95% health, and two lives.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR,WELL,SKALLEY2,SKALLEY,HDKEE,MZENTER,MZEXIT,MCWEST,HOWEST \
scripts/verify_native_feedback.py build/native/spikes-water-key \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 275 --close-on-stop \
  --entity-ids='PLAYER,SKG*,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,HDBAR,HDBUT,FUNZONE,DUHAMM,SKIN*,RING,KEY1,KEY2' \
  --route scripts/fixtures/spikes_water_key.py
```

The stock input continuation took `DIVER → UP → GASP → TANK`.
The small GASP shaft had no breathable pocket on this route. Max
surfaced in the larger TANK pool, refilled his air, and dove into
the wheel's original key socket. The wheel moved left by 3.5 units
and cleared the passage. Max swam through `UPTO`, walked up the
east side ramp in lower Endor, and jumped from the north terrace
onto the floating approach. The original brass ring started the
platform and set the checkpoint. Max jumped to the bull's
horizontal handle, held it until the door was fully open, then
ran through the doorway before it could close.

From `SLIDE`, Max took a running jump through the opening in the
rotating ESCAPE wheel. Steering toward the center and jumping as
the opening swept below him kept him aboard for the 35-unit rise.
He jumped to the high shelf, followed its ramp, and jumped through
the raised east portal into `LEAVE`. The fruit brought him to full
health before `CONVOY`, with 16,500 points, twenty treasures and
two lives.

Private evidence: `build/native/spikes-opening-54/{keys.csv,campaign.csv,entities.csv}`.
This diagnostic repeated earlier original keyboard input from the
normal stock start, then took further original key input from
read-only telemetry. It verifies the lower Endor and ESCAPE
mechanics without an original replay, save edit or state injection.

The normal stage completed in `build/native/spikes-opening-56/`.
Max jumped onto a plate as it approached the west shelf, rode it
east above the final rail, and jumped into the original `SWITCHD`
shaft. He triggered the boss room and defeated the original
five-health `SKB1`, `SKB2`, and `SKB0`. The death counter raised
`SKDEND` by 1.7 units. Max lost a life while waiting for the door
and respawned at the original SwitchD checkpoint; the door remained
open. He returned to the arena, jumped through the doorway and
fell through `T2DOWN`.

At original tick 39,328, the normal `t2` finish set `state=4`
and `exit_flag=1` with `replay=0`, one life, 16,500 points, twenty
treasures, and the checkpoint flag set. The run repeated ordinary
keyboard events from the stock opening through the west conveyor
shelf, then used live keyboard input based on read-only telemetry
to cross the conveyor and finish. The direct start did not unlock
a campaign map entry.

The full feedback controller is `scripts/fixtures/spikes_complete.py`.
It includes the earlier route segments and checks the original
exit, boss health, and door movement in the trace. To run it from
the stock opening:

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,MCEAST,ENDOR,WELL,SKALLEY2,SKALLEY,HDKEE,MZENTER,MZEXIT,MCWEST,HOWEST,CONVOY \
scripts/verify_native_feedback.py build/native/spikes-complete \
  --guest-args='-wt2.wpr t2' --clock-step 8 --seconds 650 \
  --entity-ids='PLAYER,SKG*,FOYAMASK,FAQ,WORKS*,WORK2FOYA,EXITUP,EXITDOWN,NBUTT,BUTTON1,WATWORKS,TSENSOR,MASHER0,HDBAR,HDBUT,FUNZONE,DUHAMM,SKIN*,RING,KEY1,KEY2,APPROACH,BULLRING,BULLMASK,BULLDOOR,ENDBLOCK,DINGDONG,WATWHEEL,WHFILL,HAMSTER,WHEEL,SKB*,BOSSSAVE,WAKEZONE,SKDEND,SKFELLA*,SKCOUNT' \
  --route scripts/fixtures/spikes_complete.py
```
