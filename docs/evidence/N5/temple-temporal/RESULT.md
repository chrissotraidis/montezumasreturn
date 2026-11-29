# Dense Temple turn/fall rendering check

20 November 2026. **NEW DEFECT REPRODUCED; NUMERICAL CONTROLS INCOMPLETE.**
Candidate 6 and the merged source are not yet accepted as fully polished.
Full-game N5 remains open.

Private artifacts: `build/n64/diagnostics/temple-temporal-20261120-1/`.
The copied engine matches candidate 6's 572-file source manifest before adding
capture instrumentation. The normal control-probe input mapping and normal
start are retained; no camera/player placement shortcut is used. Private copies
capture contiguous unpaused rendered frames through frame 300, plus the
probe's existing menu/restart captures. One run uses normal black clear; a
second changes only that clear to magenta. Screenshot overhead means these
runs establish visual/input-sequence evidence, not performance or audio quality.

## Dense result

Combined session **1375** is terminal, exit 0: both normal-control runs complete
pause/resume/restart and retain **228 images each**, including **226 unpaused
views**. Contiguous unpaused runs are frames **0–149** and **226–300**, plus
restart frame 328. Captures cover CANNY/FUNNEL. Every paired camera pose matches.
All pairs except frames 251/252 match every pixel. Those frames have:

| Frame | Eye | Yaw / pitch | Untouched scene pixels |
| --- | --- | --- | ---: |
| 251 | (-16.295383453, 48.603675842, 225.358718872) | 2.857708216 / -0.676069200 | **2,682** |
| 252 | (-16.426931381, 47.829711914, 225.174026489) | 2.857708216 / -0.776599586 | **4,890** |

A diagonal black stripe in the ordinary images becomes magenta at exactly those
pixels in the control. The player room still reads CANNY; frame 253 enters
FUNNEL and the stripe is gone. This two-frame defect was missed by representative
stills, including the existing frame-226 regression. Both affected normal and
magenta images and adjacent frame 250 were visually inspected.

## Controls and next uncertainty

- Independent rays at ten stripe pixels hit front-facing source CANNY face 2
  or FUNNEL face 53, at view depths **0.69–1.34 world units**, beyond the 0.1
  near plane. The packed render triangles cover the same rays as well.
  `source-rays.json` and `packed-rays.json` retain intersections.
- A private no-frustum-cull control (session **46718**, exit 0) still shows
  exactly **2,682 / 4,890** clear pixels, with identical images. Both CANNY and
  FUNNEL are in the seen set. This rules out the extra CPU mesh-frustum cull.
- Doubling GPU units to 32 (session **38443**, exit 0) reduces the holes to
  **857 / 2,997**, but does not fix them. This incomplete change is not adopted.
- Tiny3D derives reciprocal-W normalization automatically from the scaled
  near/far values and quantizes the factor to 16 bits. A separate private
  control keeps the existing projection and GPU units but uses world-unit
  near/far values for this numerical normalization. Session **28118** is terminal, exit 0: the stripe remains at
  **2,623 / 4,800** pixels, while all eight synthetic clipping/range views pass.
  This normalization change is also not adopted.

`analysis.json` contains per-frame clear/changed counts and actual pose markers;
`analyze.py`, source manifests and labelled overview images are retained.
Raw images and game-bearing builds remain ignored. Owner physical controls,
listening and broader unscripted routes retain their pending status. Preserve
candidate 6 while investigating, and do not restart terminal runs on timeout.

## Next method and current state

The tested constant changes do not remove the defect. Next, audit the fixed-
point room model/view/projection composition at the shared wall edge instead
of continuing a parameter sweep. The source and quantized geometry both cover
the sampled rays, while the actual GPU output leaves a gap. The mesh-frustum
control has identical output. This narrows the next diagnostic to the numerical
transform/rasterization path without proving a particular rounding mechanism.

All current capture/build/controls runs are terminal. Main engine source,
merged `3bdf039`, candidate 6 ROM and its source hashes remain unchanged.
The candidate's guide now records this known visual defect; its save/profile
files are preserved. `controls-summary.json` records the incomplete controls.
Keep full Temple acceptance open and preserve the failing frames as a future
regression. Do not claim that earlier representative captures establish temporal
fidelity or that a passing range test alone fixes this stripe.

## Matrix audit and successful diagnostic

The valid CPU room matrices reveal diagonal **0x7ff**, rather than exact **0x800**
for GPU units16 / packed scale512. Tiny3D's zero-Euler SRT helper uses approximate
trigonometry, then truncates to fixed point. CANNY's shared edge shifts up about
0.02744 world units while FUNNEL's shifts down about 0.00714, creating a gap
around 0.03445. `model-scale-error.json` retains the inputs and edge positions.

