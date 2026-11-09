# Aztec Circus: three original gongs under live native input

The normal `FLINGY` layout ran natively from its original `FIVEJUMP` start.
The private controller sent the same key events as the app, reading the
guest's trace after each update. Its selected timing hints come from the
user's `flingy.rec`; the original game was in live input mode (`replay=0`)
throughout. The stock recording itself stops in `BASHOOT2` before the
launcher switch is pressed.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING \
scripts/verify_native_feedback.py build/native/aztec-circus-gong \
  --route scripts/fixtures/aztec_circus_launcher.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 108 \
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
A second normal-layout run followed the same opening. It rolled the ball
back into the basket from the east and pressed the same switch at another
phase of the moving targets. This shot disabled the south blocker
(`SLINK` changed from active to inactive at tick 16,175, stage 259.16
seconds). A normal jump crossed the raised threshold; the next original
room was `BSHALL` at tick 17,123 (274.323212 stage seconds). A jump up the
next step and a turn through the passage reached `SQUIRTUP` at tick
17,465 (279.792206 stage seconds). The clean run stopped at tick 17,508
in that room with all three lives, 9,000 points and 16 treasures. The
guest called `ExitProcess(2)`, with no undeliverable calls.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING \
scripts/verify_native_feedback.py build/native/aztec-circus-two-gongs \
  --route scripts/fixtures/aztec_circus_south.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 240 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK'
```

Private evidence: `build/native/aztec-circus-two-gongs/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
A third run also reloaded the ball after the south shot, this time from
the west. The last shot disabled `ELINK` at tick 17,455 (279.63 stage
seconds), lifting the east barrier on the high catwalk. It then reached
`SQUIRTUP` at tick 18,788 with all three lives, 9,000 points and 16
treasures. The original guest again called `ExitProcess(2)` with no
undeliverable calls.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING \
scripts/verify_native_feedback.py build/native/aztec-circus-three-gongs \
  --route scripts/fixtures/aztec_circus_east.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 260 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK'
```

Private evidence: `build/native/aztec-circus-east-01/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
The follow-on run used the normal controls to fight the original elevator
guard. After one life was lost, the game resumed at the launcher
checkpoint with all three gates open and the guard's health still at
5.69 of its initial 12. Returning through the south hall and resuming
the fight defeated the guard with two lives remaining at tick 21,581
(355.30 stage seconds).

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING \
scripts/verify_native_feedback.py build/native/aztec-circus-guard \
  --route scripts/fixtures/aztec_circus_guard.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 265 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN'
```

Private evidence: `build/native/aztec-circus-glen-02/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
With the guard defeated, Max boarded the original elevator and crossed
from side to side three times as the overhead wedges rose. He reached
the high opening at player Y 9.047 and entered `ROLLERM` at tick 23,028
(379.328186 stage seconds). The clean run ended on the upper shelf at
tick 23,063, with two lives and 10,500 points.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP \
scripts/verify_native_feedback.py build/native/aztec-circus-lift \
  --route scripts/fixtures/aztec_circus_lift.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 270 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN'
```

Private evidence: `build/native/aztec-circus-glen-lift-01/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
The next run jumped onto the roller at Z 149.1, rode it to Z 131.65,
and jumped to the far shelf. It entered `BLADHALL` at tick 24,646
(405.217987 stage seconds) with two lives, 11,500 points and 17
treasures, then closed cleanly.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP,ROLLERM \
scripts/verify_native_feedback.py build/native/aztec-circus-roller \
  --route scripts/fixtures/aztec_circus_roller.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 270 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN'
```

Private evidence: `build/native/aztec-circus-roller-01/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
The next run crossed Blade Hall, landed on the three upper Thwack
stones, and dropped through the original shaft into `FINSLIDE`. It
reached `FANBOUNC` at tick 25,681 (421.768890 stage seconds), still with
two lives and 11,500 points.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP,ROLLERM \
scripts/verify_native_feedback.py build/native/aztec-circus-shaft \
  --route scripts/fixtures/aztec_circus_shaft.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 300 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN'
```

Private shaft evidence: `build/native/aztec-circus-fan-02/{run.log,keys.csv,campaign.csv,entities.csv}`.
The fan run jumped to the switch passage and pressed both original
switches. The resulting updraft lifted Max to the east doorway of
`BASHOOT2` at tick 26,849. He crossed the original catwalk and entered
`PADKEYHA` at tick 27,373 (448.826019 stage seconds), with two lives and
11,500 points. The native process closed cleanly.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP,ROLLERM \
scripts/verify_native_feedback.py build/native/aztec-circus-fan \
  --route scripts/fixtures/aztec_circus_fan.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 300 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN,FANZONE*,VZONE'
```

