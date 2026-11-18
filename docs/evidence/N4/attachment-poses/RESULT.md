# N4 — shared actor roots, joint attachments and authored body frames

**PASS for the shared pose graph and constructor attachment comparison.
N4 remains partial.** Gameplay object frames, body geometry frames and
joint attachments now share portable transforms. Fire damage and factory
lifecycles remain separate work.

## Sources and commands

Common pose graph: `19c78cb`; feedback-entity correction: `3fc6fc8`;
authored body frames and independent native comparison: `2f720e0`;
visibility-aware pose work: `5b7d321` (final ROM source).
MacBook Air M2 (Mac14,2), macOS 27.2.1, ares 148 and the pinned normal
libdragon/Tiny3D toolchain. U.S. V1.29W ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Use N64_RESUME's private Python environment and Xcode SDK.

```sh
MONTE_ENTITY_OBJECT_AUDIT=1 MONTE_ENTITY_MATRIX=1 \
  python3 scripts/verify_native_feedback.py build/n64/ref/temple-body-frame-census \
  --route scripts/fixtures/object_census.py --entity-ids '*' \
  --clock-step 8 --seconds 24 --close-on-stop
python3 n64/tools/check_attachment_reference.py \
  build/n64/ref/temple-body-frame-census/entities.csv build/n64/assets/t1
bash scripts/n64/torch.sh body-frame-committed-torch
bash scripts/n64/temple.sh body-frame-active-complete
bash scripts/n64/check.sh body-frame-active-baseline
```

The native census stops after three untouched gameplay ticks and reads
state only. Each command uses owned private play/emulator directories.
All game-derived assets, matrices, traces, frames and ROMs remain ignored.

## Implementation

Previously only the renderer moved an actor's root, while child fire,
sound zones and factories retained their initial frames. `poses.c` now
binds live actor roots, advances the existing animation role adapter and
composes VRX/KIP joint hierarchies in portable C. Bodies, attachment
positions and Tiny3D rendering consume those same transforms. The host
feedback simulator now loads and steps the same animation programs too.
This retains the adapter's documented AI-selection approximations.

`BODY_SUBOBJECT_BODY_PART` resolves against the parent's actual model
part. The converter records the attachment node, preserves an empty frame
for an invisible attached object, and rejects unresolved or overflowing
node indices. Seven Temple child frames have joint attachments. Actor/
animation-driven descendants receive new transforms even without paths;
path clocks retain their existing visibility/message behavior.

The native comparison then exposed another missing datum: BODY_ROTATION
and BODY_OFFSET. Their authored local frame belongs between the physical
object root and its model/joints. Applying it reproduces the native flame
frame; omitting it leaves the torch on the opposite side of the actor.
MR64OB05 uses a 288-byte instance record, appending a precomputed 3x3 basis
and offset. They are loaded from the player's merged scripts, never
hardcoded into the engine. Geometry, triangle collision and joint queries
use that local frame; spherical collision keeps its authored object origin.
The physical root remains separate, so an ordinary child factory/event
anchor still uses the object's position rather than its body's offset.

Path-driven and actor/animation-driven updates are separate. Attachment
queries sample just the requested bone's ancestor chain, with an epoch
cache for consecutive children on that joint. Rendering uses the same
portable hierarchy and converts its final matrices to Tiny3D fixed point.
The cache is derived, invalidated by each pose pass, and not serialized.
Save loading rebuilds transforms after all actor/animation fields restore;
restart also refreshes after resetting those fields.

## Native constructor comparison

The independent Python checker reads freshly converted matrices and
compares both visible scared-controller attachments against the actual
native path-model matrices from the untouched census. It accounts for
the native row-vector convention by transposing the basis. It requires
coverage of both controllers and compares the constructor rest pose,
without pretending that the moving AI animation phases match.

| Controller | Position error | Largest basis-component error |
| --- | ---: | ---: |
| GCGEORGE | 0.000002722 | 0.00000001574 |
| GCGEORGE2 | 0.000003367 | 0.00000001574 |

Tolerance is 0.0001. Native matrix fields are valid for the path-model
class used by these flames; the checker excludes generic census objects
whose fallback position does not describe such a matrix.

The actual ares torch frame now shows the flame at the moving weapon tip.
The earlier static flame was absent from the actor. Native and portable
retreat paths and animation choices still differ, so these captures are
same-room visual checks, not matching-camera or matching-phase claims.

## Intermediate experiments and fixture correction

The initial full-skeleton attachment query (`attachment-torch-initial`)
passes state parity but costs 33.846 ms average logic per tick. Restricting
the query to its ancestor chain/cache reduces that to 14.287 ms. Updating
actor-only frames once after gameplay, while leaving path updates before
physics, reduces it to 8.652 ms. The final authored-frame probe is reported
below. No moving-geometry draw-list experiment is included in this slice.

