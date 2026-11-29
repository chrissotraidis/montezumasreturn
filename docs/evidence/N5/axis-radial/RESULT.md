# Vertical axis-radial acceleration

Status: IN PROGRESS. Native field/C comparison, normal FUNNEL return, full
T2 ROM, earned Pak and shared Temple AV passed before the performance correction
below. The final core has 85 passing host tests and a passing N64 differential
query test; full final-core regressions are pending.
This is a component within the continuing full-game N5 goal.

## Behavior and representation

The source FUNNEL field is a vertical axis-radial acceleration zone. Its
zero rotation/unit scale and axis `(0,1,0)` are now admitted; other
axes, rotated/scaled frames and radial velocity profiles fail explicitly.
Constant acceleration and inverse-radius falloff share the observed inner
zero-force cutoff. The authored direction property is not an extra axial
acceleration in this profile.

The existing 44-byte zone record retains its layout. Tags 0/1 preserve their
directional velocity/acceleration meanings. Tags 2/3 represent constant /
falloff vertical radial acceleration. The vector slot holds the world axis
origin, the scalar holds authored magnitude, and bounds remain a world box.
The radial offset is horizontal, so the origin's vertical coordinate does
not affect force. Below squared radius 0.1 the contribution is zero; outside
the box it is zero. Otherwise scale is magnitude/radius (constant) or
magnitude/radius-squared (falloff); multiplying the horizontal offset and
mass gives force. Existing directional expressions retain their operation
order. Room force is separate from the passive gravity/contact force used
by friction.

A source inventory of top-level placed objects across RAT resources (not
verified level participation; nested/factory templates excluded) finds 58 fields: 40 directional acceleration, 15 directional velocity and
three axis-radial acceleration objects. FUNNEL and FLINGY's GONE2 use the
constant profile; REC's BALLYUP uses falloff. Only FUNNEL has normal gameplay
proof in this slice; scalar falloff proof does not establish those levels.
The private top-level inventory is `build/n64/inventory/force-zones-campaign-20261119-1.json`.
A subsequent recursive inventory also includes body children and factory
products: 68 fields total, adding ten point-radial acceleration fields (seven
inside factory templates). None of those point fields is in T2. Their full
participation remains open; see `force-zones-nested-campaign-20261119-1.json`
in the same inventory directory.

Only `level.bin` and `saveid.bin` change in T2. The level file grows 48 bytes
(one 44-byte zone plus alignment). T2 ID becomes `d8edf224`; old T2 saves are
intentionally incompatible with changed static physics. Two exports' binary
bundles match exactly. All 105 staged Temple files match the previous hashes,
retaining ID `ddb9f046`. A fresh four-room T2X export retains ID `6fd90909`.
No source disc/extraction was changed. Only new C,
metadata conversion and read-only observations enter source control;
original-derived study output remains ignored under `local/`.

## Native observations and C comparison

`build/n64/ref/funnel-native-axis-20261119-1` observes the original axis-radial
evaluator after forwarding each unchanged call. Its private feedback fixture
recompiles only the evaluator's dispatch member; it leaves the GUI binary and
standard archive untouched. Bounds select the existing ordinary controller
route through FUNNEL. There are **318** evaluations for Max (mass 100):
**100 zero-force**, **218 active**. Zero-force samples approach squared radius
0.09658; nonzero samples start near 0.10053. Active force is inward and has
magnitude 1,000, with no vertical or impulse contribution.

`funnel-native-axis-20261119-3` adds 36 scalar oracle cases, on a cloned CPU
and backed-up unused guest-stack scratch. It calls the original scalar helper
with adjacent float32 values around 0.1, zero, positive/negative magnitudes
and both falloff modes. The native return accepts the float32 representation
of 0.1 and its successor; its predecessor is rejected. Both scale formulas
pass. All **9,771 campaign rows** match the run without synthetic queries
except wall `elapsed_ms`, and the 318-row evaluator CSV is byte-identical.
The scratch and CPU probes do not change the live field/body state.

