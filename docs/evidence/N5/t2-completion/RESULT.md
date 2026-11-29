# Normal T2 completion and elapsed-time rendering

Status: **PASS — normal-start full T2 component and authored exit in ares,
full-level AV/performance, current Temple regression and live menu samples.**
The assembled full-game N5 goal remains open.
Based on `e8c5f75`, branch `codex/n64-t2-completion`, 19 November 2026.

## Scope and implementation

The complete ordinary fixture continues beyond its fall into T2DOWN until the
source-authored exit actually fires. It retains the existing earned maze death,
all key/ring/water-wheel/rope/conveyor steps, skull combat, boss respawn,
factory products, exit counter and finish. An actual restart/load after the
first placed skull death verifies mixed living/dead boss state and pending
production before continuing to the exit. No player pose/outcome is injected.

The first performance attempt exposed a rendering error: drawing every second
logic tick is too slow for T2's recorded 24/32 ms updates. The 34,051-input tape
contains 15,507 steps at 24 ms and 6,005 at 32 ms; its every-other-tick upper
bound is only 22.1718 fps. After 22,000 ticks the old run reports 11,005 frames
in 521.539022 s (21.1010 fps). It was stopped deliberately; retain
`build/n64/level-runs/t2-complete-av-20261119-2/cadence-diagnostic.json` and
its partial log. AV run 1 retains an initial missing-profiler-link build failure.

Rendering now accumulates elapsed input time and schedules one fresh-state
frame per 32 ms, matching the established 16 ms live loop's nominal cadence.
Occasional longer ticks retain draw debt for subsequent fresh states; no
multiple copies are rendered as a substitute for new states. Inspection draws
still account for elapsed time. Physics, input samples and actor/path clocks
are unchanged. The same helper drives replay and live rendering. A synthetic
regression covers 16/24/32 ms, mixed and long steps, plus invalid/paused dt.

Direct-level HUDs use LEVEL COMPLETE/RESTART LEVEL/PLAY LEVEL AGAIN. Temple
keeps its previous wording. The first T2 live control run passes behavior but
retains a missed RESTART TEMPLE label. The final live run fixes and verifies
that line. This last change affects only a paused/live text pointer, a branch
not exercised by the AV replays; AV numbers below retain that explicit scope.

T2/T1/T2X assets and SV05 encoding are unchanged from the CONVOY milestone:
IDs **`78d03c25`**, **`ddb9f046`**, **`6fd90909`**. Game data, recordings,
ROMs, traces and captures remain private/ignored. The source image and audited
extraction are unchanged; no original-derived engine code was copied.

## Actual full T2 component

Final private component:
`build/n64/level-runs/t2-complete-cadence-20261119-2`.

- **34,052 exact host/ROM player states**, angular/vitals and attachment data.
- **204,312 target rows**, **238,364 inventory counts**, all earned keys,
  appearances, rope actions and **14,820 conveyor transform rows** match.
- **18,924 lifecycle rows** match within 0.000002, including all fourteen
  distinct produced slots; **14 produced, zero rejected** in host and ROM.
- **29 skull health observations** cover all **26 host health changes**;
  tolerance 0.000051 reflects four-decimal host and six-decimal ROM telemetry.
  Repeated initial observations are checked against the host's per-tick state.
- Placed skull deaths: SKB1 tick **31,888**, SKB0 **32,564**, SKB2 **32,612**.
  The first death triggers an actual **17,666-byte** ROM snapshot, restart,
  load and byte-identical rewrite, with **two alive/one dead**. Earlier
  appearance, attached-rope and moving-platform ROM restores still pass.
- Six host restores: 1,450; 10,400; 26,850 (attached); 30,600 (moving plate);
  31,600 (arena); **31,900 (mixed living/dead skulls)**. Every body and actor
  draw transform and the serialized state survive the restart/load checks.
- Final **T2DOWN state 4**, position
  `(167.179596, -34.117920, 76.623260)`, **18,500 points**, **22 treasures**,
  **one life/two deaths**, health **0.0227**, stage **767.739258 s**.
