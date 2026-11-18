# Native KIP curves and clip transitions

Status: **PASSED for the sampler/transition slice; N4 remains partial.**
Source `6b7782e` (curve correction and observer) and `f76102e` (transitions
and snapshot version 4), based on PR #35 (`4c40b87`). MacBook Air M2,
macOS 27.2.1, ares 148; pinned libdragon/Tiny3D. Disc SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All original/derived data, translations, ROMs, traces and screenshots remain
in ignored private directories. No original code or generated output was copied.

## Discovery and behavior

The earlier Python/C sampler comparison shared an incorrect shortest-arc
assumption. The original KIP spline preserves the signs of its authored
quaternion controls. Changing a control's hemisphere changes the curve even
though the endpoint describes the same orientation. A native GERUN joint
comparison exposed a matrix-component error of 1.443262 after accounting
for native row-vector versus portable column-vector conventions.

Both the portable C sampler and Python decoder now preserve authored signs.
A synthetic pair of controls separated by a long arc independently checks
that the midpoint retains the intended orientation. Ordinary interpolation
normalizes its output and clamps the acos input to its numerical domain.
The matrix convention remains unchanged.

Native clip changes freeze the previous clip/frame and blend into the new
sample over 0.3 seconds with weight t²(3−2t), t = elapsed/0.3. Translation
interpolates linearly and rotation uses spherical interpolation in a common
hemisphere. This differs from the sign-preserving interpolation within an
authored spline. The duration/weight were fitted to observed local matrices:
56 independent translation samples bound the weight-fit error to 0.0000148.
The complete matrix comparison below validates the result more directly.

The renderer/attachment pose graph now uses this shared transition operation.
Visible ticks advance transition time; a clip change retains its previous
frame, and reset/factory reuse clears that identity. Same-clip definition
changes preserve the existing blend. Actor role choices remain the portable
controller's approximation; the original global random sequence, navigation
and exact AI selection timing are not claimed by response queries.

`MR64SV04` adds previous clip, frozen previous frame and blend elapsed to each
animation state (ten bytes per binding). It validates their ranges before
loading. The checkpoint grows by 180 bytes to 13,372 bytes and remains below
the 14,336-byte cap. Previous incompatible notes remain untouched. Real final
version-4 Pak/reboot still needs its own proof; host snapshots do not replace it.

## Read-only native observations

`MONTE_ANIMATION_TRACE` opts into recording the original cached local joint
matrices, clip names, current/previous frame and blend elapsed after the
original update. It reads the guest cache without guest calls or state edits.
`check_animation_reference.py` queries the portable C sampler using those
observed clip/frame values. It never injects gameplay positions or control
state. Native cache matrices are transposed for the portable convention.
The native descriptor stores the last frame index, one below the KIP frame
count; the checker verifies that relationship.

| Private native run | Observed joint rows | Sampled single-clip joints | Sampled joints including transitions | Maximum component error |
| --- | ---: | ---: | ---: | ---: |
| `build/n64/ref/animation-guard-1` | 90,747 | 6,052 | 6,980, ten clips | 0.000000924 |
| `build/n64/ref/animation-temple-1` | 902,667 | 57,063 | 69,435, 35 clips | 0.000001192 |

The final blended comparisons exclude no observed clip. They sample every
13th row, tolerance 0.00002. The single-clip comparison separately excludes
the first 0.3 seconds of transitions. Guard covers both torchbearers through
replacement; the bounded Temple route covers eagles, Waterway, rats and Gog
through his delayed reward, stopping normally at tick 25,189. It is not a new
native exit proof; `temple-full-2` stays the canonical complete baseline.

Native animation CSV SHA-256:

- Guard: `9680fd5bcefaa93b2efbf774f5213033ddb66bb4e6758fd1f4bd01b71bb2375f`.
- Temple: `e7506646d1db971dc914ab70240a78de7e5d856d5173c6b43fb172099bebd291`.

Initial failures are retained: direct matrix comparison first exposed the
row/column convention; transposition left the real sign-sensitive errors.
The corrected curve reduces them below 0.0000012. The initial descriptor
count check also treated a last-frame index as a frame count; its corrected
comparison is exact for every sampled clip. These were checker/curve findings,
not evidence of native gameplay modification.