The first full pose run (`attachment-temple-complete`, MR64OB04) reaches
SEEYA and passes all 25,762 host/ROM rows plus native event order. It is
superseded: the expanded moving-body list also emitted actors a second
time as anonymous geometry. Jeffer's feedback fixture could identify the
anonymous rat as the nearby platter. `3fc6fc8` limits geometry telemetry
to path objects; actors remain under their existing IDs. The corrected
host replay restores all 25,785 prior rows exactly. A manual host retry
without MR64_ENTITY_NAMES then times out at SouthBridge; the correctly
configured command passes. These are recorded separately from engine
state/matrix parity and the final complete run.

Twenty-seven tests pass. The synthetic hierarchy test exercises a turning
root, raised tool, inherited scale, nested children, a separate body offset/
rotation and repeatable refresh. The first test-link command omitted
player.c, which supplies the collision helpers; adding that dependency
fixes the test harness. Synthetic data is not native gameplay evidence.
The intermediate seven-ROM baseline passes N3 5/5 and host 63/125, with
an N4 walk average 16.679 ms, worst 36.457 ms and 3,002,928-byte end heap.
A fresh baseline for MR64OB05 is required below.

The first authored-frame full run (`body-frame-temple-complete`, `2f720e0`)
passes all 25,785 rows but averages 12.182 ms logic: it keeps sampling the
unseen torch skeletons after their controllers/animations freeze. The final
visibility gate updates a changed root once when it leaves the last seen
portal, propagates that work to its children, and otherwise freezes the
same rooms as the existing controllers. Its synthetic regression checks
both the unseen freeze and that final changed-root update.

## Final ares and save-refresh results

The committed torch probe matches all **1,251 host/ROM state rows and 21
attachment matrices exactly**, including all twelve matrix components at
three checkpoints. Matrix tolerance is 0.0001; measured error is zero at
six-decimal precision. The actual image retains health 1, three hats and
0/84 treasure, with a flame on the moving weapon. Logic averages 7.283 ms
(worst 36.163), draw 12.635 ms (worst 24.597); end heap is 3,071,528 bytes.
Audio: 581,632 AI frames, peak 11,294, RMS 1,708.4846, zero clipping/
starvation; 59 effect cues, no steals/rejections. Torch ROM SHA-256:
`2ec5c8cc7b285c654b430a4308021837e92143034e8c39b3d2390524a238d28f`.

The final full run matches **all 25,785 host rows and prior ROM rows**
exactly. Native order remains 28 room transitions, fourteen score changes,
four kills and one lost hat. Regeneration, thirteen music requests and
fifteen pickup-cue bindings pass. SEEYA state 4 retains 12,700 points,
eight collected treasures and two hats. Gog and exit images were inspected.
The 68-clip/18-instance sampler passes 5,340 poses with no unmatched tracks;
the initial native counts remain 429 objects, 84 treasures, seven enemies
and nine controllers. Full ROM SHA-256:
`1880c2eb614500e463ce592181901e57df3fbd026e1a2df886b08e2b4479b9e9`.
The private run's hashes.txt records all fresh bundles, streams and inputs.

Full audio reports 12,452,352 AI frames, peak 18,944, RMS 1,673.1682 and no
clipping/starvation; 952 effect cues, twelve steals, zero rejections. End
heap is 3,290,368 bytes. Verbose unpaced logic averages 9.439 ms, worst
87.354; draw averages 10.181 ms, worst 34.334. These are not paced fps or
heap high-water measurements; the final integrated profiling/AV audit
must still measure those and retain its local latency limits.

Seven actual host checkpoints (ticks 1, 3,000, 7,000, 12,000, 18,000,
24,000 and 25,785) save progress, reset, restore, and compare every derived
body transform bit-for-bit. Payloads are 11,276–11,330 bytes. All 25,785
subsequent state rows remain exact. The common pose cache/visibility flags
are derived; loading always refreshes every body after all persistent
fields restore. This is a host restoration proof, separate from the real
Controller Pak/process-reboot proof that must be repeated for final assets.

The fresh `body-frame-active-baseline` passes all seven ROMs, eleven
deterministic bundles plus streams, N3 5/5 and host 63/125. The short N4
walk averages 16.652 ms, worst 34.893 ms, with 3,013,296-byte end heap.
The 34.893 ms outlier remains visible; this is not an every-room 30 fps
claim. The earlier MR64OB05 baseline before visibility gating gave the
same walk statistics and also passed. Twenty-seven final tests pass.

## Remaining scope

This implements attachment frames and visible moving flames, **not fire
health damage or factory production**. Death/removal timing, replacement
guards, the produced gem, recursive child lifetime, exact native AI clip/
phase, room residency, final integrated AV/Pak proofs, secondary emulators
and the completion audit remain. The key-only factory observations and
fixtures from the preceding slice guide that work.
