# Temple side-loop paths, child frames and code placement

Updated 21 November 2026. Branch `codex/n64-temple-side-loop`, based on merged
candidate-10 source `64f323a`. Full N5 and Temple owner acceptance remain open.
All source/component gates pass. Candidate 11 is packaged and GUI-checked;
candidate 10 and older profiles/saves remain preserved.

## Changes and observed behavior

**Bounded linear paths:** UPWEGO's eleven grab bars stopped at the upper bound.
The original instead wraps them to the bottom and continues upward. Bounded
PATH_LINEAR now wraps unless PATH_END_STOP is set, preserving overshoot and
inclusive endpoints. A reset rebases the root/descendant previous frames before
child clocks advance, preventing a collision/rope sweep through the shaft.
Explicit stops and unbounded paths retain their behavior; no save-format change.

**Default child frames:** JAMES pearls were placed in the unrotated physical
object frame, up to 18.321861 units from their native positions. Default children
now inherit the parent's body rotation/offset. An explicit part callback already
includes that transform and is used directly. Physical event/factory anchors
remain independent. The spurious 750-point JAMES pickup disappears.

**N64 pose-code placement:** the shared-body changes exposed a performance
regression. `MR64_POSE_TEXT` groups the frequently traversed body/bone/curve
functions through the pinned linker's existing plain .text collection. The
N64-only annotation changes placement, with no new cache, allocation, arithmetic,
asset or save codec. Removing its include/annotations restores the previously
verified math source exactly (`production-math-preservation.json`).

## Native and ordinary-input evidence

The actual route is SECROT → SECTOUP → UPWEGO → AC → TOJAMES → JAMES → SECROT.
It uses the lower east passage, grabs/rides a moving bar, releases onto the upper
ledge, jumps from AC's raised ramp to its rail, lands on the far-end platform,
and jumps up the steps and over the JAMES exit lip. No player-state/outcome
injection is used. Earlier northward and premature dismount attempts fail in
both engines; no collision workaround was introduced for those input errors.

- Native `...side-paths...-8/native-1` records 1,610 samples per bar and 20 endpoint
  wraps. An actual bodies_step probe matches 17,699 one-step cases within
  **0.00002 units**, maximum 0.0000115. This is bounded position evidence,
  not a full native trajectory comparison.
- Native `...-32/native-1` independently completes the side loop at SECROT
  (-22.509,-43.838,-131.025), score 7,700. Feedback-only heading normalization
  and native horizontal-rope mode 5 were needed; raw telemetry is untouched.
  Portable traces use mode 4 for any attached rope.
- `...-34/comparison.json` matches all **eleven native pearl positions** after
  the child-frame correction: maximum error **0.000015474**, tolerance 0.00002.
  The handle clock and player trajectories are excluded from this comparison.
- Corrected host `...-35` and actual ROM `...-36` match **21,922 states exactly**,
  return alive with three lives and score 8,200, and have clean audio. The
  remaining 500-point native difference occurs among AC's rotating pearls with
  different clocks/routes; it is open and not classified as a proven defect.
- ROM `...-36` has **246 normal-black-background captures** and matching frozen
  source. All **149 late-route captures** were inspected through five contact
  sheets. TOJAMES, JAMES descent and SECROT return were also inspected at full
  size (frames 10,470 / 10,551 / 11,118). Copied-camera inspection views do not
  alter simulation. This is sampled evidence, not every temporal/camera case. Its zero-magenta
  count is not a surface-coverage check: the background was black. The separate
  502-view main-route diagnostic does clear to magenta and remains valid. The
  follow-up [paired-background check](../temple-temporal/RESULT.md) now passes
  1,150 consecutive frames in five bounded windows, with zero changed/exposed
  pixels. That result does not retroactively turn suffix 36 into a clear-color test.

Private paths above are under `build/n64/diagnostics/temple-side-paths-20261120-N`.
Screenshots, traces, original scripts/data and game-bearing builds stay ignored.

## Combined-source validation

| Check | Result / authoritative output |
| --- | --- |
| Host regression suite | **101 pass**, `build/n64/temple-pose-layout-host-tests.log`; includes wrapping, end stops, overshoot, descendant rebasing, child rotation/offset, scale-independent spacing and explicit bone attachments. |
| Production early / steady windows | **31.244054 / 31.259683 fps**; all 156 / 500 frames complete and queues drain. `campaign/temple-pose-layout-local-20261120-1/{early,idle}.json`. |
| Full Temple ROM and native event order | **26,529 exact states**, final 12,700 points; `campaign/temple-side-loop-av-20261120-1`. The same state rows match candidate 10. |
| Completed full-run frames / memory | **13,483 submitted = completed**, **31.258239 fps**, conservative **6,277,120 / 8,388,608 bytes** including recorder/stack reservation. `profile.json`. |
| Main AV | Four inspected opening/enemy/boss/exit PNGs and actual AI windows. 13,876,736 mixed audio frames, peak 18,951, RMS 1,709.0162, zero clips/underruns/cache mismatches. `audio-counters.json`, `captures.json`. |
| Conversion and baseline ROMs | Fourteen core bundles plus optional bundles/music/effects repeat; all seven ROMs and five N3 routes pass. Walking fixtures report no fall-through. `runs/temple-side-loop-baseline-20261120-1`. |
| Rendering / memory | Clipping, per-instance matrices, HUD state/pixels, adjacent-room precision/projection and transient allocation checks pass under the same baseline label. |
| Menus and media fixtures | Scripted pad pause/restart and Pak missing/full/corrupt-generation/sentinel cases pass. `campaign/temple-side-loop-controls-20261120-1`. Physical input is separate. |
| Older earned Pak | **2,529 exact continuation states**, clean audio, media bytes unchanged. `...side-loop-source.../old-reboot-{parity,audio}.json`. |
| Main visual regression | **502 pixel-identical full 320×240 views**, zero exposed magenta, **316 frozen source hashes** match. `...side-loop-source.../final-verification.json`. |
| Paced complete side-loop component | **Pass:** 21,922 exact states, 11,179 completed frames at **31.258962 fps**, **4,343,808 bytes**, clean audio; `temple-side-paths-20261121-38/component-verification.json`. |

