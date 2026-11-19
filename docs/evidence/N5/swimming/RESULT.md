# T2 swimming opening

Status: **PASS — normal-start opening component in ares; N5 remains open.**
18 November 2026, branch `codex/n64-t2-water`, based on `391b330`.
This proves the entrance guard, submerged button, rising WORKS pool and upper
button using ordinary controller input. It does not prove the BENDER exit,
complete T2, campaign assembly or full-game budgets.

## Behavior and implementation

The engine now queries enabled NORMAL_WATER_ZONE boxes in their moving body
frames, selects underwater/surface movement, accepts repeated ordinary/strong
strokes and surface jumps, turns the underwater view, consumes air and refills
it on surfacing. The HUD displays remaining air. Disabled ancestor objects
exclude their zones. Action and touch zones now use the parent orientation;
the upper button's rotated parent previously prevented activation.

The converter retains invisible water frames and writes a private, big-endian
`swimming.bin` only for wet levels. Its bytes participate in the asset save ID.
Missing or malformed swimming configuration fails explicitly; unsupported tilted,
reflected or body-part-attached water frames fail conversion. This slice supports
upright box surfaces. WATER_ZONE and other water behaviors remain unaudited.

Original executable constructor/default values are extracted into the private
bundle from the audited executable SHA-256
`14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b`.
The manifest records typed source addresses and distinguishes the measured
surface band, linear drag and breath duration from extracted defaults. Engine
code implements observed behavior; decompiler output stays ignored. Read-only
native telemetry adds optional mass/environment/controller-force fields under
`MONTE_ENTITY_PHYSICS_STATE=1` and does not alter gameplay state.

Snapshots append an optional 13-byte swimming extension under SV05's former
reserved feature field. Dry snapshots remain byte-identical; legacy records
reset the added state to dry defaults. Wet records require swimming assets.
The codec capacity rises to 32 KiB because T2 needs 16,736–16,742 bytes.
Controller Pak writes retain the existing 14,336-byte two-generation ceiling and
return SAVE TOO LARGE before opening a note for writing. **T2 Pak support is
still open**; host restores do not establish media support.

## Actual evidence

Private final run: `build/n64/level-runs/t2-water-final-20261118-3`.
Reproduce after the private Python/SDK setup:

```sh
bash scripts/n64/swimming.sh <fresh-label>
```

- The unchanged `fixtures.spikes_opening` finishes after 2,370 controller ticks,
  normal T2 start to upper WORKS button, 1,500 points, three lives and no deaths.
- All **2,371 player states** match the host exactly at logged precision.
  All **2,371 swimming rows** match within 0.000002, including air, stroke
  clock, pitch rate and mode. Dry/underwater/surface modes all occur.
- All **11,855 target rows** match enabled states exactly and positions within
  0.000051 (host entity output retains four decimals). FOYAMASK, WORKSMASK,
  EXITUP and EXITDOWN each transition between both states; final values are
  0, 0, 0 and 1. The source-defined WATWORKS surface rises 15.999986 units.
- Six host snapshots at ticks 1,200, 1,350, 1,450, 1,700, 2,050 and 2,350 survive
  session reset, reload and byte-identical rewrite, including derived body and
  animation transforms. This covers underwater motion and the rising pool.
- The ROM reports `ok swimming component`, 1,187 rendered frames, and retains
  eight actual framebuffers. Shaft, underwater view, water surface and upper
  alcove captures were inspected. AIR is visible at 89% and 71% underwater.
- Actual AI counters: 1,274,880 stereo frames, peak 13,935, RMS 1,053.0109,
  zero clipping/underruns. The cache audit compares 30,720 samples with no
  mismatch. This is counter evidence, not an exported synchronized PCM capture.
- ROM SHA-256:
  `e237a3d14a76e2552023cf7ed091f5f71998c11c2c3dbc1eebe9177b73452cb9`.
  The ROM is 4,276,224 bytes. It is a component ROM; no
  completed-fps/8 MiB/full-cartridge claim follows.

A second independent export has 160 byte-identical asset files, an identical
controller stream and eight pixel-identical captures (`repeatability.json`).
`swimming.json`, `parity.json`, `audio.json`, hashes and original logs retain
these checks. Failed run `t2-water-20261118-1` exposed the codec ceiling;
`t2-water-20261118-2` passed gameplay but initially exposed a checker import
error. Those failures remain retained. The feedback tool now propagates a
failed simulator exit and the runner requires the fixture's completion marker.

## Native scope and next requirement

Fresh native reference:
`build/n64/ref/t2-native-water-physics-20261118-4`.
The same closed-loop fixture reaches both buttons, all four mask/door changes,
and a 15.999995-unit rise with 1,500 points and three lives. Native minimum air
is 0.677328; portable minimum is 0.678064. First water entry to the upper button
is 21.662430 seconds native versus 21.982795 portable, a 0.320365-second difference.
These are separate feedback-controlled runs, not identical controller streams.
Portable entrance combat is faster; final health is 0.95 versus native 0.65.
Neutral water and linear drag remain a measured approximation, not proof of
the full native water-force formula or complete motion/contact parity.

The longer run `build/n64/diagnostics/t2-after-water-20261118-1` passes the
opening, then stops at tick 3,044 / 63.23 seconds near (26.490, 3.322, 3.752):
`descend along the south wall below the entrance ledge`. A read-only contact diagnostic in `build/n64/diagnostics/t2-water-contacts-20261118-1`
shows zero contacts and zero held input at the stall: the fixture suppresses
turning near a vertical target but still requires horizontal alignment to stroke.
The private controller experiment `t2-after-water-route-20261118-1/host-3.log`
allows vertical strokes and enters BENDER at 62.11 seconds, then fails following
its dogleg at tick 3,420 / 70.16 seconds. This supplies a next diagnostic, not
ROM evidence of the passage. Source-format inspection identifies BENDER's volume as WATER_ZONE, distinct
from this slice's NORMAL_WATER_ZONE. Its player trace alternates dry/submerged
at the WORKS boundary. Continue with controller robustness and this missing
water class before claiming onward normal T2 progression.
CONVOY paths, FUNNEL radial force, remaining messages/textures, later campaign
and bonus levels, UI/Pak integration, performance and full-game gates stay open.

## Regressions

54 tests pass in `build/n64/t2-swim-tests-final-20261118-6.log`, including
synthetic medium/drag/strokes/air, moving and disabled water, rotated parent
zones, unsupported conversion frames, invalid configuration, optional save
extension and unchanged legacy dry serialization. Temple regression `build/n64/campaign/t2-water-temple-20261118-1` passes:
26,421 exact host/ROM states, all native room/score/kill/life/completion order
checks, regeneration, music/effects, residency and audio gates. Baseline and Pak
results follow.

`build/n64/runs/t2-water-baseline-20261118-1` passes fourteen-bundle/music/effects
repeat conversion and all seven baseline ROMs. N3 retains five of five routes
and 63/125 whole-recording host segments. The legacy N4 walk average remains
36.825 ms with 56.884 ms worst; no later-level frame-rate claim is inferred.

`build/n64/campaign/t2-water-pak-20261118-1` passes the actual SI/Pak regression:
a 13,468-byte earned checkpoint, reset/load, 26,421 exact writer states, a fresh
emulator process with 2,421 exact continuation states, Temple completion, seven
host restores, and unchanged persisted Pak bytes after read-only continuation.
Writer/reboot audio and native regeneration checks pass. This verifies the dry
baseline with the new codec/capacity policy; it does not close T2 Pak support.
