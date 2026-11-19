# T2 triangular bumpers

Status: **PASS — normal-start BALL/BOPPER component to LILINK in ares;
complete T2 and N5 remain open.** Branch `codex/n64-t2-bumpers`, based on
`24fc5728` (PR #46), 19 November 2026. Uses ares 148 and the pinned toolchain.

## Behavior and compatibility

The converter exports 22 triangular bumpers in the selected T2 record,
including four under moving BOOJUMP frames. The optional `MR64BP01` bundle
contains event bindings, triangle vertices, authored velocity/factor response
and the activation threshold extracted from the audited executable. Missing
required data, malformed geometry, unknown paths and actor/bone attachments
fail explicitly. Static data participates in the save asset ID.

The player sphere tests the triangle's front side, face and edges, then changes
only velocity along its face normal. Incoming speed is relative to the moving
triangle centroid. Velocity mode targets the centroid's normal speed minus the
authored value; factor mode multiplies the nonpositive incoming relative speed.
An activation queues ENTER_ACTIONS and advances a serial in the existing event
counter. The sound adapter emits its authored cue at the player once per
activation. Reset/load and factory-lineage reset resynchronize the serial so
previous activations do not replay. SV05 layout is unchanged.

Source-study metadata: constructor `451214`, tick `451174`, collision `4513d8`,
triangle/sphere `453bd4`, projection `452e14`, centroid `4538d8`; typed threshold
address `4e32de`. The centroid is the mean of the triangle's vertices. Geometry
and defaults come from private inputs; no original-derived code enters Git.
All 22 authored texture-animation triggers remain **unimplemented**, recorded
in the manifest. Moving/factor behavior has synthetic checks; actual moving
BOOJUMP gameplay is still unverified.

## Native comparison

`build/n64/ref/t2-native-boppers-20261118-1` passes the native four-pad route
through LILINK: 7,300 ticks, 141.36 seconds, 1,500 points, three lives and health
0.62. The portable feedback route takes 120.999069 seconds with health 0.95,
1,500 points and three lives. These independently steered routes establish
progression order, not whole-route native trajectory or damage parity.

Four bounded comparisons initialize native position, velocity, yaw and pitch,
zero yaw rate and a fresh stroke clock, then replay actual native input and dt
against static BOPPER geometry. All 80 samples match within **0.000080 units**:

| Native ticks | Samples | Maximum position error |
| --- | ---: | ---: |
| 6,766–6,786 | 20 | 0.0000795961 |
| 6,880–6,900 | 20 | 0.0000763540 |
| 6,993–7,013 | 20 | 0.0000688546 |
| 7,107–7,127 | 20 | 0.0000686093 |

Report: `build/n64/diagnostics/t2-bumper-native-segments-20261119-1`.
The diagnostic's declared gate was 0.05 units; the table reports actual errors.
This does not restore the native world or prove moving-bumper behavior.
Reproduce after building the host:

```sh
python3 n64/tools/check_water_segments.py \
  build/n64/ref/t2-native-boppers-20261118-1 <assets> <fresh-output> \
  --movement --tolerance .05 --window pad1:6766:6786 \
  --window pad2:6880:6900 --window pad3:6993:7013 --window pad4:7107:7127
```

## Actual ROM

Final private run: `build/n64/level-runs/t2-bumpers-final-20261119-2`.
Reproduce with the private Python/Xcode SDK environment:

```sh
bash scripts/n64/bumpers.sh <fresh-label>
bash scripts/n64/native_swimming.sh <different-fresh-label> spikes_n64_boppers
```

- Normal T2 start through both WORKS buttons, BENDER, BEACH/platform, BALL and
  all four BOPPER pads to LILINK. All **6,123 player states** match host/ROM
  exactly at logged precision; no deaths, 1,500 points, three lives.
- **6,123 swimming rows**, **30,615 target rows**, 427 submerged BENDER rows
  and all four puzzle transitions pass their existing tolerances. **4,642 bumper
  rows** match within 0.000002. Four BALL/four BOPPER activations produce the
  expected eight BOUNCE.WAV cues in order, with zero effects rejection.
- Six **17,568–17,574-byte** host snapshots reset/load/rewrite identically.
  The actual ROM saves immediately after the first BOPPER activation at tick
  5,600, resets, loads and rewrites the **17,568-byte** state identically, then
  finishes the remaining pads. Old bounce cues do not replay after load.
  This uses the memory codec; the 14,336-byte Pak write ceiling remains open
  for T2 and is not bypassed by this component.
- All **21 retained framebuffers** were visually inspected, including water,
  dry BEACH/platform and the pad/spike/flight sequence. Texture-animation
  activation remains open; this is not a complete level render audit.
- Actual AI output: **3,428,864 stereo frames**, peak 16,132, RMS 1,410.9756,
  zero clipping/underruns; **61,440** coherent-read samples have zero mismatch.
  Native PCM identity, synchronized export and full T2 performance remain open.
- ROM **4,325,376 bytes**, SHA-256
  `6790b1313b276bbbdfafd45016866ad7718ece6fb5954cbc03e3301ba30d8048`.

The first static-only conversion rejected moving BOOJUMP ancestors; recognized
portable paths are now supported and unknown paths still fail. The first ROM
trial completed internally but its wrapper lacked the new postchecker; it is
retained as `t2-bumpers-20261119-1`. The fresh final run above passes end to end.

## Regressions and next requirement

58 tests pass in `build/n64/t2-bumpers-tests-20261119-3.log`. New synthetic
coverage checks one-sided face/edge response, tangent preservation, disabled
ancestors, ENTER actions, moving centroid velocity, factor response, malformed
configuration, atomic failure, reset and serial wrap. The first test run's
invalid one-line PATH fixture was corrected to the parser's multiline grammar.

Fresh Temple regression `build/n64/campaign/t2-bumpers-temple-20261119-1`
passes all 26,421 exact portable states, native event order, regeneration,
residency, music/effects and audio checks. The seven-ROM baseline
`build/n64/runs/t2-bumpers-baseline-20261119-1` passes fourteen-bundle/music/
effects deterministic conversion, N3 routes 5/5 and whole-recording host
segments 63/125. Legacy N4 walk averages 37.665 ms/worst 58.795 ms; this remains
a diagnostic limitation, not a new completed-frame performance claim.

The longer host route in `build/n64/diagnostics/t2-after-bumpers-20261119-1`
passes LILINK, MCEAST hammers and the HOEAST crusher, then stops at tick 7,381:
`did not collect the original SKEY`, ENDOR near (92.86, 12.72, 28.34), score
2,500. A replay with `MR64_EVENT_TRACE=1` confirms SKEY event 103 was actually
collected at tick 7,351; rotating-body feedback incorrectly still reports it
active. The first audit omitted `MR64_START_FIRST` and failed before play; the
corrected `pickup-audit-2.log` retains the collection row. Fix that telemetry
and implement the missing inventory-conditioned lock behavior next. This later
host diagnostic is not actual-ROM progression evidence. CONVOY/FUNNEL,
texture/action coverage, underwater re-entry fidelity, T2 Pak capacity and
all remaining campaign/bonus/UI/assembled-ROM/full-game gates stay open.