The production C helper is exercised through `force_field_probe.c` and
`check_axis_radial.py`: all 318 native evaluations pass with maximum vector
force error **0.000137296** (tolerance 0.0005), and all 36 scalar cases have
zero printed error. A retained 0.9-magnitude negative control is rejected
with about 100 units of force error. Reports live in
`build/n64/inventory/funnel-production-force-fit-20261119-1.json` and
`funnel-axis-oracle-parity-20261119-1.json`.

The first vector-only fit could not isolate field force because the retained
integrator input already contains upstream contributions. Direct evaluator
observation changed the diagnostic scope. Earlier trimmed native fixtures
omitted platform/hammer telemetry and stopped; using the established native
wrapper's complete configuration passes. The first synthetic query supplied
a zero guest return and tripped the runtime's RET guard; the corrected probe
reuses the observed valid continuation. Failed artifacts remain retained and
are not counted as passes.

## Ordinary FUNNEL component

`build/n64/level-runs/t2-axis-radial-20261119-2` passes normal entry through
both guard keys and FUNNEL's return launch to MCEAST: **16,855 exact states**,
84,275 target rows, matching swimming/orientation/vitals and inventory,
six host restores and an actual airborne bumper restore at tick 16,735.
The current score is 10,500 / eleven treasures / three hats / no deaths.
The prior checker required 11,000 and had host snapshots before the new
launch time. Explicit current expected score and post-launch host snapshots
fix that checker scope; host CSV, input tape and ROM are byte-identical to
the initial run, whose failed checker verdict remains retained.

All **54 actual PNGs** were visually inspected. Audio has 10,206,720 frames,
peak 15,447, RMS 1,361.2931, zero clips/underruns, and no mismatches in the
retained cache audit. The return's texture triggers remain unimplemented.
Native's full-route checkpoint differs in collected pearls/health/timing;
this is not whole-scene native state parity.

## Full-route controller investigation

The changed arrival phase exposed a full-fixture weakness on the BOOJUMP
pads. The first attempt treated a rebound at z≈46.98 as a second-pad landing;
a new position guard correctly rejects that. Waiting for the observed support
position alone still rebounded. Replaying the accepted controller tape with
path poses showed that the successful takeoff had northward speed about
3.54, while the failed approach crossed the position threshold while still
being carried south. The fixture now observes the approach phase on the
static ledge, transfers during the first support's ascent, and requires
northward run-up as well as position before jumping. Both pads must be
visited; a long jump that bypasses the second does not satisfy this fixture.

`build/n64/diagnostics/t2-axis-full-host-20261119-4` reaches the authored exit
with **34,841 states**, 19,000 points / 23 treasures / one life / two deaths /
0.0106 health. Earlier failed attempts 1–3 and the accepted-tape pose replay
are retained. The actual full ROM proof below independently checks the same normal inputs.
The new snapshot selection explicitly covers ENDOR rope 0 (27,392), moving
CONVOY (31,357), and mixed living/dead skulls (32,681 / 32,696), alongside
earlier water/path states (1,450 / 10,400).

## Full current T2 ROM

`build/n64/level-runs/t2-axis-full-20261119-1` passes **34,841 exact states**,
18,921 matching lifecycle rows / all fourteen factory products / zero rejected
productions, 14,820 platform rows and the complete appearance/rope/door checks.
Actual 11,706-byte restores pass attached to the rope at 27,392, riding CONVOY
at 31,357, and after the first placed skull dies at 32,676 (two living / one
dead). The six host restores include both later mixed-boss observations.
All 29 observed boss health rows cover 26 distinct host changes within their
printed-precision tolerance; deaths are SKB0 32,676, SKB1 33,352, SKB2 33,400.
The final state is T2DOWN/state 4, 19,000 points / 23 treasures / one life /
two deaths / 0.0106 health, at stage 780.356323 seconds.

