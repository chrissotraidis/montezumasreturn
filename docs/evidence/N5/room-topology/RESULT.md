# Conforming room mesh edges

20 November 2026, `codex/n64-temple-seam` from `3bdf039`. The generic conversion
fix closes the reproduced DROP gap. **Final engine/conversion verification
passes, including the normal route, 502 captured views and an older earned
checkpoint. Session 55628 is terminal exit 0. Owner packaging/acceptance remain
open; this is not a full-game N5 completion claim.**

## Evidence and cause

The preceding render-only portal fix completed Temple with 26,529 matching
host/ROM states. All 502 captured poses match the earlier run. Exposed background
fell from 42 frames/614,360 pixels to one frame/11 pixels, with no fully empty
scenes. Actual corrected FLEX, WATERWAY and PLACE views were inspected.
Those results are in `build/n64/diagnostics/temple-portal-20261120-1/`.

The remaining DROP frame 1632 has a T-junction: one triangle spans an edge whose
neighbors divide at an existing vertex. The input is collinear within source
single-precision/text accuracy; packing and rasterization expose the inconsistent
edge division. The private one-face control splits that edge at the existing
point and interpolates the parent UVs. It changes 53 bytes of a private copied
level, using existing padding; camera and all CPU base/draw/view/projection
matrices remain identical. Both captured modes go from 11 exposed pixels to 0.
The original extraction is untouched.

## General conversion change

`mesh_topology.py` inserts existing collinear mesh vertices on triangle edges
before quantization. It interpolates the parent triangle's UV attributes and
retains its material/shading, winding and deterministic ordering. A bounded
source-precision tolerance combines decimal rounding and single-precision error;
it does not snap arbitrary neighboring geometry to the packed grid. Candidate
positions are deduplicated at GPU resolution and indexed along each axis.

Room conversion applies the repair after UV subdivision, across material and
batch boundaries, then repacks within the 70-vertex Tiny3D cache. Model meshes
retain their previous conversion; this slice addresses reproduced room edges.
Collision faces and force-zone data remain separate and unchanged.

The complete Temple conversion has 3,519 drawn room triangles versus 3,274 before,
and 287,200 bytes versus 282,288 in level.bin. All 191 output file paths match.
Only level.bin and manifest.json differ. All 34 room logical prefixes, collision
and zone byte payloads, and all non-render bundles are identical. No conversion
warnings. See `drop-matrix-20261120-1/generic-asset-comparison.json`.

Snapshot identity intentionally uses the canonical pre-conforming room layout,
which still includes original geometry, collision, links, transforms and logical
indices. Rendering-only triangulation therefore retains asset ID **ddb9f046**;
logical or other bundle changes still change identity. Actual output integrity
uses the new level hash **64323bebefb9766ef011e288447e05ecaec6004c9bce3082c43ac86ecc9290a6**.
The canonical room hash remains
`bcead94382b11a7024b9dc0cce200df69e5ef2b1d976d89171d994d4a8821e09`.
A fresh process restored the older earned Pak and completed 2,529 matching
states with zero position error. The private Pak copy stayed byte-identical,
SHA-256 `dc09428cef083b7cf3f4fbfa48ebfdf562ca180b113c4a25b37f2c7badadaceb`;
the source checkpoint was untouched.

## Verification and active run

- **94 host tests pass.** New synthetic coverage checks multiple edge points,
  winding/area, source-precision tolerance, quantized duplicates, repeated runs,
  cross-material UV/color preservation, GPU cache bounds, serialized collision/
  zone offsets and save identity behavior under render versus logical changes.
- The general source-based converter splits the DROP face without room-specific
  code. Both actual N64 pose renders have 0 exposed pixels with identical CPU
  matrices to the 11-pixel baseline. Actual corrected image inspected.
- Repeat conversion passes fourteen core bundles, optional bundles, music and
  effects. **All seven final-baseline ROMs pass**, with N3 accepted routes 5/5
  (whole-recording host diagnostic remains 63/125). N2/N2b/N2c worst frames are
  **31.097 / 30.573 / 29.480 ms**, below the unchanged 33.430-ms gate.
- Final synthetic rendering passes 8 clipping/range cases, 6 shared-model poses,
  36 HUD cases and 24 adjacent-room cases. Allocation pulse also passes.
- Final ordinary neutral-pad early/steady windows pass **30.483116 /31.254393
  fps** with queues completed. Legacy object walk still reaches **54.932 ms**
  (27.867-ms average); these averages do not establish hitch-free play.
- Current pause/restart/save/load and all Controller Pak media/failure fixtures
  pass. Actual final walk images from n2/n2b/n2c were inspected.
- **Final AV passes**: 26,529 matching host/ROM states, zero position error and a
  state CSV byte-identical to the accepted source replay. Native room/score/
  kill/life order and recovery checks pass. All **13,483 submitted frames
  complete at 30.655668 fps**, with four retained-capture waits.
- Conservative recorder-inclusive footprint is **5,941,248 / 8,388,608 bytes**,
  including the reserved 65,536-byte stack. Actual AI: 14,148,096 frames,
  peak 18,278, RMS 1,675.933, zero clips/underruns and zero 30,720-sample cache
  audit mismatches. All four actual AV images inspected.
- Final normal replay retains **502 identical camera poses across 24 entered
  rooms**, with **zero exposed magenta pixels**. A second audit checks the whole
  320x240 frame, including viewport borders, and also finds zero. All 11 contact
  sheets were reviewed; actual former-failure views were inspected at full size.
- **Older earned checkpoint passes**: 2,529 fresh-reader states match, with clean
  audio counters and the unchanged private Pak hash. This verifies the drawing-
  only conversion's retained checkpoint identity in the actual N64 code.

The final run is terminal exit 0; no emulator is active. Log:
`build/n64/temple-conform-validation.log`. Source manifest:
`build/n64/diagnostics/temple-conform-20261120-1/source.json`, **608 unchanged
source/tool/test files**. Final assertion record: `final-verification.json`.

Rendering more distant rooms has a measurable cost. Worst profiled draw is
**58.531 ms** at tick 17,058; scene worst 47.166 ms. A progress interval in FLEX
(ticks 4,000–5,000) submits 501 frames over 23.236307 s, approximately **21.56 fps**.
Up to three frames can be in flight, so this interval is not an exact completed-
window measurement. The aggregate completed-frame gate passes; local slowdowns
remain a playtest/optimization issue. See `progress-windows.json`. Capture-heavy
replays supply visual evidence, not timing evidence.

Private proof artifacts: `build/n64/diagnostics/drop-matrix-20261120-1/`.
The earlier near-portal proof and numerical alignment are recorded in
[room-anchor evidence](../room-anchor/RESULT.md). Their older full AV measurements
do not substitute for the final conforming build. Known local hitches, physical
controls/listening, owner exploration and full-game N5 remain open.