## Ares integration

The initial sign-only run `campaign/animation-sign-temple` passes 25,885 exact
state rows and native event order at SEEYA/12,700. The final
`campaign/animation-blend-temple` on committed source `f76102e` passes the same
25,885 rows, eight treasures, two hats and one death, with native event order.
All 162 actual RSP-bound death draw matrices match the host exactly; all six
inspection PNGs and completion PNG exist. The run retains twenty images.
The guard run `campaign/animation-blend-guard` passes 1,862 exact gameplay
rows, 132 lifecycle rows and 84 draw matrices (maximum error 0.000001), with
all three inspection PNGs. The early image shows the pulse with its live torch.

Six guard and nine complete-route host checkpoints restore every joint and
derived draw matrix exactly, including transition/death phases, without changing
the replay. These are completed-tick snapshots, not native phase injection.
The standalone sampler checks all 68 clips / 5,340 poses, maximum Python/C
component error 0.000000350, with zero unmatched tracks. Thirty-three tests pass.

Final full diagnostic logic average/worst is 11.045/86.289 ms, drawing
10.867/40.061 ms, heap 3,729,512 bytes. Unsynchronized diagnostics do not prove
sustained frame rate. AI delivers 14,181,888 frames, peak 22,344, RMS 1,687.8688,
zero clips/starvation; 941 effects, eleven steals, zero rejects. Ambient
counts remain 32 attempts / three products. Final integrated AV/profile remains open.

ROM SHA-256:

- Guard: `8d330b22f26b0c023666f31ffac61f8fb57489c8dcdeef452f2440a702295d01`.
- Complete: `540cc3300684df8b03da1ddb40fb67a48b20bbb6b171efe02c19982d5bc1b8ca`.

The moving flame fixture now takes 990 rows instead of 954: corrected joint
motion changes when Max reaches the zone. Host/ROM both record 59 contact
substeps and 0.01416 health loss, preserving the authored rate per substep.
This is an expected changed fixture outcome, not a native trajectory claim.
Attachment regression passes 1,251 exact state rows and all 48 matrices,
maximum component error 0.000002. Thirteen bundles convert deterministically;
all seven baseline ROMs pass, N3 routes 5/5 and expected host segments 63/125.
The short N4 walk averages 16.820 ms with a 45.995-ms outlier and 3,055,680-byte
heap. Local hitches remain explicit for the final performance review.

## Reproduce

Use the private Python environment and Xcode SDK in N64_RESUME.

```sh
# Read-only native guard audit, with a fresh output directory:
MONTE_ANIMATION_TRACE="$PWD/build/n64/ref/fresh-animation-guard/animation.csv" \
  MONTE_ENTITY_AI_STATE=1 MR64_FACTORY_TARGET=GCGEORGE \
  python3 scripts/verify_native_feedback.py build/n64/ref/fresh-animation-guard \
  --route scripts/fixtures/torch_replacement.py --entity-ids 'PLAYER,GCGEORGE*,GFACT*' \
  --clock-step 8 --seconds 120 --frame-every 60 --close-on-stop
# For the broader audit use temple_body_deaths.py and the complete entity IDs
# documented in N64_RESUME, with --seconds 400.
python3 n64/tools/check_animation.py build/n64/assets/t1
python3 n64/tools/check_animation_reference.py build/n64/ref/fresh-animation-guard \
  build/n64/assets/t1 --blended
MR64_FACTORY_DEPTH_PROBE=1 bash scripts/n64/factory.sh guard fresh-blend-guard
bash scripts/n64/temple.sh fresh-blend-temple n4_depth_temple
bash scripts/n64/fire.sh fresh-blend-fire
bash scripts/n64/torch.sh fresh-blend-attachments
bash scripts/n64/check.sh fresh-blend-baseline
```

Set `MR64_SNAPSHOT_TICKS` to completed-tick checkpoints for host restore checks.
The committed final runs use six guard ticks (1731,1743,1774,1818,1836,1837)
and nine full ticks (500,3000,10921,10952,10996,24661,24692,24736,25884).

Next: strike damage amount/application phase and AI role selection review,
current-room/neighbour residency, secondary emulators and final integrated
AV/performance/Pak/restart gates. N5 requires a new go-ahead.