Private evidence: `build/native/aztec-circus-fan-04/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
A longer input run passed the rotating paddle, entered `LAVA` at tick
27,702 (454.087128 stage seconds), and jumped the first lava gap. It
crossed the narrow bridge and activated the original cage trigger at
tick 28,522, with two lives and no additional damage since the lift.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP,ROLLERM,PADKEYHA \
scripts/verify_native_feedback.py build/native/aztec-circus-west-passage \
  --route scripts/fixtures/aztec_circus_west_passage.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 325 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN,FANZONE*,VZONE,HIGLEN'
```

Private west passage evidence: `build/native/aztec-circus-westkey-01/{run.log,keys.csv,campaign.csv,entities.csv}`.
The key run returned through the original lava checkpoint after losing
one life. Ordinary jumps and kicks then drove Glen off the bridge. His
fall lowered the cage and his defeat awarded 2,500 points. Max jumped
into the lowered cage; the attached key disappeared at tick 30,911.
He finished the run at tick 30,936 with one life, 70% health, and
14,000 points.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP,ROLLERM,PADKEYHA,LAVA \
scripts/verify_native_feedback.py build/native/aztec-circus-west-key \
  --route scripts/fixtures/aztec_circus_west_key.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 340 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN,FANZONE*,VZONE,GCAGE,HIGLEN,LAGLEN'
```

Private evidence: `build/native/aztec-circus-westkey-06/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
The return run repeated the pickup, jumped the lava gap in reverse,
and crossed the paddle back to `BASHOOT2`. It verified that `NLINK`
was inactive and used the original north exit. The first return to
`BUFTRICK` was tick 32,277 (540.911804 stage seconds), with one life,
70% health and 14,000 points. The native process closed cleanly.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP,ROLLERM,PADKEYHA,LAVA \
scripts/verify_native_feedback.py build/native/aztec-circus-key-return \
  --route scripts/fixtures/aztec_circus_key_return.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 360 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN,FANZONE*,VZONE,GCAGE,HIGLEN,LAGLEN,NLINK'
```

Private evidence: `build/native/aztec-circus-keyreturn-01/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
The next run continued from the reopened exit, climbed five original
spiral steps, entered `BFLY` at tick 32,826 (554.080566 stage seconds),
and pressed the far butterfly switch. It still had one life, 70%
health and 14,000 points.

The same command with `--route scripts/fixtures/aztec_circus_spiral_return.py`
repeats this portion. Private evidence:
`build/native/aztec-circus-reverse-01/{run.log,keys.csv,campaign.csv,entities.csv}`.
A later run crossed the butterfly bridge in reverse, jumping from each
wing's middle strip to the next support. It entered `BIGSWING` at tick
33,443 (568.880432 stage seconds), rode the far rocker and roller, and
landed on the spinner at 583.94 seconds with one life and 70% health.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP,ROLLERM,PADKEYHA,LAVA \
scripts/verify_native_feedback.py build/native/aztec-circus-swing-return \
  --route scripts/fixtures/aztec_circus_swing_return.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 385 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,BFLIES,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN,FANZONE*,VZONE,GCAGE,HIGLEN,LAGLEN,NLINK'
```

Private evidence: `build/native/aztec-circus-reverse-04/{run.log,keys.csv,campaign.csv,entities.csv}`.
The Fling return crossed the last rocker while it was rising, jumped
through the upper opening onto the `DROPHALL` ramp, and returned to
`FLING`. The original floor jet lifted Max out of the pit. The arm
launched him to the long rope again, and he dropped onto the upper
platform. The key disabled `SWMASK` at tick 35,760 and slid open the
original gate. Max still had one life and 70% health.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP,ROLLERM,PADKEYHA,LAVA \
scripts/verify_native_feedback.py build/native/aztec-circus-fling-return \
  --route scripts/fixtures/aztec_circus_fling_return.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 395 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,BFLIES,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN,FANZONE*,VZONE,GCAGE,HIGLEN,LAGLEN,NLINK,SWMASK'
```

