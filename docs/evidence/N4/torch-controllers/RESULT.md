# N4 — initial non-enemy controllers and variant weapon binding

**PASS for initial controller coverage and the retreat probe. N4 remains
partial.** Initial object-count agreement did not establish controller
coverage: native IS_ENEMY statistics exclude two live torchbearers.
The later [fire/defense audit](../fire-damage/RESULT.md) supersedes this
slice's blanket attack restriction: a scared guard retains a close-range
hit. The passive retreat evidence below still passes without injury.

## Inputs and commands

ROM implementation: `cf6c376`; native factory fixtures: `7ca131b`.
MacBook Air M2 (Mac14,2), macOS 27.2.1;
ares 148, pinned normal libdragon/Tiny3D toolchain. U.S. V1.29W disc SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Use the private Python environment and Xcode SDK in N64_RESUME.

```sh
MONTE_ENTITY_AI_STATE=1 python3 scripts/verify_native_feedback.py \
  build/n64/ref/torch-retreat-native-1 \
  --route scripts/fixtures/torch_retreat.py \
  --entity-ids 'PLAYER,GCGEORGE*' --clock-step 8 --seconds 32 --close-on-stop
python3 n64/tools/check_object_census.py \
  build/n64/ref/temple-object-census-2/entities.csv build/n64/assets/t1
bash scripts/n64/torch.sh torch-controller-proof
bash scripts/n64/temple.sh torch-temple-complete
bash scripts/n64/check.sh torch-controllers-baseline
```

The shared retreat fixture issues keys only, without attacks, injected
positions, health or outcomes. Native telemetry is read-only and runs in
an isolated writable play directory. All traces, images and builds stay
ignored under build/n64; no game-derived artifact is distributed.

## Controller discovery

The native initial census contains nine land/air controllers but only
seven IS_ENEMY objects. GCGEORGE and GCGEORGE2 inherit a land controller,
IS_ENEMY false and BEHAVIOR SCARED. The converter previously required
IS_ENEMY true, leaving their model instances static. It now selects
intelligent actors by controller type, while retaining a separate flag
for enemy statistics. All 34 rooms agree on initial controller counts,
in addition to the prior 429 objects, 84 treasures and seven enemies.

MR64AC03 uses a 92-byte record with a sixteen-byte ID, the statistics and
behavior flags, and the authored scared-retreat distance. Eight bytes
would collapse GCGEORGE2 into the first actor's name. Scared walkers turn
away using YAW_VELOCITY, choose walk/run speed using SCARED_RETREAT_DIST
and do not execute the ordinary bite path. Speeds, distances and turn
limits come from the merged OAT/RAT data.

This is a direct-retreat approximation. Native navigation states, random
choices and exact paths remain different. Between stage 9 and 20 seconds,
the target travels 8.484 m natively and 13.955 m in the portable engine.
Both runs retain health 6 on the target, full player health, all three
hats and score zero. This is a qualitative native behavior comparison,
not an exact native actor trajectory claim.

## Variant animation binding

KIP explicitly numbers its named parts. The decoder previously discarded
those indices, leaving seventeen torchbearer weapon tracks unmatched:
the shared animation names CLUB, while the variant model names TCLUB.
The rest of the named skeleton has the same order and parent structure.
The converter now accepts one renamed part only when the complete index
permutation and every other named match agree. Two synthetic regressions
also reject incompatible index maps; no retail names are hardcoded into
the binding rule.

All 68 clips and eighteen instance bindings now have zero unmatched
tracks. The independent Python/C sampler checks 5,340 poses, maximum
component error 3.496e-7 at tolerance 1e-4. This establishes interpolation
and binding, not native AI phase selection or attached fire movement.

## Actual ares retreat proof

The committed runner freshly converts the disc and replays 1,250 key/dt
inputs. All **1,251 state rows match the host exactly** at recorded
precision, tolerance 2e-6. The ROM confirms the full second actor name,
non-enemy/scared flags, health and displacement. Its HUD retains 0/84
and three hats; the captured actor is animated and upright. Private
captures: build/n64/campaign/torch-controller-proof/ares.
Native frame_3000 in torch-retreat-native-1 and ROM frame-600 were inspected
in the same room. Their paths/cameras differ, and the native flame's
attachment is visibly absent from the portable actor; this remains work.

