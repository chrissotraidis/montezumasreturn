# Temple room alignment and portal rendering

20 November 2026, `codex/n64-temple-seam` from merged `3bdf039`. The combined
renderer/converter slice passes final engine verification. Owner packaging and
playtest acceptance are next; full-game N5 is not complete. See the final
[mesh/topology evidence](../room-topology/RESULT.md) for asset and save details.

## Reproduced failures

Normal controller samples exposed a two-frame CANNY/FUNNEL stripe at frames
251/252: black/magenta controls found 2,682/4,890 untouched scene pixels. Original
and packed mesh rays hit valid front-facing surfaces there. Disabling room
culling left the same pixels; larger units or W-normalization changes were
insufficient.

A wider ordinary replay then found 42 bad frames in 502 captures, including ten
entirely empty scene regions. FUNNEL could see through NGCAVE into NSHOOT,
beyond the logical one-hop activation list. Near crossings in FLEX, CURVE,
WATERWAY, DRIGHT and EXIT discarded the next room's portal before the eye
crossed it. PLACE also lost the linked sky and distant exit. Increasing portal
recursion alone did not restore the empty transitions.

The portal fix removed all but eleven DROP pixels. That separate T-junction and
its generic conversion repair are documented in the linked topology report.

## Independently authored fixes

The zero-Euler SRT helper truncated the room's intended fixed scale from 0x800
to 0x7ff. Explicit diagonal matrices remove that shrink. Exact scale alone still
left 852/4,039 pixels because fixed-point matrix composition amplifies different
room origins. For clip X/Y/W rows, let B be the unrounded P*V linear basis and A
the quantized P*(V*D) basis, with room diagonal D and translation t. The portable
module computes:

```
C = I - inverse(B) * A * inverse(D)
t_corrected = t + C * (eye_gpu - t)
```

It rounds translation to signed 16.16 and rejects invalid matrices, zero scales
and arithmetic overflow. Matching diagonals reuse the correction within a
frame. No game-specific pose or vertex expansion is used.

Two uncached room-matrix slots keep queued RSP reads safe. A frame begins by
fencing the preceding slot's last users; a slot is overwritten only after its
previous point completes. Room blocks bind Tiny3D segment 2 per draw, objects
retain segment 1, and transient paths use the same corrected matrices. Immutable
bases remain separate. Residency cleanup can run during logic, so it does not
close room frames. This removes the numerical prototype's unconditional GPU
drain. Essential work is evaluated with assertions enabled or disabled.

Rendering now has its own visibility context: near-eye portal divisor 1e-5,
path bounded by the engine's 64-room limit, actual pitch clamp and farther
linked rooms/objects through existing transient paths. The old 0.05 portal clip
was too far from the eye: at the empty poses the camera is only 0.035–0.040 world
units before the opening. Host controls using 0.001 or0.00001 restore the expected
rooms in all ten cases. Geometry clipping remains 0.1–1000 world units. Logical
activation, body/actor/animation updates and existing visibility globals are
unchanged. Unsupported room counts fail explicitly; sky rooms follow authored
links rather than being drawn globally.

## Verification

Final artifacts are under this checkout's `build/n64/`:

