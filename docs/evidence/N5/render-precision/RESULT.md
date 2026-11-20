# GPU coordinate precision and missing surfaces

Status: **FIX UNDER VERIFICATION**, 20 November 2026. Main renderer corrected;
synthetic actual-N64 tests pass. Current Temple route/state and inspected-image checks pass as detailed below;
local performance still fails and full temporal fidelity remains open. Later
T2 verification is deferred under the owner’s Temple-first priority. Full-game N5 remains open.

The owner reported overlapping textures and black surfaces flickering in the
preview. Dense ordinary-input screenshots reproduce a major defect during
Temple's CANNY descent: large walls vanish, and scenery pops in on room entry.
At frame 143, changing the clear color to magenta exposes 54,288 untouched
pixels in a 65,600-pixel crop. Both CANNY and FUNNEL are submitted, and source
mesh ray queries intersect walls at affected samples. This is a rendering
failure; a completed controller route or isolated inspected still cannot
establish correct rendering in motion.

Direct submission without cached room lists, disabling alpha comparison,
reducing the clipping guard band and disabling depth testing leave the hole.
Increasing the near plane restores most geometry; reducing the far plane
alone helps only partly. The production fix instead changes **GPU units**:
16 render units per world unit, applied consistently to room/model matrices,
view coordinates and projection distances before fixed conversion. The packed
mesh unscale matrices consequently retain more precision in Tiny3D's s16.16
transform path. World geometry, physics, visibility, input, collision, saves,
asset IDs and intended 0.1–1,000-world-unit projection range remain unchanged.
No source geometry is discarded or invented. Objects/particles use the same
conversion so they stay aligned with the rooms.

Private controls live under `build/n64/diagnostics/temple-texture-*-20261120-1`.
The initial units-16 experiment omitted scaling the room Z translation; that
invalid control is retained separately from its `ares-corrected` result.
The corrected coordinate control has zero magenta pixels at frame 143.
A fresh normal-background production-source snapshot also restores those
surfaces at the same pose in `temple-render-fixed-20261120-1/ares/frame-143.png`.
The before/after image is `temple-render-before-after-20261120-1.png` in the
same diagnostics root. The full 3,000-tick diagnostic is not performance proof.

## Regression coverage

`bash scripts/n64/render.sh <fresh-label>` builds a **synthetic, asset-free ROM**
using production `camera_apply`, `level_set_mirror` and `level_draw_batches`.
Eight inside-room views exercise tall packed triangles crossing the camera
plane, upward/downward views, oblique views and isolated walls 0.18 world units
away. Every central ray must hit a wall; all **59,904 sampled pixels per view**
are checked for untouched clear color. The projection's near/far range is
independently recovered from its matrix. `check.sh` now includes this gate in
addition to the unchanged seven-ROM/state/timing checks.

- `render-units16-20261120-3`: **8/8**, zero holes in all 479,232 sampled pixels;
  recovered near 0.100000 / far 1000.530 world units, within the numerical
  tolerance (0.00001 / 1 world unit).
- `render-negative-20261120-3`: the old coordinate units **fail 4/8**; missing
  pixel counts are 24,128 / 7,986 / 18,014 / 5,082 in the affected views.
- `render-near-hack-20261120-3`: substituting a 0.5-world-unit near plane
  **fails 8/8 projection-range checks**. An earlier coverage-only version
  incorrectly accepted this control: RDP depth clamping can retain coverage
  despite a changed near range. The independent range check closes that gap.

These prove the bounded failure and correction on the actual RSP/RDP path.
They do not prove all textures, room transitions, moving objects, depth
ordering or full-game performance. Those still require current gameplay
captures and measurements. Earlier images and route passes remain historical
component evidence; they do not override this visual regression.

## Verification queue

The old full-regression parent (PID 86405, session 63134) was intentionally
terminated after its Temple child completed; terminal exit 143 was observed.
The remaining T2 commands never ran. Its Temple result used the prior renderer
and overlapped diagnostic compilation, so it is not final isolated performance
evidence. New final-core regressions must use fresh labels after the corrected
normal-input diagnostic finishes. Preserve this distinction in the resume.


The corrected normal-input prefix finishes successfully: **3,001 player rows**
and eighteen entity rows are byte-identical to the pre-correction diagnostic,
with **1,562 submitted diagnostic draws / 122 actual PNGs**. All 122 images
were personally inspected in eleven sheets. The large CANNY blackouts are
restored, including the reproduced pose; the sequence also covers FUNNEL,
NGCAVE, NSHOOT and ENTER. This is a 3,000-input-tick prefix, not a level finish.
Private parity/image audits are `temple-render-prefix-parity-20261120-1.json`
in diagnostics and `temple-render-fixed-images-20261120-1.json` in inventory.
All eight final synthetic PNG contents match the inspected earlier synthetic
captures byte-for-byte. **85 host tests** pass in
`build/n64/diagnostics/render-host-tests-20261120-1.log`.

The final renderer baseline **passes**, with observed terminal exit 0:
`build/n64/runs/renderer-final-baseline-20261120-1`. All seven ROMs, N3's five
routes, all three unchanged timed walks and the added synthetic rendering
gate pass. N2/N2b/N2c worst frame times are **32.449 / 33.322 / 30.397 ms**.
The synthetic gate is in diagnostics under `renderer-final-baseline-20261120-1-render`.
N4 walk remains diagnostic-only (36.685 ms average / 57.158 ms worst), not a
30 fps pass. The whole-recording N3 63/125 result remains an approximation,
separate from the five accepted route windows.

The private `renderer-full-pipeline-20261120-1.sh` parent was intentionally
terminated after its normal Temple child finished (session 16603, exit 143).
Its later AV/T2/Pak commands did not run. Do not restart that broad queue: the
owner’s immediate milestone is [Temple polish and playtesting](../../../N64_TEMPLE_PLAYTEST.md).
That ledger records the newer geometry cache, full-route preservation and the
failing 27.007471 fps ordinary-live local gate.
A complete current source hash manifest including untracked files is
`build/n64/diagnostics/renderer-final-source-20261120-1.json` (601 files).
Do not mutate source or running scripts while the queued builds execute.
Earlier full T2/Pak/AV and Temple AV results quoted before this correction
remain earlier-binary evidence, not performance proof for the new renderer.
No ROM publication or release is authorized.


Owner steering: on 20 November the owner proposed prioritizing a polished
first-level build and playtesting before extending later-level loops. The
full-regression parent PID 8082 (session 16603) is now intentionally SIGSTOP-held
between commands, while its existing normal Temple child PID 8085 finishes
normally. No later-level queued run should be launched during this discussion.
This holds a verification queue; it does not mark the goal paused or complete.
The Temple result and current private interactive build are the concrete next
inputs to a first-level polish/playtest milestone. Full-game completion remains
unproven; do not silently redefine past N5 evidence as complete.


The subsequent normal Temple child completes successfully: 26,529 exact
host/ROM states, fourteen inspected PNGs, 13,838,848 AI frames / peak 18,031 /
RMS 1,693.1099 / no clipping, underruns or cache mismatch. The broad parent
session 16603/PID 8082 was intentionally terminated with observed exit 143
before any following jobs ran. The owner's new immediate priority is
[Temple polish/playtesting](../../../N64_TEMPLE_PLAYTEST.md), including a
reproduced ordinary live NGCAVE 23–24 fps issue. All earlier "queued" references
are historical; do not restart the broad T2 queue by default.