Private evidence: `build/native/aztec-circus-reverse-06/{run.log,keys.csv,campaign.csv,entities.csv}`.
The unmodified normal run continued into `SWINGHAL`. At stage 628.62,
the far-wall bumper sent Max back into the lower bounce pad.
He steered back onto the middle bumper at 630.13, then jumped west
from the high shelf into `TOCHICK`. In `HELP`, he pressed all three
original buttons, jumped across the raised blocks, and triggered
suction. He crossed from `GONE2` into `TOBOSS` at tick 37,524
(652.73 seconds) with 16,000 points, one life, and 70% health. This
run closed through the original message loop.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP,ROLLERM,PADKEYHA,LAVA \
scripts/verify_native_feedback.py build/native/aztec-circus-wind \
  --route scripts/fixtures/aztec_circus_wind.py \
  --guest-args='-wflingy.wpr flingy' --close-on-stop --clock-step 8 --seconds 425 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,BFLIES,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN,FANZONE*,VZONE,GCAGE,HIGLEN,LAGLEN,NLINK,SWMASK,ZHBUTT,UP'
```

Private evidence: `build/native/aztec-circus-swinghall-03/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
## Normal-layout finish

The full original-layout continuation collected two watermelons in
`TOBOSS`, jumped the raised threshold into `SHORT`, and entered
`KGROOM` at 670.20 stage seconds with one life and full health. Three
alternating button presses swept the original hammer across King
George. His health went from 10 to approximately 7.4, 2.2, and zero.
The original game awarded 5,000 points and opened the exit. Max
dropped through `ENDIT` at x −47.38, z 36.04. At tick 42,030
(731.662964 stage seconds), the game recorded `exit_flag=1`,
`state=4`, `replay=0`, and `level_mode=0`, with one life, 60%
health, and 21,000 points.

This is a direct start of the normal retail layout; it does not test
the Stage 5-to-6 profile handoff. The private normal run's archive
matched the extracted retail `flingy.wpr` byte for byte
(SHA-256 `ff5b27c4ac129efdffec42914509228f939fdb36c3bd9e5353c0c8678d9a916d`).
A second run using the committed entry point reproduced the same
three hits and finish tick, then closed through the original message loop.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING,SQUIRTUP,ROLLERM,PADKEYHA,LAVA,SWINGHAL,TOBOSS \
scripts/verify_native_feedback.py build/native/aztec-circus-normal-finish \
  --route scripts/fixtures/aztec_circus_finish.py \
  --guest-args='-wflingy.wpr flingy' --clock-step 8 --seconds 360 \
  --entity-ids='PLAYER,FBZONE*,BFZONE,BFLIES,TOSSBLOK,TOSSCART,WESTARG,WLINK,SHOTZONE,SOUTARG,SLINK,EASTARG,ELINK,SQGLEN,FANZONE*,VZONE,GCAGE,HIGLEN,LAGLEN,NLINK,SWMASK,ZHBUTT,UP,KINGG,KGHAM,KGBUT0S,KGBUT1S,KG0,KG1'
```

Private evidence: `build/native/aztec-circus-normal-finish-03/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.

## Stock boss layout

The separate stock `FLINGYX` layout ran from its original `KGROOMX` start.
The player went around the posts and jumped onto each switch from behind.
Four alternating original hammer strikes took King George's health from
10 to 7, 4, 1, and −2. The original arena kept his damage after one lost
life; two lives remained at the finish. The boss awarded 5,000 points,
opened the exit, and the `ENDIT` shaft set `exit_flag=1` and `state=4` at
tick 3,908 (70.430504 stage seconds). The guest then entered `BONUS1`.

```sh
scripts/verify_native_feedback.py build/native/aztec-circus-boss \
  --route scripts/fixtures/aztec_circus_boss.py \
  --guest-args='-wflingy.wpr flingyx' --clock-step 8 --seconds 44 \
  --entity-ids='PLAYER,KINGG,KGHAM,KGBUT0S,KGBUT1S'
```

Private evidence: `build/native/aztec-king-07/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
This is a direct start of the alternate layout; it does not establish a
normal-layout or campaign transition into the arena.

A safer follow-up jumped away from the smaller Georges while waiting for
the hammer window. The same four hits defeated the king and set the
original finish at tick 2,868 (54.798977 seconds) with all three lives
and 20% health.

```sh
scripts/verify_native_feedback.py build/native/aztec-king-safe \
  --route scripts/fixtures/aztec_circus_boss_safe.py \
  --guest-args='-wflingy.wpr flingyx' --clock-step 8 --seconds 65 \
  --entity-ids='PLAYER,KINGG,KGHAM,KGBUT0S,KGBUT1S,KG0,KG1'
```

Private evidence: `build/native/aztec-king-safe-01/{report.json,run.log,keys.csv,campaign.csv,entities.csv}`.