All **172 actual PNG contents** are verified: nineteen match inspected views,
and 153 new images were inspected in thirteen sheets. Seven black-background
skull views are explicit factory inspection cameras outside room geometry,
not ordinary player views; all normal fight/exit views render clearly. The
same inspection-camera limits as the earlier full-T2 proof apply. Private
image audit: `build/n64/inventory/t2-axis-full-image-audit-20261119-1.json`.
Audio: 21,372,928 frames, peak 17,697, RMS 1,483.5039, zero clips/underruns and
184,320 cache samples without mismatch. The normal replay ROM is 4,489,216
bytes. Later native combat paths, collected rewards, health and timing differ;
this proof establishes portable host/ROM determinism, not whole-scene native
state parity.

The Pak scripts now select the thirtieth consecutive earned ENDOR rope state
and read the expected asset ID/record length from current evidence. This keeps
the prior component's 26,848 checkpoint while accommodating the current
27,392 checkpoint and changed static bundle. They require the same two-copy
capacity, active rope, generations, sentinel and exact continuation checks.
`t2-axis-pak-20261119-1` passes all 34,841 writer states and 7,450 exact
states in each fresh newest/corrupt-newest fallback process. Two physical
11,706-byte / 46-page notes have generations 1/2 and flags 15. Each mode
checks an unrelated 512-byte note twice; readers preserve their Pak images.
Image SHA-256: `224e47869473a203f82b63d4dc345f23042b4b6953a41cf0861dbf6bc66068b5`.
All 38 PNG contents are verified (36 matches / two new inspected rope views).
Writer audio: 18,065,920 frames / peak 17,646 / RMS 1,530.4051. Newest reader:
4,060,672 / 17,573 / 1,754.566. Fallback: 4,050,944 / 17,906 / 1,758.1422.
All have zero clips/underruns/cache mismatches, auditing 61,440 / 46,080 /
46,080 cache samples. The unprofiled two-write/reset/load pause is
2,747,157 emulated microseconds. Save-inclusive AV and final regressions
are pending.

## Shared Temple regression

`build/n64/campaign/t1-axis-radial-av-20261119-1` passes 26,529 exact states,
native event order, regeneration, animation, residency, music/effect bindings
and all 13,483 submitted/completed frames. The tape and host CSV are
byte-identical to the accepted cadence baseline. Completion takes
437.588987 emulated seconds: **30.8120186 completed fps**, conservative peak
**5,666,816 bytes**, including the 65,536-byte stack reservation. All four
AV PNGs match inspected contents; four actual AI windows pass. Audio:
14,076,416 frames, peak 18,512, RMS 1,698.8306, zero clips/underruns and
30,720 cache samples without mismatch. Busy-counter timing is unsupported;
1 ms statistical activity and local hitches retain the profiling limits.

84 tests pass in `build/n64/diagnostics/axis-radial-suite-final-20261119-2.log`.
Focused tests cover radial magnitude/falloff/inner cutoff/bounds, adjacent
float boundaries, legacy directional wire bytes and unsupported/nonfinite
conversion profiles. Full current T2 Pak/AV and final documentation are pending; full campaign/alternate/bonus/assembly/ending and hardware gates
remain open.


## Timing regression and conservative contact optimization

The first canonical baseline (`axis-radial-baseline-20261119-1`) passes all
seven ROM boot/gameplay checks and N3's five routes, but **fails** the N2b
worst-frame gate: 33.613 ms exceeds two NTSC fields (about 33.430 ms).
An isolated rebuild of merge `390328b`, with identical assets and toolchain,
passes at 32.854 ms with byte-identical player telemetry. Moving radial math
out of the directional hot path still measures 33.530 ms; it does not resolve
the failure. The evidence remains under
`build/n64/diagnostics/axis-n2b-isolation-20261119-1` and
`axis-cold-n2b-20261119-1`. Closest-point machine code is identical; measured
extra time is in triangle queries, without a changed player trajectory.

