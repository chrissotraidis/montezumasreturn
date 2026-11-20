# Pitch-aware room and object culling

Status: **CORRECTED CANDIDATE READY; OWNER ACCEPTANCE OPEN**, 20 November 2026. This was found while
inspecting the current menu/control screenshots after the other Temple tests
passed. Package `temple-polish-20261120-3` predates this fix and must not be
presented as visually accepted. Full-game N5 and owner acceptance remain open.

## Reproduced defect

The real `n4_controls` input sequence turns during the opening fall, pauses
and resumes. At frame 226 it leaves **5,417 black clear pixels** in CANNY's
scene area (320 by 185 pixels, excluding HUD). A magenta-clear control changes
exactly those pixels to magenta. Both CANNY and FUNNEL are in the player's
visible-room set. Independent rays into the immutable source meshes hit
FUNNEL surfaces behind the patch, rather than an authored opening to empty
space. This is a second defect, distinct from packed-matrix precision.

The camera is near straight down, but `n4_temple.c` and `n2_walk.c` passed a
horizontal heading to `level_room_in_front` and `objects_set_view`. FUNNEL is
below the eye but behind that horizontal heading, so the extra behind-plane
cull discards a room the actual camera sees. Portal visibility already uses
pitch and includes it; no change to physics visibility or seen rooms is needed.

Private diagnostics:
- `build/n64/diagnostics/temple-control-opening-20261120-1`: unchanged horizontal
  cull, magenta clear and capture pose logging; frame 226 has 5,417 clear pixels.
- `.../temple-control-opening-20261120-2`: full-pitch forward vector, same inputs
  and pose; frame 226 has **zero** clear pixels and restores the source surfaces.
- The first folder's `source-rays.json` records source-mesh intersections.
  The second's `pixel-comparison.json` records the image counts. Both ROM runs
  terminate successfully; neither is a performance proof.

## Fix and regression

`camera_apply` now optionally returns the same pitch-clamped world direction
that it uses for the view. Both production and walking-probe room/object cull
call sites reuse that output, avoiding independent directions and duplicate
trigonometry. Viewer/synthetic callers pass NULL when they do not cull. The room support-corner test remains conservative, with its
existing margin. No geometry is invented, removed or replaced. Player input,
physics, portal traversal, asset IDs and save serialization are unchanged.

`check_control_render.py` reads an actual control-ROM pose marker and checks
frame 226's complete 59,200-pixel scene region for untouched black pixels.
It verifies the reproduced camera position, yaw, pitch, CANNY room and unpaused
state, so a different view cannot accidentally supply a pass. `controls.sh`
now runs this gate on all three ordinary control/menu variants.
`temple-pitch-cull-controls-20261120-1` passes all four control/Pak ROMs and all
three new render checks with zero missing pixels. The original version of the
image checker emitted a Pillow deprecation warning; the same three captures
pass again with byte-based counting in `temple-control-render-check-20261120-{1..3}.json`.
These are bounded actual-frame checks, not full temporal/native visual fidelity.

The deliberately wrong horizontal call-site control terminates successfully
as an experiment: `temple-pitch-cull-negative-20261120-1`, session 53033 exit 0.
The ROM completes normally, then the new checker **fails only the pixel check**
at the identical pose, counting exactly 5,417 clear pixels. Other checks pass:
`build/n64/diagnostics/temple-pitch-cull-negative-20261120-1/render.json`.
All 86 host tests pass in `pitch-cull-all-host-20261120-1.log`.

The first full-pitch half-space baseline is terminal exit 1 (session 51198):
N2 peaks at **35.774 ms** against the unchanged 33.430 ms gate. N2b/N2c pass
at 32.909 / 29.098 ms; the rendering/idle checks pass. The queued controls did
not run after the failed baseline.

## Conservative frustum and warm-texture follow-up

`level_room_in_view` now checks the static mesh's world bounds against the
actual viewport frustum in render units, including mirrored-X handling. The
converter derives these bounds from **all source mesh vertices**. They are
expanded by 0.25 world units plus one packed vertex unit to cover near-plane,
packing and fixed-transform rounding. This skips whole meshes outside the
view without reducing in-view geometry, FOV, portal visibility or physics.
Actors, attachments and particles are drawn through their individual cull
regardless of the static room-box result; they can extend beyond that box.

Private `temple-room-frustum-20261120-1` terminates exit 0 (session 4334).
The unchanged full N2 route passes at **32.635 ms worst / 19.098 ms average**;
all seven requested PNGs and all 5,013 printed state rows match the correct
full-pitch reference. All five control PNGs also match, and frame 226 still
has zero missing pixels. Audits: `pixel-comparison.json`, `control-pixels.json`
and `control-render.json` in that private folder. All 86 host tests pass in
`room-frustum-all-host-20261120-1.log`.

