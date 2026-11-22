# Temple automatic camera target

Verified source slice, 21 November 2026. Branch `codex/n64-temple-camera`, based on
merged `3459cd7`; verified source commit `2edba15`. Candidate 13 is packaged
from that clean source and GUI-checked. Runtime, control, framebuffer and save
checks pass. Candidate 12 and older saves remain preserved. This is not
polished-level acceptance or full N5 completion.

## Independent observations

Ordinary native inputs cover neutral, early Up, Down and late Up during the
opening fall, followed by a release. Four cases have 159 aligned key-driven
samples each: native tick t maps to portable post-input tick t+1, excluding the
native closure row. Player coordinates match exactly. The former stateless
camera differs by up to pi/2. The corrected source differs by at most 0.000004
radians, including seven snapshot/restart/load operations per case.

A private read-only observer also records the native automatic target and
contacts; original guest execution is forwarded unchanged. The target remains
-pi/2 when downward speed is only 0.333 or 2 units/s, and manual Up/release does
not replace it. A normal short Ctrl jump remains level through its apex and
slow descent; jump plus Up returns level after release. The first purported
jump experiment used PC Space (kick), so it is preserved as a kick observation
and was repeated with Ctrl. N64 playtest Space still maps to Jump.

Longer neutral/jump cases retain an existing contact mismatch (up to 0.777802
units and 1.186264 radians during the funnel descent). The same mismatch occurs
in the pre-change build. The first 159 samples agree; ticks 800–1099 match view
within 0.0000005 radians. These are bounded camera observations, not full native
movement or appearance parity.

## Rejected hypotheses and current implementation

An initial persistent-target prototype reset only on contact/water/rope and
initialized every spawn downward. Full host Temple completed with 12,700
points but failed native eagle kill order. Its downward target also leaked
across an accepted near-surface jump and a level checkpoint respawn. That
failure is retained; the validator stopped before building a full-route ROM.

A second hypothesis cleared the target on any upward velocity. It restored
host event order, but a new native full-route observation refuted it: the drum
bounces upward near 15 units/s while retaining target -pi/2, through repeated
bounces. This hypothesis was discarded. The observer reached SEEYA with
12,700 points, but the close-on-stop diagnostic ended before its native exit
verifier accepted the transition; it supplies camera observations, not a fresh
successful native exit proof.

The current source initializes from supplied pitch, clears on accepted jump,
contact/water/rope, and retains the target across other airborne impulses.
Main host Temple preserves every player position, velocity and yaw from the
previous accepted source. Only 61 opening and 434 drum camera samples change.
All 28 room transitions, 14 score changes, four native-ordered kills, life loss
and 12,700-point completion pass. New snapshot feature bit 16 stores the target
independently of manual camera pitch; old records use their former stateless
rule. Backward reading cannot recover information older records never stored.

## Verification and private reproduction

All 102 host tests pass, including slow opening glance/release, short-jump
level view, retained airborne impulse target, level spawn and synthetic save
round-trip/legacy/corruption checks. A near-surface jump regression passes on
the fix and fails the rejected first prototype; a final full 102-test run passes.
Seven baseline ROMs, N3's accepted routes
5/5, rendering/memory and production early/steady windows pass at
30.550652 / 31.255216 fps. The older whole-trace diagnostic remains 63/125.

The full paced AV ROM passes 26,529 exact host/ROM states, native room/score/
kill/life/completion ordering and all 13,483 submitted/completed frames.
It measures 31.2582239 fps and a recorder/stack-inclusive 6,281,216-byte peak
within 8 MiB. AI counters: 13,876,736 frames, peak 18,653, RMS 1,710.9854,
zero clipping, underruns or audited cache mismatches. All four actual retained
AV images (opening/enemy/boss/exit) were inspected. Worst draw remains
61.177 ms at input 16,608; a passing average does not remove that hitch.
Compared with the prior accepted host run, every serialized trace field is
identical except 495 pitch samples (61 CANNY, 434 DRUM).

The initial control run stops at its old glance assertion: a 50-tick hold
(0.8 s) cannot traverse from -pi/2 to +pi/2 at pi radians/s. The fixture now
starts Up at tick 680, retaining its existing final-angle assertions and Down
sequence. The final control/media suite passes: Up +1.570796371 and Down
-0.439822584 radians, with all three earlier seam poses unchanged and no clear
pixels. Both actual glance images were inspected, including the authored sky when
looking up. The only gameplay test change after the full AV run is one line
inside MR64_CONTROL_PROBE; production runtime core sources remain hash-identical.
The package guide wording was also updated to describe the current camera,
known limits and save compatibility.
The new earned Pak checkpoint writes 13,853 bytes (one additional byte),
resets/loads and completes Temple with all 26,529 states matching. A fresh
process resumes all 2,529 remaining states exactly. The older earned Pak also
resumes all 2,529 states with clean audio; its private copy remains byte-identical
(SHA-256 dc09428cef083b7cf3f4fbfa48ebfdf562ca180b113c4a25b37f2c7badadaceb).
The new Pak copy also stays unchanged across its reader. Actual save I/O is
synchronous (1.720 seconds measured); this is not a no-pause save claim.