The raw DMEM `mv`/`mvp` samples did not capture active Tiny3D state and are not
used. Integer composition of the valid CPU model/view/projection inputs predicts
about 10.26 / 15.80 screen pixels of central edge separation, versus nine/fifteen
actual untouched pixels at x160. Exact scale alone still leaves **852 / 4,039**
pixels (session8854 terminal exit 0); it passes eight range cases but is incomplete.

A generic camera-anchor compensation adjusts only each room matrix translation
to offset the measured fixed-point composition error, retaining exact room scale,
packed geometry, view/projection and the original clip range. It uses no fixed
game-specific poses and does not enlarge geometry. The initial private prototype
(session 91683 terminal exit 0) removes both gaps. The dense version (session 23655
terminal exit 0) has **zero clear pixels across all 228 captures**, with matching camera
poses and all eight synthetic near-wall/range cases passing.

An optimized version (session78488 terminal exit 0) also has zero pixels in both bad
views and passes all eight synthetic cases. Its 404 measured calls spend **48,123
us in CPU math** (119 us average / 250 us worst). The separate serialized wait/
base-reset time is 286,376 us. These are diagnostic call costs, not production
frame-rate proof. Fast dense validation is active in **session17192**.

No production source or owner ROM has been changed. The prototype serializes
queued GPU users before overwriting one matrix set. Production needs fenced
buffers and correctly bound shared room commands before it can replace that
wait; full frame/RAM/control/AV checks are still required. Private
`production-notes.md` records the formula, current source paths and integration
constraints, including level_end_frame's residency caller.

## Optimized dense verification

Session **17192** is now terminal, exit 0. The optimized implementation also
has **zero clear pixels in all 228 images**, including 226 unpaused views;
every camera pose matches the failing baseline. All eight synthetic near-wall/
range views pass. Its math totals **46,871 us / 404 calls**, **116.017 us average**,
**244 us worst**. Serialized wait/base reset totals 288,004 us. Actual corrected
frames 251/252 were inspected. `anchor-fast-dense/analysis.json` records counts,
pose equality and costs; source hashes stayed fixed throughout.

The compensation uses the fixed-point view/projection inputs and exact room
diagonal to derive the effective rounded linear basis. It offsets the room's
translation so this basis agrees at a common camera anchor. Packed vertices,
GPU units, camera values and projection range are unchanged. No game-specific
position or enlarged geometry is used. The optimized calculation avoids the
initial diagnostic's iterative matrix solves.

All current experiments are terminal; no production source change is adopted
and candidate 6 still contains the stripe. Next implement GPU matrix buffering
and correct command binding, add a synthetic shared-wall/buffer regression and
the actual frames 251/252 checks, then run ordinary performance, controls/media,
full AV/state/memory/audio validation before packaging a replacement. The
successful serialized prototype does not establish production frame rate.

## Buffered production integration started

The isolated `codex/n64-temple-seam` worktree now contains the portable numerical
correction, exact base matrices, double-buffered/fenced room matrices and
segment-2 binding per cached draw. Actual controls complete 404 frames; views
226/251/252 retain exact poses with zero clear pixels. All 85 host tests pass.
Synthetic clipping 8/8, model poses 6/6, HUD cases 36/36 and new adjacent-room
cases 24/24 pass. Disabling correction fails 18/24 new cases; omitting binding
fails 12/24. Dense temporal and full baseline/performance/AV validation remain
open; this is not yet merged or packaged. Candidate 6 remains unchanged.
See that worktree's `docs/evidence/N5/room-anchor/RESULT.md` and private
`build/n64/diagnostics/seam-buffered-20261120-1/` artifacts.

Production dense verification now passes 228 black/magenta pairs (226 unpaused),
all poses unchanged, images identical and zero exposed background. Black-only
pixel counts include legitimate dark texels; paired-clear results are authoritative.
Broader frozen validation is live in session25881 in the isolated seam worktree,
with aggregate log `build/n64/seam-validation.log`; poll it, do not duplicate it.
The source manifest covers604 source/tool/test files and still matches. n0/n1
and conversion repeatability passed; the latest confirmed live process was n2.


## Post-guard continuation

All seven baselines, N3 routes5/5, allocation pulse and controls/media passed.
Before guard cleanup, early/steady were30.524696/31.260128fps; legacy walk worst
54.620ms remains. Review found essential room math inside debug assertions.
Session25881's owned AV process was deliberately stopped and is not an AV pass.
The always-evaluated replacement guard passes24 synthetic and7 actual control
captures identically in debug/NDEBUG modes and versus pre-guard captures.
Targeted release session7964 terminated0. The initial release-object build used
the wrong Make target/compiler context and failed; its replacement defines
NDEBUG in the private level.c copy with an observable test harness.

The final queue is live in **session76125**, aggregate isolated-worktree log
`build/n64/seam-guard-validation.log`. It runs post-guard early/steady, full AV,
then a wider diagnostic with periodic captures and +/-12 ticks around28 route
room entries. The early gate already passed; steady idle is confirmed live.
All604 source/tool/test hashes still match the new source manifest. Poll the
existing session rather than starting another queue. Wider traversal enters24
of34 room records; its10 other records are tracked explicitly. No new owner
package or complete Temple acceptance is claimed.