The final query first rejects squared distances above a deliberately padded
squared radius (`reach * reach * 1.000004`). Near the boundary and for every
contact it retains the original square root, comparison, normal and callback
order. This avoids square roots for clearly distant triangles without changing
the accepted contact test. A focused N2b rerun passes at 33.376 ms
(`axis-sweep-n2b-20261119-1`); the full unchanged gates are being rerun.

The independent pre-optimization reference query and production query agree
on all **262,144** synthetic cases, including adjacent float boundaries,
near-boundary contacts, six plane orientations, multiple radii and callback
order. The actual N64 FPU run produces **183,780 contacts / zero mismatches**:
`build/n64/diagnostics/axis-query-rom-20261119-2/ares/log.txt`.
All **85** host tests pass in `axis-final-tests-20261119-1.log`.
Earlier gameplay/AV metrics above describe the pre-optimization binary until
explicit final-core runs below supersede them; they are not timing evidence
for this new binary. The full-game goal remains open.

The deliberately incorrect 0.9 squared-radius negative control rejects valid
contacts in **54,486** cases and exits unsuccessfully. The current production
force helper is also rechecked against the public workflow's retained 318/36
native observations and passes unchanged tolerances. Private reports:
`build/n64/diagnostics/axis-query-negative-20261120-1/result.json` and
`force-fit.json`. The full canonical final-core baseline passes all seven
ROMs, all three gated walks and N3 5/5 at
`build/n64/runs/axis-radial-final-baseline-20261119-2`; N2b repeats
33.376 ms. N4 walk timing remains diagnostic-only (36.946 ms average /
57.828 ms worst), not evidence of a 30 fps pass.


## Visual defect investigation (20 November)

The owner reports overlapping textures and black surfaces flickering in the
preview. Full route/state checks and inspected still frames do not establish
temporal rendering correctness. Acceptance/merge is held while this report
is reproduced and diagnosed. Fresh live Temple screenshots were taken through
CUA. A private source snapshot adds 25-tick screenshots over the first 3,000
normal-input ticks and enables the RDP validator:
`build/n64/diagnostics/temple-texture-investigation-20261120-1`.
This changes diagnostic capture cadence only; it is not performance evidence.

The queued full regression parent PID 86405 is intentionally SIGSTOP-held
between commands; its current Temple child finishes normally. After the
rendering investigation, use SIGCONT on that verified owned parent to resume
its remaining commands, or terminate it intentionally and retain its exit.
The Temple AV run `t1-axis-final-av-20261120-1` overlaps compilation of the
visual diagnostic near its end and must not be presented as an isolated final
performance run. The isolated canonical seven-ROM baseline remains passing.


### Reproduced opening renderer failure

The private normal-input Temple prefix captures 122 actual frames with the
RDP validator enabled. Frames 130–169 show large black regions while falling
through CANNY; geometry appears upon entering FUNNEL. A magenta-clear control
replaces those regions with magenta. At frame 143 the 320×205 cropped region
has 54,288 magenta pixels (out of 65,600): a missing-surface defect, not an
acceptable low-resolution texture approximation. Both CANNY and FUNNEL are in
the submitted visible list. Original-mesh ray queries intersect source faces
at affected screen samples, so the regions cannot be dismissed as an empty
source scene. This is **FAIL** for current ordinary-view rendering.

Direct room submission without cached draw lists is pixel-identical at the
failing frame. Disabling alpha comparison and reducing the clipping guard
band also retain the defect. These are diagnostic controls, not fixes. The
RDP validator reports no RDP command errors in the captured prefix; VI timing
warnings occur in this deliberately slow diagnostic and do not establish a
cause. Retained source snapshots, logs and screenshots are under
`build/n64/diagnostics/temple-texture-{investigation,background,direct,alpha,clip}-20261120-1`.
Original-mesh ray report: `build/n64/inventory/temple-opening-rays-20261120-1.json`.
Depth/projection controls are next. No rendering fix or visual acceptance is
claimed. Historical inspected stills above do not prove temporal rendering
correctness, and route completion does not override this visible failure.