ROM SHA-256:
`a29381d1ba89073c4b212b4eec9171646c1ac40ebb2f45f0ed4e2a305f3fb1e9`.
The proof's hashes.txt records fresh bundle/input hashes. Audio reports
520,192 actual AI frames, peak 12,028, RMS 1,654.7021, zero clipping and
zero starvation; 59 effect cues, no steals/rejections. End heap is
3,060,048 bytes. This unpaced diagnostic reports 5.120 ms average logic
and 13.801 ms draw, with 35.558/26.511 ms worst values; it is not the
synchronized performance proof.

## Complete-route regression

The fresh full run matches all **25,785 host rows and prior ROM rows** with
zero recorded position error. Native order remains 28 room transitions,
fourteen score changes, four kills and the 3-to-2 hat change. Regeneration,
thirteen music requests and fifteen pickup-cue bindings pass. SEEYA ends
in state 4 with 12,700 points, eight collected treasures and two hats.
The extra controllers increase effect cues to 952; twelve voice steals
and zero rejections are reported. The mix contains 11,291,136 AI frames,
peak 22,025, RMS 1,677.42 and zero clipping/starvation.

Full-run ROM SHA-256:
`61ddd64005e081386c0be1425c6d06f799ea6cfb12a0d08247829798e6235fbf`.
The private campaign directory records all bundle, stream and input
hashes. End heap is 3,279,008 bytes; verbose unpaced logic averages
7.763 ms (worst 93.334), draw 10.672 ms (worst 43.876). These outliers
remain explicit and do not replace the final synchronized profiling run.

Twenty-six host tests pass, including the synthetic controller-record and
strict variant-binding cases. The shared KIP decoder's new index field
does not change interpolation. The native reward audit also rebuilds and
runs the original reference after the shared decoder change.
`torch-controllers-baseline` passes seven ROMs, eleven deterministic bundles
plus streams, N3 5/5 and host 63/125. The short N4 walk averages 16.699 ms,
worst 35.426 ms, with 2,998,384-byte end heap. That local outlier remains.

## Remaining work

The native key-only fight additionally observes the second torchbearer's
health fall below zero at stage 30.8240871, followed by a new object with
the same ID and health 6 at 32.5040588, a 1.679972-second delay. The old
object disappears before the new one appears. The zero-period factory is
triggered by the death action, and the product carries the same action
for subsequent replacements. The tracked fixture's fresh run reproduces
the exploratory observation and automatically checks new object identity,
death/removal ordering and restored health:

```sh
MONTE_ENTITY_AI_STATE=1 python3 scripts/verify_native_feedback.py \
  build/n64/ref/torch-replacement-tracked \
  --route scripts/fixtures/torch_replacement.py \
  --entity-ids 'PLAYER,GCGEORGE*,GFACT*' --clock-step 8 --seconds 85 --close-on-stop
MONTE_ENTITY_AI_STATE=1 MONTE_ENTITY_ANONYMOUS_ROOM=SECROT \
  python3 scripts/verify_native_feedback.py build/n64/ref/secret-gem-tracked \
  --route scripts/fixtures/temple_secret_gem.py \
  --entity-ids 'PLAYER,EAGLEX*,WATGEO,JEFFRAT,SECGEO,GGEM' \
  --clock-step 8 --seconds 330 --close-on-stop
```

Both native `factory-observation.json` assertions pass. SECGEO reaches
nonpositive health at tick 14,468; death actions award 1,500 at 14,539 and
the new physical gem appears at 14,540, at the guard's final location.
Its first vertical velocity is 4.9308 units/s. Actual pickup at 14,603 adds
1,000 points and one treasure; total remains 84 throughout. No product
state is injected. The first exploratory gem probe observed production
but approached the guard's initial location and missed collection. The
second exploratory and tracked runs follow the actual newborn gem and
collect it. Native state/render evidence remains private under build/n64.

That replacement lifecycle is **not implemented by this slice**. The
body-part attachment graph, moving fire damage zones, SECGEO's produced
gem, exact AI animation selection/phase, room residency, final integrated
AV/Pak proofs, secondary emulators and completion audit remain. The
census and retreat proof do not establish those behaviors.