- **162 actual captures verified**: 117 match previously inspected CONVOY
  images; all 45 new images were inspected across four contact sheets. The
  cadence-corrected run's entire PNG-content multiset matches those inspected
  images exactly, although frame numbers change. Audits:
  `build/n64/inventory/t2-complete-captures-20261119-1.json` and
  `t2-complete-cadence-image-parity-20261119-1.json` in that directory.
  Seven factory inspection views show produced skulls against black because
  their test-only cameras sit outside the room geometry; those are not
  ordinary player views and do not alter the simulated player/seen rooms.
- Actual audio: **21,789,184 frames**, peak **17,215**, RMS **1,482.3124**,
  no clipping/underruns; **184,320** cache samples audited, zero mismatch.
- Component ROM **4,489,216 bytes**, SHA-256
  `8463da157f62b75a0597624d4bbb9e6038b120f48916807ee34189c801b104ea`.

Run `t2-complete-20261119-1` already reaches the actual exit and matches every
player/lifecycle row. Its first checker incorrectly treats repeated initial
health observations as changes and ignores the host's lower print precision.
The corrected checker requires every host change and validates every actual
observation against the host's per-tick state. Its unchanged log passes in
`t2-final-checker-2.json`; the old failed reports are retained. The fresh
cadence-corrected run passes the complete public workflow without repair.

## Full-level performance and AV

`build/n64/level-runs/t2-complete-av-20261119-3` replays the same normal-start
tape without inspection cameras or progress restores, buffering state telemetry
until timing stops. It still matches all **34,052 player states exactly**.

| Measurement | Actual result |
| --- | --- |
| Submitted/completed frames | **24,002 / 24,002** |
| Elapsed / completed fps | **785.808552 s / 30.5443354 fps** |
| Recorder-inclusive footprint | **5,531,648 / 8,388,608 bytes** |
| Static end / reserved stack | 585,320 / 65,536 bytes |
| Player work average/worst | 5.331 / 45.644 ms |
| Draw submission average/worst | 7.714 / 71.063 ms |
| Completion fence average/worst | 0.598 / 6.355 ms |
| Actual audio | **25,222,144 frames**, peak 16,501, RMS 1,529.1485 |
| Clipping / underruns | **0 / 0** |
| Cache audit | **30,720 samples, zero mismatches** |

All four actual opening/enemy/skull-boss/exit AV images were inspected. Each
window also retains 64,000 stereo AI frames at 31,995 Hz. All submitted frames
complete; exactly four retained-image waits are recorded. Residency passes.
The 30 fps average does not hide local hitches or the roughly 18 s final
backlog relative to recorded stage time. Busy-register timing remains invalid
in ares; sampled RSP/RDP status is reported at its existing 1 ms resolution.
This is emulator evidence, not a physical-hardware claim.

AV ROM **4,472,832 bytes**, SHA-256
`b1bfdf6b432feac6287b74d69f16785359ef525302e6ccc368e36acbdd607350`.

## Native reference and limits

Fresh native `build/n64/ref/t2-native-complete-20261119-2` observes the actual
T2DOWN exit at tick **34,686**, state 4/exit flag 1, **17,500 points**,
**21 treasures**, **one life**, health **0.906469285**, stage **786.302734 s**.
Both native and portable runs lose two hats, but combat order/trajectories,
collected factory treasure, end score, health and timing differ. Earlier
bounded movement/path proofs remain separate; this is not whole-scene native
trajectory or score parity.

The original engine stops requesting gameplay feedback on completion. A new
explicit `--accept-level-exit t2` mode verifies the final native trace after
clean guest shutdown and records `terminal-exit.json`, with sequence zero and
`controller_returned_stop=false`. It does not fabricate a STOP packet or alter
the game. Without that flag, existing controller-stop behavior is unchanged.
The earlier `t2-native-full-conveyor-20261119-1` wrapper failure is preserved;
its raw authored exit was already present. The fresh run's **34,686 campaign
rows match that reference in every field except wall-clock elapsed_ms**:
`build/n64/inventory/t2-native-terminal-reproduction-20261119-1.json`.

## Temple, live controls and regression scope