| Requirement | Evidence |
| --- | --- |
| Host arithmetic/geometry |94 tests pass. The anchor probe covers 2,000 orientations/origins/mirrors, exact endpoints, cache reuse and invalid/overflow cases under undefined-behavior sanitization. Portal tests preserve logical activation across a near opening/two-hop chain. Topology/packing/save tests cover the conversion contract. |
| Exact reproduced poses |Actual controls finish 404 frames;226/251/252 retain their expected camera poses with zero exposed pixels. Actual corrected images inspected. |
| Dense opening |228 black/magenta pairs,226 unpaused, identical images/poses and zero background. `diagnostics/seam-buffered-20261120-1/dense-coverage.json`. This precedes later portal/topology changes, which are covered below. |
| Matrix binding regression |24 synthetic adjacent-room cases cover exact scale/homogeneous words, both slots, mirrors, order, stale caller binding and cached/transient paths. Disabling correction fails 18 cases; omitting binding fails 12. |
| NDEBUG room integration |The room-renderer translation unit compiled with NDEBUG produces the same 24 synthetic and 7 control PNGs as debug mode and pre-guard output. This is a targeted renderer check, not a whole-application release claim. `diagnostics/seam-guard-20261120-1/`. |
| Final standard suite |All 7 baseline ROMs; N3 accepted routes 5/5, whole-recording host diagnostic63/125. N2/N2b/N2c worst 31.097/30.573/29.480ms under 33.430ms, no fall-throughs. Clipping/range 8, model poses 6, HUD 36, adjacent rooms24 and allocation pulse pass. |
| Current controls/media |Pause/restart/save/load, missing/full media, corrupt-generation fallback, incompatible assets and unrelated-note preservation pass in `campaign/temple-conform-controls-20261120-1/`. |
| Real neutral-pad windows |Early/steady **30.483116 /31.254393 fps**, queues completed. `campaign/temple-conform-baseline-20261120-1-idle/`. |
| Final full route |26,529 matching host/ROM states, zero position error; CSV byte-identical to the accepted source replay. Native room/score/kill/life order and recovery pass. **13,483 submitted/completed frames,30.655668 fps**, four retained-capture waits. |
| RAM/audio |Conservative recorder-inclusive footprint **5,941,248 /8,388,608 bytes**, including65,536 reserved stack bytes. Actual AI 14,148,096 frames, peak 18,278, RMS 1,675.933, zero clips/underruns/cache mismatches across 30,720 audited samples. |
| Older earned checkpoint |Fresh process restores and finishes 2,529 matching states, with clean audio and unchanged private Pak SHA. The source checkpoint is untouched. |
| Final captured route |**502 matching camera poses across 24 entered rooms, zero exposed background**, including a second whole-frame/border audit. All 11 contact sheets and 4 final AV images inspected, plus original former-failure views. This is sampled temporal evidence, not continuous video or unscripted owner play. |

Final aggregate log: `build/n64/temple-conform-validation.log`.
`diagnostics/temple-conform-20261120-1/final-verification.json` records success;
`source.json` covers **608 unchanged source/tool/test files**. Session 55628 is
terminal exit 0; no emulator is active. The actual disc/extraction is unchanged,
and game data, ROMs, poses and screenshots remain ignored.

## Limits and reproduction

Rendering farther rooms increases work. The final worst draw is **58.531ms**;
a FLEX progress interval (ticks 4,000–5,000) is approximately **21.56fps**, counting
submitted frames with up to three in flight. This is not an exact completed-
window measurement. Full completed-frame and early/steady gates pass; local
slowdowns remain. Physical controls, listening, owner completion and exploration
are open. Ten room records are not entered by this route, although linked sky
records can render. Native AI/contact approximations, secondary emulator limits
and physical N64 evidence retain their separate status.

With the pinned environment, run serially using fresh labels:

```
python -m unittest discover -s tests
bash scripts/n64/check.sh <fresh-baseline-label>
bash scripts/n64/controls.sh <fresh-controls-label>
bash scripts/n64/temple.sh <fresh-av-label> n4_av_pipeline
```

The private final validation script additionally reads the older earned Pak and
captures periodic views plus +/-12 input ticks around all 28 reference room
entries. It retains exact camera poses for comparison. Capture-heavy runs are
separate from timing; a completed replay or four stills cannot establish visual
acceptance alone. Preserve logical activation when fixing render coverage and
snapshot identity when changing only drawing geometry.

Retained unsuccessful diagnostics are not passes: one early ISViewer image had
malformed hex; a black-only dense assertion counted legitimate dark texels;
an initial release-object Make invocation bypassed N64 flags; the first AV run
was stopped deliberately for an NDEBUG guard fix; and the first wide parser
could not handle an 8-character room name. Fresh runs or corrected offline
analysis supplied the results above. Original logs, matrices, counterfactuals
and `evidence-history.md` remain in the ignored diagnostic directories. Earlier
DMEM matrix reads were not valid Tiny3D state and were excluded; only valid CPU
matrix captures support the numerical proof.
