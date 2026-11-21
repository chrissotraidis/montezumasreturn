# Temple glance controls and hidden back faces

Updated 21 November 2026. Branch `codex/n64-temple-look`, based on `2829be9`;
source commits `6262eb1`, `a28fab5`, `9da9b86` and `0727258` in
[PR #70](https://github.com/chrissotraidis/montezumasreturn/pull/70).
The final look/culling/sky source passes ROM validation, including main, moving
bar and full secret-loop images. Candidate 12 is packaged and GUI-checked. Candidate 11 and older saves remain
preserved; no new owner package yet. Temple acceptance and full N5 stay open.

## Reproduced defects and changes

C-Up/C-Down reached `input_from_joypad`, but no player code consumed the glance
actions. On settled ground the original PageUp sequence reaches +π/2; the old
portable trace stays at zero. The player now applies a held glance at π radians
per second toward ±π/2, with Up winning simultaneous directions. A released
rope glance recenters. Existing free-motion recentering and underwater mode-2
orientation retain their paths. Camera pitch was already serialized; no player
fields, data conversion or save format changed.

The ordinary ROM pad fixture now holds C-Up and C-Down and asserts/captures the
resulting angles, alongside pause/restart and media checks. A synthetic host
regression covers rate, limits, release, precedence, falling, physical-motion
independence and both rope orientations. The older player fails that regression.

Looking up then exposed a separate rendering defect: the original shows clouds,
but the port displayed a flat brown plane. At the **identical** CANNY eye
(-15.842576981,137.043640137,222.401702881), yaw 0 and pitch 1.570796371,
adding back-face culling restores the cloud faces. The old renderer allowed the
back of a nearer sky-mesh plane to cover them. Native cloud images were also
inspected; those native images use different camera positions.

Textured and untextured mesh batches now cull back faces. The pinned Tiny3D
cull-invert API follows the diagnostic camera mirror, preserving recorded
geometry blocks across handedness changes. Production camera mirroring remains
off. The source room-plane face-list winding agrees for all **34 rooms / 2,756
faces**; that inventory does not prove all object-model visibility.

The renderer regression retains all eight existing clipping/range cases and
adds two color witnesses, plain and mirrored: a nearer back-facing red quad
must leave a farther front-facing green quad visible at all 4,096 sampled
pixels. Removing only the culling flags passes the old eight coverage cases
but fails both new witnesses. A fully covered image can still show the wrong
surface, so exposed-background counts alone are insufficient.

## Bounded native and controller evidence

Private observations: `build/n64/diagnostics/temple-look-20261121-{1,2,3}`.

| Check | Result / limit |
| --- | --- |
| Settled-ground native glance | 540 angular samples within 0.00001 radians; maximum error 0.00000431. Hold, release, reversal and both directions. |
| Falling native glance | 270 samples after matching initial angles, maximum error 0.00000431. This excludes the already-different opening camera prefix. |
| Native moving-bar glance | 449 phase-aligned samples, maximum error 0.00000431. Native attached mode 5 and portable mode 4 are normalized for identifying the phase; raw telemetry is unchanged. Routes/timing differ. |
| Existing portable route preservation | Main 26,529 and side-loop 21,922 host states remain identical to candidate 11. |
| Actual ordinary pad/menu/Pak fixture | Glance-only ROM captures +1.570796371 and −0.439822584; all control/media variants pass. Scripted samples are separate from physical input. |
| Glance-only full Temple AV | 26,529 exact host/ROM states, 13,483 completed frames, 31.258246 fps / 6,277,120 bytes, clean audio. This predates the culling change. |
| Targeted combined rendering | Eight clipping/range cases, two new color witnesses, shared-model, HUD and mirrored room-seam cases pass. `temple-look-backface-render-20261121-1`. |

The full fall-case camera comparison remains **false**, with a 1.57079637-radian
initial discrepancy: native holds the editor's downward view while the port
first levels it, then tips down. An early glance therefore begins at different
angles; later ramps match after convergence. This slice does not close initial
automatic-camera parity or all native camera/interaction behavior.

## Consecutive turn/view sweep

Private suffixes 4 and 9 replay 800 ordinary scripted pad samples, with sustained
right turn and alternating C-Up/C-Down holds. All **400 actual frame pairs** have
identical camera metadata and differ only where black clear becomes magenta.
They cover **6.317 turns**, pitch −π/2 through +π/2, and CANNY/FUNNEL/NGCAVE.
All 400 normal frames were inspected in seven consecutive contact sheets.
Cloud faces remain visible in the newly reached upward views.

There are **161 exposed pixels in eight early frames**, maximum 52 in one frame.
Suffix 10 disables culling and repeats the first 120 inputs: every exposure mask
is identical. Thus culling does not introduce this thin gap. Source and packed
rays at those pixel centers miss the enclosing CANNY/FUNNEL/NGCAVE mesh. Distant
backdrop intersections exist, but their native visibility/raster role remains
unclassified. This is an open visual issue, not a zero-background pass.

Suffixes 5/6/7 compare back/front/no culling at the same ten controller poses;
front-face culling is wrong and removes walls. Suffix 8 reproduces the exact
upward control pose and restores clouds. Source snapshots, logs, actual PNGs,
ray results and `sky-before-after.png` stay ignored.

## Look/culling source validation — passed before the sky follow-up

The serial script is
`build/n64/diagnostics/temple-look-source-20261121-1/validate.sh`, with 616 frozen
engine/tool/test source hashes. At this update, all 102 host tests and the seven
baseline ROMs, repeat conversion, render/memory checks and local early/steady
gates pass. Early/steady: **30.545585 / 31.260498 fps**. The combined full AV
also passes: **26,529 exact states**, **13,483 submitted = completed frames**,
**31.258223 fps / 6,277,120 bytes**, native event order/recovery and clean audio.
Actual AI: 13,876,736 frames, peak 18,943, RMS 1,710.4402, zero clips,
underruns and audited-cache mismatches. Opening/enemy/boss/exit PNGs were
inspected. Worst draw remains **57.504 ms**, so smoothness is not established.
The combined ordinary controls/menu/Pak/media cases pass. A fresh-process
reader matches all 2,529 older earned checkpoint states, has clean audio and
leaves the copied Pak bytes unchanged. Its first attempt used a ROM basename
inconsistent with the staged save filename; that fixture error is retained,
then corrected without changing the ROM bytes or older media (`reader2/`).

The capture-only main route also matches all 26,529 states. All **514 actual
images** were reviewed in eleven contact sheets. Three images expose **1,680
background pixels**: ENTER frame 945 (1,650), DRIGHT frame 6826 (1), and TREASURE
frame 13498 (29). The exposed views require classification before packaging.
At that exact eye the host render-room list contains ENTER/DROP, omitting the
authored BOB sky link: it has no POR quad and fails the shared-face fallback.
All 1,650 pixel rays intersect distant BOB/SUE source and packed geometry. This
identifies a visibility lead, not a proven correction or native-equivalence
claim. Same-input no-culling controls follow below. Serial capture diagnostics supply no performance
proof. The moving-bar ROM matches all **17,688 states** and finishes attached in
UPWEGO with three lives and a recentered view. All **233 actual images** were
reviewed in five contact sheets, with zero exposed background. All 616 public
source hashes and both private capture-engine snapshots remained unchanged
through that completed validation, before the sky follow-up below.

The same-input no-culling ENTER control now completes 2,001 states. At the
identical frame-945 camera it exposes the exact same 1,650-pixel mask (zero
mask differences), establishing that this gap predates the culling fix. The full no-culling route also completes with all 26,529 states identical.
At all three captured cameras the exposed masks are identical: ENTER 1,650,
DRIGHT 1, TREASURE 29 pixels, zero mask differences in each. These three gaps
predate this renderer change. This establishes their regression classification,
not their native correctness or resolution. The full no-culling source snapshot
and all public source hashes remain frozen. A bounded ordinary native route
then reaches nearby ENTER without position/camera injection and exits cleanly
at original tick 1,859, camera (-16.3970737,8.72930908,139.582169), yaw
-0.0151652424, pitch 0. The last twelve native frame captures show clouds above
the pyramid through the opening. These are nearby views with a different
viewport/camera, not pixel parity at the portable pose.


## Authored sky link — corrected and verified

Temple's complete missing-POR inventory has exactly one entry: ENTER up → BOB.
It has no shared room-boundary rectangle either. The renderer discarded that
explicit link. A render-only expansion now traverses such a supplied no-window link
conservatively from the eye using the existing portal walker. It follows
authored links with cycle/depth/capacity bounds. The common activation walker
retains its earlier source and context without a new mode flag. Logical visibility,
activation and legacy absent-POR fallback behavior retain their existing rules.
No asset conversion, data fields or save format changed.

The expanded synthetic visibility regression asserts the no-window render
link, unchanged logical activation and unchanged absent-POR behavior. It passes
under undefined-behavior sanitization; the old walker fails the new assertion.
All 102 host tests pass with final source `0727258`; the fixture also covers
a no-window cycle, deduplication and a one-room output capacity.

The actual ordinary-input ROM (`diagnostics/temple-sky-20261121-1`) reproduces
the identical frame-945 camera and fills all **1,650** former background pixels
with the authored sky: **zero** exposed pixels remain in that image. The
2,001-state bounded trace is identical to the preceding main route. The actual
after image was inspected. The two smaller main-route gaps and the separate
turn-sweep gap remain open; this is a bounded ENTER correction.

The first combined sky validation (`temple-sky-source-20261121-1`, source
`9da9b86`) passes all seven baselines, conversion, render and memory gates,
then **fails** early local performance at **29.854511 fps**. The source stayed
frozen; full AV/controls/save/capture/bar stages did not start. A fresh run of
the exact production ROM reproduces the same elapsed time; the preceding
look/culling ROM reproduces **30.545586 fps**. Both failed and passing outputs
are retained, not replaced.

Profiling instrumentation changes code placement: instrumented old/new cases
both measure about 29.82 fps, with 1,832,368 / 1,856,345 instruction-cache
misses. Those counters do not isolate the production slowdown's cause. The
final implementation moves the render-only expansion out of the common
recursive walker, avoiding a new context flag. The compiler also outlines the
shared-boundary helper; its recursive-walker object section shrinks from
2,176 to 1,568 bytes. The visible-context initializer and logical entry object
sections are byte-identical. No padding or unused implementation is retained.
Production early performance recovers to **30.543079 fps** in a fresh actual
ROM test. This is an early-window pass, not a full smoothness claim.

The separated implementation also replays the 2,001-state bounded ENTER route
with **all 38 actual images pixel-identical** to the initial sky correction.
Frame 945 still has zero exposed pixels and its actual after image was
inspected. Private sources match their frozen snapshot.

Final serial validation is now
`diagnostics/temple-sky-source-20261121-2/validate.sh`, frozen at `0727258` with
616 public source hashes and separate private main/bar capture snapshots.
Session 71656 runs baseline/render/memory/local gates, full Temple AV,
controls/media, older earned Pak, wider main captures and moving-bar glance.
The final-source core runtime gates now pass: all seven baselines, render,
memory and early/steady **30.543079 / 31.255313 fps**. Full Temple has **26,529
exact states**, **13,483 submitted = completed frames**, **31.258290 fps** and
**6,277,120 bytes**. Actual AI: 13,876,736 frames, peak 18,662, RMS 1,708.306,
zero clips/underruns/audited-cache mismatches. All four opening/enemy/boss/exit
PNGs and both ordinary glance PNGs were inspected. Worst draw is **61.158 ms**
at input 16,608; the passing average does not establish smooth play.

Final-source controls/menu/media cases pass, including +1.570796371 and
-0.439822584 glance assertions. The older earned-Pak reader matches all 2,529
states with clean audio and identical old/copied media bytes. The serial conductor finishes successfully, with all 616 public source hashes
and both private capture-engine snapshots unchanged.

All **514 main-route images** were reviewed in eleven sheets. Actual camera
metadata matches the preceding look/culling run in every pair; the only changed
pixels are the **1,650** former ENTER clear pixels, now sky. The remaining two
pre-existing gaps total **30 pixels** (DRIGHT 1, TREASURE 29). All **233 moving-bar
images** were reviewed in five sheets, with zero exposed background and pixels
identical to the earlier glance component. The bar logs do not separately record
camera metadata, so no independent metadata-match claim is made there. Its
**17,688 states** match and it finishes attached, with three lives and centered
pitch.

The separate full secret-loop replay (`diagnostics/temple-sky-side-20261121-1`)
also passes: **21,922 exact states**, three lives, no deaths, 8,200 points and
clean audio (11,153,408 AI frames, peak 26,126, RMS 1,492.0869, zero clips,
underruns and audited-cache mismatches). All **246 actual images** were reviewed
in six sheets, with **zero exposed magenta pixels**. This fixture uses ordinary
simulated inputs plus identified camera-only inspection views; it does not
inject the simulated player into rooms. Public and private source hashes match.
The 246 frame-ID pairs differ in 110 images from the earlier unculled render.
A large opaque cover in AC frame 9740 is removed, revealing the room; actual
before/after PNGs were inspected. Other altered images retain visible room and
model surfaces in the bounded review. Counts and image differences do not prove
all native surface identities, continuous play or every interaction. The full
side-loop diagnostic supplies no new performance claim.

The main and side routes together visit 30 of 34 room records; BETTY/BOB/SUE are
backdrops and PRELOAD's staging role remains a data-based inference. Room
visitation does not prove every treasure, puzzle or camera view. Candidate 12 is packaged and GUI-checked; owner acceptance and full N5 stay
open.

A separate source-ray classification of the two smaller earlier main gaps
finds a front-facing DRIGHT surface at the one exposed pixel (269,47), in both
source and packed triangles. All 29 TREASURE pixels lie on row 217, x=91..119,
and their rays hit no source or packed room triangle. Both remain open; that
classification does not establish native appearance or a correction.

## Limits and next-loop lessons

Initial automatic pitch, the thin gap, AC's differing rotating-pearl reward,
local hitches, unscripted/native fidelity, physical controls/listening and owner
completion remain open. The earlier candidate-11 launcher movement claim is
corrected: its log has no live-input event, and neutral descent reaches NGCAVE.
That launch proves rendering/shutdown, not keyboard response.

- Test that declared input actions reach behavior, including hold/release.
- Verify surface identity/occlusion as well as coverage and temporal frames.
- Classify exposed pixels against source geometry and native rendering before
  choosing a correction.
- Require actual input telemetry before attributing passive movement to a GUI
  key attempt. Physical input retains its own evidence status.

## Private candidate 12

`build/n64/playtests/temple-polish-20261121-12/Launch Temple.command`, also
linked from the root workspace's ignored playtests directory. The package is
built from clean `988ffa14685c0ee9b3e1425c736bd5998a9bfac5`, containing runtime
`0727258`. All **578** package source hashes match committed blobs and the
current source. Its **4,915,200-byte** ROM SHA-256 is
`031f452769c3e89f415de0627849c9754bd29c4e6e55637f94bdab5fcf5247a8`.

Finder opens the generated launcher; the exact package ROM renders NGCAVE on
first launch without reload. Its Tools menu writes an actual screenshot into
the isolated screenshot folder. The first Quit unloads the ROM; a second Quit
closes the remaining base window, then CUA confirms ares stopped and the owned
PID is absent. No numeric child exit status is claimed. No gameplay key input
was attempted; passive descent reaches NGCAVE. The private launch report,
source verification, manifest, guide and screenshot retain the observations.
Physical input/listening and owner completion remain open. Earlier packages,
profiles and saves are preserved.