Four ordinary-input camera ROM components each match all 160 host states.
At two points in each, the probe writes earned state, restarts, deliberately
flips only the camera-target boolean, then loads and checks the full serialized
state. This camera-state fault test is separate from the normal gameplay route.
All 76 actual sampled opening images were reviewed (19 per case), with zero
magenta clear pixels. Every captured view matches its host yaw/pitch within
0.000002 radians and derived eye within 0.00002 units (six-decimal position
telemetry). Full main capture also matches all 26,529 states. All 529 actual images were
reviewed across twelve sheets. Of 514 prior sampled ticks, 503 images and their
camera metadata are identical; eleven change only at changed camera poses
(two opening and nine drum views). Fifteen extra opening images extend coverage.
All 529 view records agree with the host within the same stated tolerances.
The two prior gaps remain: one pixel in DRIGHT (trace tick 12,986) and 29 in
TREASURE (trace tick 26,077). No new exposed background appears in these samples.
These are sampled views, not a continuous full-route pixel proof.

The full secret loop is rechecked because camera-based activation can affect
moving objects. Its key/dt recording is byte-identical to the accepted version;
21,922 host states differ only in 61 opening pitch samples, including four
snapshot/restart/load operations. The ROM matches all 21,922 states and returns
to SECROT with three lives, no deaths and 8,200 points. All 246 actual normal/
labelled camera-inspection images were reviewed across six sheets, with zero
exposed background. Only the opening image changes; the other 245 are pixel-
identical. AI counters are clean (11,126,272 frames, peak 21,098, RMS 1,495.8548).
The existing native reward/contact/AI differences remain open. This instrumented
side run supplies no additional performance or physical-input claim.

Recompiling the production AV test object through its ROM target produces an
object byte-identical to the tested one after the control-fixture adjustment.
The packaging text change affects only its generated guide.

Private run roots under `build/n64/diagnostics/`:

- `temple-camera-20261121-1`: four ordinary native input cases.
- `temple-camera-20261121-2`: read-only observer, target transitions and corrected
  Ctrl jump cases. Native observer addresses and translated artifacts remain private.
- `temple-camera-20261121-3`: first prototype and before/after baseline comparison.
- `temple-camera-20261121-4`: first source, passing baseline/performance checks,
  then the failed main host kill-order check. No full AV ROM ran there.
- `temple-camera-20261121-5`: rejected upward reset and new native drum evidence.
- `temple-camera-20261121-6`: current frozen source, seven host input cases with
  snapshots, native comparison, main event-order proof and completed validation.

`temple-camera-20261121-6/validate.sh` passes the baseline/full paced AV ROM
then stops at the stale control hold-duration assertion. `finish.sh` passes
final controls under label 7, then stops before any Pak ROM because SDKROOT
was omitted for the host linker. Both failures are retained. The corrected
`finish-saves-captures.sh` passes the new Pak under label 8, old-Pak reader and
all camera/main framebuffer probes. `temple-camera-side-20261121-1/run.sh`
passes the full secret-loop ROM. No failed run is relabelled as passing.
Capture copies add logging, magenta clear and capture requests; controller
controller inputs carry no authored player positions; snapshot probes restore
the actual earned state. The terminal logs, parity reports, source hashes and
image-review verdicts record the verified stages.

Remaining Temple requirements include small surface gaps, contact/AI/native
appearance differences, local draw hitches, physical controls/listening and
owner acceptance. Full N5 campaign/bonus/progression/hardware requirements
remain open; later-level expansion is deferred during Temple polish.


## Candidate 13 package and launcher

`build/n64/playtests/temple-polish-20261121-13/Launch Temple.command` launches the
new private owner build. The package records clean source `2edba15`; all 578
source files match committed blobs and the current worktree. Its 4,915,200-byte
ROM has SHA-256 fb9105bf81af1e290445f30bf56e3a942e3b60a88bbb3ecb5910d47aeaae1c27.
The package and root shortcut stay ignored; no game data or ROM is published.

Finder opened the launcher while ares was stopped. The visible ares window URL
identifies this exact ROM, and its first launch renders NGCAVE at time 0:29,
score 0, three hats and 0/84 treasure, without reload or gameplay-key attempts.
Tools > Capture Screenshot retains a NGCAVE image at time 0:55. The first normal
Quit unloads the ROM, the second closes the remaining base window, and app
inventory confirms ares stopped. No numerical process exit status is claimed.
Private `launch-smoke.json` and `source-verification.json` record that scope.
Physical input, listening and owner completion remain unverified.

The guide describes held W/S, release, current gaps/hitches and one-way save
compatibility. Earlier candidate folders and media are untouched. Full N5
campaign/bonus/progression/ending and hardware requirements remain open.
