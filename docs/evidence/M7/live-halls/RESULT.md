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
