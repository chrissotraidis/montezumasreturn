# T2 surface buoyancy and dry BEACH entry

Status: **PASS — normal-start swimming/BEACH/platform component to BALL in ares;
complete T2 and N5 remain open.** Branch `codex/n64-t2-surface`, based on
`8b1025e` (PR #45), 18 November 2026. This supersedes the earlier component's
neutral-surface approximation and BEACH-shallows blocker.

## Behavior and compatibility

Normal water now applies its separate underwater, surface and buoyancy bands.
Deep water cancels room gravity and adds drag; the surface band retains gravity
and drag; its lower portion adds a restoring force toward the upper buoyancy
boundary. Authored USE_UNDERWATER, USE_SURFACE, USE_BOYANCY and player activators
are respected. Forces accumulate when authored volumes overlap. T2 uses upright
boxes; unsupported tilted/reflected/attached frames still fail conversion.

Surface impulses preserve downward velocity instead of applying the dry jump's
moving-ground correction. Surface jumps require a fresh press; underwater
strokes repeat while held. The shared jump timer carries into dry movement,
retaining the existing held-jump float. Ordinary/strong surface impulses remain
distinct. The route fixture steers toward the shallows by feedback instead of
requiring a favorable jump phase. Factoring the existing dry-ramp generator
does not alter the original native fixture's command sequence.

The private `MR64SW02` bundle adds two force parameters to SW01's eleven fields.
The converter extracts the surface band, drag coefficient, restoring gain and
upper buoyancy offset from the audited executable; they are no longer fitted
medium parameters. Only breath duration retains the measured-fit label.
The manifest records typed addresses and the source hash. The class registry
uses a 32-byte inline name followed by its constructor pointer: normal-water
construction is `44880c`/`4484a4`, its force handler `4480e4`, and the submerged
passage callback `4479e8`. The preceding record's pointer is not that class's
constructor. These are source-study metadata, not included original code.
SW01 remains readable
with its legacy medium path. Dry assets/snapshots retain their layouts; SW02
and water event flags participate in the asset ID. Source studies stay ignored;
no decompiler output was copied into the engine.

## Native evidence at the affected scope

The independent coast/pulse reference is
`build/n64/ref/t2-native-surface-probe-20261118-1`. The held reference is
`build/n64/ref/t2-native-held-surface-probe-20261118-1`. Each reaches BEACH
through ordinary input before the probe. `check_water_segments.py` initializes
the host with native position, velocity, yaw and pitch, zero yaw rate and a fresh
stroke clock, then replays the actual coast/jump keys and dt. These are bounded
static-water component comparisons, not a restored native world/campaign.

| Window | Samples | Maximum position error |
| --- | ---: | ---: |
| Passive surface coast, ticks 4,299–4,393 | 94 | 0.000079361 |
| Surface jump pulse and return, ticks 4,395–4,522 | 127 | 0.000596841 |
| Held jump through surface/air, ticks 4,395–4,455 | 60 | 0.000900593 |

All pass the declared **0.001-unit** gate. Host position output retains four
decimals. Reports and per-window recordings remain in
`build/n64/diagnostics/t2-water-segments-20261118-4` and
`t2-water-held-segments-20261118-2`.

The longer 120-sample held window **fails**, reaching 3.755712 units error
once it re-enters underwater movement. That result remains in
`t2-water-held-segments-20261118-1`; underwater orientation/contact/transition
fidelity is still open. It is not relabelled as a passing surface window.
Earlier pulse comparison before preserving downward velocity also failed
(0.741577 units); the corrected bounded pulse passes above.

Reproduce the bounded checks after building the host simulator, using the
final run's assets:

```sh
python3 n64/tools/check_water_segments.py \
  build/n64/ref/t2-native-surface-probe-20261118-1 <assets> <fresh-output> \
  --window coast:4299:4393 --window pulse:4395:4522
python3 n64/tools/check_water_segments.py \
  build/n64/ref/t2-native-held-surface-probe-20261118-1 <assets> <fresh-output> \
  --window held_surface_air:4395:4455
```

## Actual ROM and normal route

Private final run: `build/n64/level-runs/t2-surface-ball-20261118-2`.

```sh
MR64_SNAPSHOT_TICKS=1450,3000,3500,4300,4800,5200 \
bash scripts/n64/swimming.sh <fresh-label> fixtures.spikes_n64_ball BALL
```

- Normal T2 start → guard/WORKS buttons → submerged BENDER → dry BEACH → upper
  deck → moving platform → BALL. The fixture checks dry entry and the actual
  platform landing. It finishes after **5,206 controller ticks**, 1,500 points,
  three lives and no deaths.
- All **5,207 player states** match the ROM exactly at logged precision. All
  **5,207 swimming rows** match within 0.000002, and **26,035 target rows** match
  enabled states exactly/positions within 0.000051 (four-decimal host entities).
  Both WORKS buttons and all four mask/door transitions continue to pass.
- All **427 BENDER rows** remain submerged. Six **16,864–16,870-byte** host saves
  survive reset/load and byte-identical rewrite, including derived transforms;
  later restores cover dry BEACH, the platform approach and BALL.
- The ROM reports `ok swimming component`, **2,605 rendered frames**, and retains
  fourteen framebuffers. All fourteen were inspected, including BENDER,
  the BEACH water surface/dry route and BALL. This is not a full render audit.
- Actual AI counters: **2,799,104 stereo frames**, peak 15,299, RMS 1,414.2793,
  zero clipping/underruns; 30,720 cache samples have zero mismatch. Exported
  synchronized PCM and completed-fps/full-memory gates remain separate.
- ROM size **4,292,608 bytes**, SHA-256
  `2b92bddc71b28a17797cd7949f4d971bf6afc158dfd1bbdf2cf8906719ec180e`.

A fresh native run, `build/n64/ref/t2-native-surface-ball-20261118-2`, passes
the same controller and its validator. Both have the same room order (INCOME,
FOYA, WORKS, BENDER, BEACH, BALL), score changes (0 → 1,500), three lives and
final dry mode. Native takes 126.717995 seconds versus portable 106.344131;
health is 0.65 versus 0.95, and minimum air 0.038921 versus 0.314521. Final floor
height differs by 0.012253 units. These independent closed-loop routes do not
establish same-input whole-route native parity.

The new `scripts/n64/native_swimming.sh <fresh-label> spikes_n64_ball` sets the
required guard IDs and anonymous BEACH body profile. The first native setup
without anonymous platform telemetry failed and is retained as `-1`. The first
ROM runner attempt stopped in its host preflight at the upper alcove; held-input
handling and the feedback route were resolved before the final ROM proof.

## Next missing requirement

`build/n64/diagnostics/t2-after-surface-final-20261118-1` reaches BOPPER, then
stops at tick 5,716: `missed BOPPER bounce 1`, near (65.13, 12.85, 7.26).
The source room has eight `bumper` objects, a currently unsupported gameplay
class. Study their activation/impulse rules and add the smallest native-backed
implementation before advancing the route. CONVOY/FUNNEL, remaining messages
and textures, T2 Pak capacity, underwater transition fidelity and all campaign,
bonus, UI, assembled-ROM, performance and full-game gates remain open.

## Regressions

55 tests pass in `build/n64/t2-surface-tests-20261118-4.log`. Added cases cover
lower/upper surface forces, deep gravity cancellation, authored disabling and
activators, surface downward-velocity retention, held/rearmed ordinary and
strong surface jumps, and SW01/SW02 compatibility. Fresh dry integration passes:
`build/n64/campaign/t2-surface-temple-20261118-1` retains 26,421 exact portable
states, all native room/score/kill/life/completion order, regeneration, residency,
music/effects and audio checks. `build/n64/runs/t2-surface-baseline-20261118-1`
passes fourteen-bundle/music/effects repeat conversion and all seven ROMs;
N3 remains 5/5 routes and 63/125 whole-recording host segments. Legacy N4 walk
still averages 36.739 ms (57.223 ms worst); no new performance gate is claimed.
Pak policy is unchanged; the
previous slice's actual earned-save/reboot proof remains its own evidence.
