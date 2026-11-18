# Per-part death depth rendering

Status: **PASSED for this slice; N4 remains partial.** Source `c3d4d53`
and capture/native-audit correction `01d5642`, based on PR #34 (`8ad4c8c`).
MacBook Air M2, macOS 27.2.1, ares 148, pinned libdragon/Tiny3D.
ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Game-bearing assets, traces, ROMs, native translations and screenshots remain
in ignored private directories.

## Observed behavior and implementation

Death scales each part's geometry about its own joint origin after hierarchical
posing. It does not scale the shared skeleton, child origins, physical frames
or factory anchors. For x = part depth minus animated threshold, the observed
pulse is 1 at x <= 0; 1 + 0.8x for 0 < x < 1; 1.8 - 1.65(x - 1) for
1 <= x < 2; and 0.15 thereafter. These coefficients were fitted to original
callback outputs. Original code/generated translations were not copied.

`MR64OB06` uses a previously reserved byte in the unchanged 64-byte node record
for authored part depth. Synthetic wrappers use 255. Helpers do not increment
part depth. Initial threshold is maximum model part depth plus one: eagles 7,
rats 8, Gog 9, Georges 10. The converter derives these from each model. All nine
Temple controllers use the pulse flag. No other curve is claimed. Eagles have
no DIE depth tween and retain unit scale during their feather/death delay.

`poses_draw_nodes` applies the curve to the nine rotation/scale components of
each posed matrix, preserving translation and the unmodified joint graph.
The renderer and host use this shared operation. Existing death elapsed time
already advances on the health-zero tick; its current-tick dt remains correct.
`MR64SV03` is unchanged; OB06 and actor metadata change the asset signature.

## Native evidence

Read-only callback observers forward the original call unchanged, then record
its output. `MONTE_BODY_SCALE_TRACE` and `MONTE_BODY_SCALE_IDS` opt in. Entity
body telemetry independently records the threshold. The response fixture checks
native outputs against the new C math; it never injects native gameplay positions.

- `build/n64/ref/body-depth-initial-2`: all nine initial thresholds match.
- `body-depth-guard-1`: 1,890 callbacks, 27 parts, scale error <= 0.00000012;
  70 tween samples, threshold error <= 0.00000191.
- `body-depth-temple-2`: 234,104 callbacks, 2,101 nonunit scales, Waterway/rats/Gog
  topology matches, scale error <= 0.00000012; 140 tween samples, threshold
  error <= 0.00000382. The tracked `temple_body_deaths.py` route stops at Gog's
  delayed reward, before the exit.
- `body-depth-eagles-1`: 57,461 callbacks retain threshold 7 and unit scale.

Native guard images around frames 5370–5490 show independent part collapse
while the torch retains its size. The new guard's position matches within
0.000003 units, confirming its unscaled anchor. Native AI phases, lighting and
visual role adaptation still differ; this is an operator/data/matrix proof,
not native pixel or navigation parity.

The first native full audit reached SEEYA/12,700 but failed its normal exit
stop condition. It is not a fresh successful native completion proof. The
bounded death audit above completed normally; `temple-full-2` remains the
unchanged canonical complete native reference. An initial wildcard missed rats;
explicit names corrected the initial-depth audit. Using previous-row dt in the
response checker failed at dt transitions; current-row dt matches the native tween.

## Actual ares proofs

Private outputs are under `build/n64/campaign/`:

| Run | Result |
| --- | --- |
| `body-depth-guard-committed` | 1,862 exact gameplay rows, 132 lifecycle rows; 84 actual draw matrices versus 2,968 host rows, maximum component error 0.000001; all three inspection PNGs present |
| `body-depth-temple-committed` | 25,885 exact gameplay rows, native event order, SEEYA/12,700, eight treasures, two hats and one death; 162 actual draw matrices versus 5,724 host rows, maximum error zero; all six inspection PNGs and completion PNG present |

Draw matrices are sampled from the arrays actually submitted for RSP conversion.
Inspection cameras copy the player camera only; gameplay state/input is unchanged.
Scales span 0.15–1.531604. The guard and full run were inspected across early,
middle and late death phases. Final Gog fragments and completion were captured.

An initial camera was wall-occluded; aiming from the room centre at shorter range
made the part changes visible. The first full capture exhausted a lifetime limit
of 16 requests, missing the last Gog and finish PNG despite matching matrices.
The harness now retires fulfilled requests and bounds pending requests instead.
The final run contains 20 PNGs, with no missing requested inspection frames.

Full diagnostic logic averages/worst 10.877/78.976 ms, draw 10.761/41.230 ms,
heap 3,729,344 bytes. These unsynchronized diagnostic figures do not establish
sustained frame rate. AI delivered 13,987,328 sample frames, peak 20,616,
RMS 1,686.7166, zero clipping/starvation; 941 effects, 11 steals, zero rejected
requests. All 32 ambient attempts and three products pass the sound audit.

ROM SHA-256:

- Guard: `d687f629664695c37a4b051fef36b0c2c1799d5a0fee47e6c8cbe50384d2b573`.
- Full: `a74206ed7ae62d43c72e0b40ef09f5fa021d01f2fdf403a859fa62457b4b60ac`.

Six guard and seven full-route host save/reset/load checkpoints preserve every
physical/joint frame and newly derived draw matrix exactly (13,192-byte snapshots).
The full replay remains identical. Actual final SV03 Pak/reboot is still pending.
Thirty-two tests pass. Feather regression preserves 5,001 states, 19,878 particle
rows and all 39 births/expirations; fire passes 954 rows/60 substeps; attachments
pass 1,251 rows/48 matrices. Thirteen deterministic bundles and all seven baseline
ROMs pass, including N3 5/5 routes and expected host 63/125 segments. The short
walk averages 16.825 ms with a 43.717-ms outlier.

## Reproduce

Select the private venv and Xcode SDK as in N64_RESUME. Commands:

```sh
MR64_FACTORY_DEPTH_PROBE=1 bash scripts/n64/factory.sh guard fresh-depth-guard
bash scripts/n64/temple.sh fresh-depth-temple n4_depth_temple
bash scripts/n64/particles.sh fresh-depth-feathers
bash scripts/n64/fire.sh fresh-depth-fire
bash scripts/n64/torch.sh fresh-depth-attachments
bash scripts/n64/check.sh fresh-depth-baseline
```

Native routes are tracked in `scripts/fixtures/temple_body_defaults.py`,
`torch_replacement.py` (MR64_FACTORY_TARGET=GCGEORGE) and
`temple_body_deaths.py`. Use `verify_native_feedback.py`, `--clock-step 8`,
`--close-on-stop`, explicit entity IDs, `MONTE_ENTITY_BODY_STATE=1` and the
callback environment above. `check_body_depth_reference.py` checks the native
callback CSV, initial entity trace and converted assets using `body_depth_probe`;
`check_body_depth_replay.py` checks host versus actual ROM draw logs and PNGs.

Next: KIP selection/damage-phase review, current-room/neighbour residency,
secondary emulators and final integrated AV/performance/Pak/restart audit.
N5 remains outside the authorized run.