Campaign/run paths in the table are under `build/n64/`. The source audit is
`build/n64/diagnostics/temple-side-loop-source-20261120-1/validate.sh`; its frozen
engine plus capture-only harness is retained separately. Source commit 54ab0e2
and consolidated controller commit c63cbcb are in [PR #68](https://github.com/chrissotraidis/montezumasreturn/pull/68).
Candidate 11 packages clean c63cbcb; all 577 source hashes and the ROM hash match.
Its Finder launcher displays CANNY/NGCAVE on first launch without reload and
reaches NGCAVE during the automated Up attempt. Its log has no live-input event,
so that movement does not establish keyboard response. Injected Return does not
demonstrate pause. Normal menu
quit unloads the ROM and CUA confirms ares stopped; numeric exit and physical
input/listening are unverified. Private manifest/launch-smoke.json record details.
Worst main draw submission remains **57.884 ms**;
a passing average does not prove hitch-free play.

## Cache diagnosis and rejected approaches

The pinned SDK's EMUX API exposes emulated cache counters in Homebrew Mode;
its semantics are documented by ares v148's [implementation](https://github.com/ares-emulator/ares/blob/v148/ares/n64/cpu/emux.cpp)
and [CPU cache code](https://github.com/ares-emulator/ares/blob/v148/ares/n64/cpu/cpu.hpp).
The installed emulator and SDK were not modified. An unmodified private v148
checkout at `local/n64/ares-profiler-20261120-1` pins revision
`0aafd85789215e84e1e43415c07d4c88461b7899` for inspection.

| Instrumented early-window variant | Instruction-cache misses | fps |
| --- | ---: | ---: |
| Current source, separate functions | 2,314,907 | 29.180149 |
| Candidate-10 body source | 1,935,541 | 30.524534 |
| Correctly grouped pose functions | 1,824,346 | 30.532043 |

These probes themselves shift code placement; production results are measured
separately above. Diagnostics and manifests are in `temple-emux-cache-20261120-2/3/5`.
The preliminary suffix 4 used a wrong substring match for pose; suffix 5 fixes
that before adoption. The final hot chain spans about 12 KiB. No padding or
unused legacy implementation is retained to make a gate pass.

Other private diagnostics ruled out rotation/sample-cache expansion, animation
key reuse, a cross-pass world-node cache, binary key search and aligned reads.
For example, 128/256/512 sample slots all produce 4,109 hits / 9,867 misses with
no fps gain. Binary search makes 38,065 comparisons versus 37,321 for linear.
A 512-entry scalar census finds too little reusable sine/acos work before lookup
cost. Those approaches were rejected; their logs/analysis remain private.

## Remaining acceptance

The first paced setup (`...side-paths...-37`) correctly failed its strict frame
completion assertion: the factory diagnostic adds inspection draws outside the
profiled gameplay draw counter. The fresh `temple-side-paths-20261121-38` uses
the standard gameplay profile and only substitutes a side-return completion
assertion. The game code and strict completion assertion are unchanged. This
corrected run passes every component check: all 11,179 submitted frames complete,
no uncounted inspection draws or retained waits, 31.258962 fps, 4,343,808 bytes,
and all 21,922 state rows match. Audio has 11,453,952 frames and zero clips,
underruns or cache mismatches. The separate main Temple checker remains unchanged.
Physical keyboard/controller feel, listening, owner completion, continuous
turning/transition coverage and native interaction approximations remain open.
The four isolated resource/background records are not ordinary traversal proof:
BETTY/BOB/SUE appear to be sky planes; PRELOAD has 35 overlapped origin objects
(two models and 33 point sounds) and no authored links, suggesting resource
staging. These role descriptions are inferences from the data.

Full-game N5 remains the active objective. Temple evidence does not establish
later campaign/bonus coverage, secondary-emulator compatibility or physical
hardware results. Later campaign expansion remains behind this Temple playtest
milestone. Candidate 10 and all earlier saves are preserved.

## Reproducible controllers

The independent ordinary-input fixtures are now
`scripts/fixtures/temple_side_loop_n64.py` (portable feedback) and
`scripts/fixtures/temple_side_loop.py` (original-game feedback). They replace the
private multi-file scratch inheritance chain. The consolidated portable fixture
produces a **byte-identical key/dt recording and 21,922 exact host states**;
the native controller class AST is unchanged apart from its name. Evidence:
`build/n64/diagnostics/temple-side-loop-repro-20261121-2/verification.json`.
The first consolidation failed its import due to a missing fragment separator;
that setup failure is retained in suffix 1 and was corrected before adoption.

For portable reproduction, use `n64/tools/sim_feedback.py` with
`fixtures.temple_side_loop_n64`, the canonical opening selected by
`mr64_campaign_opening` through input 10,000, and the restored native dt trace
`build/n64/ref/temple-complete-1/campaign.csv`. For the original feedback runner,
use clock-step 8, 450 seconds, the secret-guard/gem entity IDs and anonymous
UPWEGO/AC/TOJAMES/JAMES observations as in the retained native-32 reference.
Game data and recordings are still private inputs; the fixtures contain no assets.