Current cadence Temple run
`build/n64/campaign/t1-t2-cadence-av-20261119-1` passes **26,529 exact states**,
native event order, regeneration, residency, animation, music and effect order.
All **13,483 submitted frames complete**, at **30.5160289 fps**, footprint
**5,666,816 bytes**. All four AV images were inspected. Audio passes
**14,212,608 frames**, peak 21,179, RMS 1,698.9255, no clipping/underruns;
30,720 cache samples audited with zero mismatch.

`t1-t2-cadence-controls-20261119-1` under the campaign directory passes all
four controller/Pak/media ROMs. All nineteen images are byte-identical to the
inspected preceding proof: `build/n64/inventory/t1-t2-cadence-controls-images-20261119-1.json`.
The actual T2 generic pause/resume/restart path passes in
`build/n64/level-runs/t2-complete-controls-final-20261119-2`; all five images
were inspected, including the corrected RESTART LEVEL line. Audio passes
439,808 frames, peak 13,935, RMS 693.6388, no clipping/underruns and 30,720
cache samples with zero mismatch. The same build emits private interactive
`t2-play.z64` (4,505,600 bytes); the synthetic control proof covers the shared
live loop's opening/menu/restart path, not a human full-level playthrough.

Fresh current-HUD/pre-cadence earned Pak reader
`build/n64/campaign/t1-t2-ui-pak-reader-20261119-1` passes 2,529 exact states;
all four images match the inspected preceding reader. Its unchanged Pak,
audio and reuse audit are in
`build/n64/inventory/t1-t2-ui-pak-reader-20261119-1.json`. Snapshot/Pak/asset
code is unchanged; new cadence/menu Pak tests and full Temple AV cover the
render-only change. The preceding seven-ROM baseline/N3 5/5 is reused because
those standalone walk/replay sources and core gameplay are unchanged. The
whole-recording host remains 63/125, a diagnostic rather than full native parity.

**79 tests pass**, including synthetic printed-health/repeated-observation
regression, eleven full-level checker faults, elapsed render cadence, and
native terminal-exit rejection controls. Final log:
`build/n64/diagnostics/t2-complete-suite-final-20261119-3.log`.

## Reproduce and continue

```sh
bash scripts/n64/t2.sh <fresh-component-label>
bash scripts/n64/t2_av.sh <component-label> <fresh-av-label>
bash scripts/n64/t2_controls.sh <component-label> <fresh-controls-label>
bash scripts/n64/native_t2.sh <fresh-native-label>
bash scripts/n64/temple.sh <fresh-temple-label> n4_av_pipeline
```

T2 Pak capacity remains open: 17,666-byte dense snapshots exceed the preserved
14,336-byte two-copy payload cap. An inventory finds 745 unused path slots,
with 5,960 bytes of zero float state; this is a compression opportunity, not an
implemented save format. Address that earned-save/reboot gate next while
preserving legacy Temple compatibility. Other conveyor variants, FUNNEL radial
force, texture triggers, inventory UI/other fades, moving bumper activation,
surface mappings, fuller native contact/fluid/rope/AI behavior, the remaining
campaign/alternate/bonus records, assembled ROM/progression/ending, secondary
emulators and physical hardware retain their own open N5 gates.

### Localizing the two extra gems in the recovery-enabled cartridge

The two assembled ares runs used identical Spikes controller recordings. They entered SKBROOM with 16,500 points and 20 treasures. The earlier build collected one 1,000-point factory gem there and finished with 17,500 points. The recovery-enabled build collected three and finished with 19,500. Its cartridge played MAGIC-3.WAV at inputs 46,764, 47,012 and 47,170. Each cue matched its own host pickup event, bound sample and pitch. A cold continuation from ENDOR reproduced the same three pickups and final score.

The private retail SKBROOM room script gives the SKGEMS factory product a half-unit radius, 1,000 points, treasure status and that same sound. The normal-entry native Mac reference took a different route. It earned its last treasure in SLIDE, then crossed SKBROOM without gaining points. Both the native run and the earlier cartridge finished with 17,500 points and 21 treasures, but they collected different items. These observations verify the award and sound when the portable player reaches a gem. Native trajectory and pickup-contact fidelity remain open.
