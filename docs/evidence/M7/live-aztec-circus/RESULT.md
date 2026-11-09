# Aztec Circus: original west gong under live native input

The normal `FLINGY` layout ran natively from its original `FIVEJUMP` start.
The private controller sent the same key events as the app, reading the
guest's trace after each update. Its selected timing hints come from the
user's `flingy.rec`; the original game was in live input mode (`replay=0`)
throughout. The stock recording itself stops in `BASHOOT2` before the
launcher switch is pressed.

```sh
MONTE_FEEDBACK_CLOSE_ON_STOP=1 \
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING \
scripts/verify_native_feedback.py build/native/aztec-circus-gong \
  --route scripts/fixtures/aztec_circus_launcher.py \
  --guest-args='-wflingy.wpr flingy' --clock-step 8 --seconds 108 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,BFLIES,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,WESTUFF'
```

The reference run completed at tick 14,507 with all three lives, 9,000
points and 16 treasures. The game opened all four timed pads, carried Max
in the moving basket and on both horizontal ropes, crossed the arm swings
and butterfly wings, and reached `BASHOOT2` at 218.61 stage seconds.
Ordinary movement rolled the original ball into the basket at approximately
`(32.86, -6.96, 108.18)`. The original switch fired it, and the collision
at 232.467758 seconds disabled `WLINK`. The west blocker then rose from
Y 3.729878 to 7.729877. The guest called `ExitProcess(2)` when the headless
run ended, with no undeliverable calls.

Private evidence: `build/native/aztec-circus-17/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
This run stops at the gong. It does not establish the west key, King George,
or the normal stage finish.
