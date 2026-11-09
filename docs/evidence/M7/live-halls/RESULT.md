# Native normal Halls of Montezuma opening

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