The subsequent full frustum baseline is terminal exit 1 (session 85035):
N2/N2c pass at 32.635 / 29.036 ms, but FLEX reaches **33.973 ms**. The average
improves to 16.944 ms; two texture-loading peaks remain (ticks 456/881).
Rendering and ordinary-live idle pass; the queued controls do not run.
N4 walk remains diagnostic-only at 33.542 ms average / 59.322 ms worst.

The adopted warm-texture correction retains unpinned sprites **between frames
within the same residency interval**, using the existing 256 KiB LRU budget.
Budget-driven eviction still drains GPU users; room-residency boundaries still
release unneeded sprites. Room/model/clip payload pruning and strict budgets
are unchanged. No textures, geometry, input or animation updates are removed.
Private `temple-warm-textures-20261120-1` is terminal exit 0 (session 16467):
FLEX now passes at **30.264 ms worst / 16.245 ms average**, preserving all seven
PNG pixels and all 5,013 printed state rows. The control render gate passes,
and ordinary live idle passes at **30.380352 fps** (500 frames / 16,458,005 us).
Main level/draw sources match that tested frozen copy byte for byte.

**Current baseline and controls pass**, session 10548 terminal exit 0:
`runs/temple-visual-final-baseline-20261120-1` and
`campaign/temple-visual-final-controls-20261120-1`. All seven ROMs, N3 routes
5/5, rendering 8/8 and ordinary-live idle pass. N2/N2b/N2c worst times are
**31.732 / 30.264 / 28.226 ms**, below the unchanged 33.430 ms limit. All 21
walking PNGs preserve the full-pitch reference pixels and were inspected:
`inventory/temple-frustum-walk-images-20261120-1.json`. N4 walk remains
diagnostic-only at 27.645 ms average / 58.972 ms worst. Whole-recording N3
remains 63/125, separate from accepted routes.

All four current menu/Pak ROMs pass; all three real-frame checks have zero
clear pixels at the reproduced camera pose. Warm-texture idle repeats
**30.380352 fps**, 500 frames / 16,458,005 us. Save/reboot component evidence
is `temple-polish-pak-20261120-1` (26,529 writer and 2,529 reboot states,
13,852-byte save), before this draw-only correction; current menu save/load
also passes. No save schema, physics or asset IDs changed.

**Current full AV/memory passes**, session 7107 terminal exit 0:
`campaign/temple-visual-final-av-20261120-1`. All 26,529 host/ROM states match
with zero position error; native event order/regeneration, residency and
music/effect checks pass. **13,483 submitted/completed frames / 431,624,775 us
= 31.237781 fps**; four retained waits and all completion fences match.
Recorder-inclusive footprint: **5,711,872 bytes / 8 MiB**, including the 64 KiB
stack reservation. Actual AI: 13,885,440 frames, peak 17,375, RMS 1,705.9211,
zero clips/underruns and zero 30,720-sample cache-audit mismatches.

All four current actual AV images were inspected and match the earlier
reference pixels: `inventory/temple-visual-final-av-images-20261120-1.json`.
The fixed winning route did not expose the off-heading falling view; the new
control regression remains essential alongside these images. Worst draw is
**129.412 ms at input tick 13,887, EXIT, CSV state 13,888 / stage 229.097107 s**. Hitches remain despite
the passing average. Source manifest:
`diagnostics/temple-visual-final-source-20261120-1.json`.

**Current private package is ready for owner playtesting**:
`build/n64/playtests/temple-polish-20261120-4`, build session 20185 exit 0.
ROM 4,898,816 bytes, SHA-256
`687c0a31d536ef4985e24ee90e0ca64dd9ce81c9e11489181ea17608acf8d4fc`.
The actual packaged launcher was run, its NGCAVE window inspected, then quit
normally through the ares menu; CUA observed isRunning=false and launcher
session 32037 exits 0. `launch-smoke.json` scopes that proof to launch/rendering.
No physical game keys were injected and owner keyboard/gamepad play/listening
are still pending. Early/moving-scene live reports include 24.38–28.98 fps
before the scene settles near 31; local sustained performance is not closed.
No verification emulator remains running. Preserve this candidate while the
owner tests it; investigate BRIDGE from existing logs without competing with
their emulator. Full N5 remains open.

The earlier 31.204906 fps / 5,748,736-byte AV result is historical and
predates this correction; the current result above supersedes it. The current earned Pak/reboot proof is complete: 26,529 writer
states and 2,529 fresh-process continuation states match, with a preserved Pak
image hash. The new current control variants also pass save/load/media flows.
Owner keyboard/gamepad play and listening remain pending.