## Wider first-level audit failed visual acceptance

Post-guard full AV passes:26,529 zero-error host/ROM states, byte-identical state
CSV to acceptedsource;13,483 submitted/completed frames at31.258326fps,
5,789,696/8,388,608bytes. Clean AI counters, all4 actual AV images inspected;
worst draw44.309ms remains. Early/steady31.235540/31.261825fps pass.

The wider normal replay completes with matching26529states and502 captures
across24entered rooms. Offline analysis finds42 frames with magenta background,
including10 entirely blank scene regions. Initial analysis failed to parse
8-byte room names from private%s logging; corrected offline parser preserves
all502 images. Session76125 is terminal1 from that parser error; the full AV
pass and complete wide emulator output are separate valid evidence. No emulator
is active. Actual FUNNEL/DROP/FLEX/WATERWAY/PLACE failures were inspected.

Source and packed rays prove missing geometry. FUNNEL303 needsNSHOOT beyond
legacy one-hop visibility; depth2 findsit. FLEX2969 andWATERWAY5918 keep onlyold
room at all recursion depths, though rays hitCURVE/DLEFT: the eye has passed the
portal plane while overlapping AABBs still locate the oldroom. Increasing
recursion alone cannot fix this. PLACE13203 needs linkedSEEYA/SUE sky/exit.
DROP1632 has11 nearwall pixels on its ownpacked triangle; separate numerical
investigation remains. Next implement conservative render-only neighbor/portal
closure without altering player.seen gameplay activation, then targeted and
ordinary-input captures/performance gates. No replacement package is ready.
Private next-action notes are in isolatedworktree
`build/n64/diagnostics/temple-seam-campaign-visual-20261120-1/NEXT.md`.


## Portal cause refined and render fix in validation

Portal-corner projection proves the eye is stillin theold room, about.035–.040
world beforeits portal; earlier wording thatthe entirequad isbehind was too
broad. CPUvisibility clips at.05 andremoves theopening beforecrossing. All10
blankposes getthe missingrooms at.001 or.00001; increasingdepth alone doesn't.
Newworld_render_rooms usesitsown near1e-5 androom-count-bounded traversal, leaves
logicalactivation globals unchanged andkeeps geometrynear.1. Drawloops useits
renderlist, including existingtransient objectpaths. Roomnamelogs bounded8.
86hosttests pass withnew syntheticclose-portal/twohop/activation/capacity check.

TargetedN64 legacy/new13pose comparison fills all10 entirelyblank scenes and
FUNNEL/PLACE wall/sky/exit, whileDROP stays11pixels.26images retained; actual
correctedCURVE/WATERWAY/PLACE inspected. Thisis astaticpose diagnostic, notplay.
Currentnormal-input queueis **session58993** inisolatedworktree; pollit. Itchecks
controls/media, early/steady andfullwidecapture withthe earnedreplay preserved.
Source606hashmanifest is `build/n64/diagnostics/temple-portal-20261120-1/source.json`.
The previousfull AVpass predatesportalchange; nofinalcurrentROM verdict yet.
No newownerpackage orTempleacceptance. Oldsessions76125/66580/63440 terminal.


## Portal normal run passed; final topology correction

Session58993 completed0:26529matchingstates,502identicalcapturedposes. Exposed
background42frames/614360pixels ->oneframe/11pixels(DROP1632). Noentirelyblank
scenes remain. ActualnormalFLEX/WATERWAY/PLACE correctedimages inspected.

The remainingTjunction closesafter splittingthe longfaceedge at anexisting
neighborvertex: privatecontrol11/11 ->0/0, CPUmodel/view/projection unchanged.
General mesh_topology.py nowdoes sourceprecision conformance acrossroomUV/
material boundaries, attributes/winding preserved, cache70rebatches.94hosttests
pass. GenericN64render is0/0, actualcorrectedimage inspected. All191outputfiles
match exceptlevel.bin/manifest.json; roomlogicalprefixes/collision/zones andall
otherbundles identical. Roomrender245extratriangles,+4912bytes. Saveidentity
usescanonicalpreconform roomlayout; old IDddb9f046 retained andlogicalchanges
stillinvalidate. Noinputdata changed. Sourcewideassets canonicalhashunchanged.

Final serializedvalidation **session55628** isactive inisolatedworktree:
standardbaseline/render/memory/live, controls/media, fullAV, olderPakfreshreader,
then502-image ordinaryreplay. Source608hashes frozen. Poll theexistinghandle.
Latestbaseline conversions/n0/n1/n2/n2b pass. No finalROM/package verdict yet.
Detailed evidence: isolatedworktree docs/evidence/N5/room-topology/RESULT.md;
currenthandoff build/n64/diagnostics/temple-conform-20261120-1/NEXT.md.
