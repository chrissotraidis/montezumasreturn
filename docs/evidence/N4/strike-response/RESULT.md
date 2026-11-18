# Directional strikes and authored recovery cues

Status: **PASSED for this slice; N4 remains partial.** Source `72511cc`,
based on PR #36 (`82eb302`). MacBook Air M2, macOS 27.2.1, ares 148,
pinned libdragon/Tiny3D. ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All original/derived inputs, translations, ROMs, traces and images remain
in ignored `ref/`, `local/` and `build/`. No generated/original code was copied.

## Native response observations

`MONTE_HIT_TRACE` observes original object-message delivery, forwarding the
same call exactly once without changing guest arguments, state or RNG. It
records the queued impulse before physics consumes it and the pending strength,
health and hit direction around delivery. `MONTE_ENTITY_DAMAGE_STATE=1` adds
read-only pending/ready/state fields to the regular entity trace. Native air
pending fields are undefined before the first hit; the checker uses actual
pending updates, never those initial values.

Private runs `build/n64/ref/strike-guard-3` and `strike-temple-2` cover nine
guard and thirty other walking pending updates, plus six eagle updates.
The bounded Temple route stops normally at Gog's delayed reward, tick 25,189.
It is not a new exit proof; `temple-full-2` remains the canonical native run.
The optional `temple_hit_eagles.py` route independently stops after both bird
rewards (native `strike-eagles-1`, tick 3,798).

The observations establish the following response. Let d be the dot product
of the normalized hit direction and the target's horizontal forward vector;
pitch is excluded. The walking facing factor is
`(1 - SIDE_DAMAGE + SIDE_DAMAGE * abs(d))`, multiplied by BACK_DAMAGE when
d >= 0. Both parameters come from the authored controller. The flying factor
fits `0.6 + 0.4 * abs(d)`, symmetrically. Clamp abs(d) to one.

The angle factor rises linearly from 0.5 at ratio 1 to 1 at ratio 4:
`0.5 + (ratio - 1) / 6`, with ratio clamped to [1,4]. The observed ratio uses
`sqrt(ix² + iy²) / abs(iy)`; near-zero iy gives the upper endpoint. Its X/Y
world-axis asymmetry is retained. Multiplying the two factors matches all
39 walking and six flying pending updates in the independent C response
fixture, maximum error **0.00000006**. Reading pitch into the forward vector
failed the eagle fit; the horizontal direction matches all six. Impulse
magnitude or a random damage model does not explain the stationary guard hits.

Forty-two native health drops match pending strengths: nine guard, ten
Waterway, seventeen Gog and six eagle applications. Walking applications are
on the receipt's completed frame. Eagle applications follow by
0.5039634–0.5279617 seconds. The authored BALOUCH definition has 20 fps and
sets mode 1 at frame 10. Three Waterway pending updates during recovery are
discarded without taking health (receipt frames 9697, 9851, 9899).
`check_strike_reference.py` checks the native values, controller coefficients
against the converted recipes, and application delay against the authored cue.
It is a response fixture; no native positions become gameplay inputs.

Native hit CSV hashes:

- Guard: `bcff5c0be25f9362bda554671ae32868b67e6946e97ebbabeb09e4ebbf0f9bac`.
- Temple: `d12c2bdaa1c6cba645a0fdd3c4c68084a7f8e08951bf3dc4920f0427e171b34d`.

## Portable implementation

The old flat 0.8 health loss is removed. `combat.c` implements the fitted
operator; `MR64CB01` supplies ten 16-byte recipes in a 176-byte bundle:
actor index, flags, side/back coefficients and damage-mode cue frame. It
joins the gameplay asset signature. AC05 remains 124 bytes and the particle
recipe layout stays PT01/220 bytes. The converter marks finite authored
walking HIT definitions for recovery; a fallback looping rat pose cannot
leave an actor permanently recovering.

Walking recovery absorbs later strikes without restarting the clip or taking
more health, while retaining the existing physical impulse. Flyers retain
the latest pending strength, reset their HIT pulse on a new receipt and take
health when the visible animation clock reaches the authored damage cue.
`animations_reaches` predicts the next visible step, so AI can leave the HIT
state on the cue frame. The pose graph uses accepted-hit pulses rather than
every incoming attack serial. Lurk timers no longer select a false HIT pose.
Reset and factory reuse clear pending strength, recovery and pulse identity.

`MR64SV05` persists hit-active, pending strength and accepted-hit pulse,
adding nine bytes per actor / ninety bytes for Temple. The full checkpoint
is **13,462 bytes**, below 14,336. Twelve host save/reset/load checkpoints
including pending eagle hits restore every joint and draw matrix exactly,
and preserve the full replay. Actual final version-5 Pak/reboot remains open.

The contact box, centre-height hit-point proxy and 245-unit/vertical recoil
impulse remain approximations. Native AI navigation/role choices still differ.
The native response fit does not establish identical Max limb contacts,
individual fight trajectories or pixel parity. The portable full run uses
six eagle, nine Waterway and twenty Gog accepted receipts; native counts
and recovery decisions differ as described above. These differences remain
explicit for the final AI/fidelity review.

## Gameplay and failed controller experiments

New recovery timing left the old Waterway controller taking too much damage
inside the guard's 1.12-unit defense radius. Three JEFFER fixes failed:
unchanged kiting lost a hat before boarding; jumping survived the first wait
but died during boarding; a west approach/circling variant missed the lift
after another early death. Logs are `build/n64/strike-route-{first,jump,circle}.log`.
Decision 22 changes method: fight Waterway from 1.4–1.65 units with ordinary
turn/move/punch inputs and keep the established JEFFER route.

The first standoff run then reached SEEYA with an extra 500-point pickup.
Moving the final Treasure approach to z -165.25 avoids it. The final host
and ares runs below pass native event order and score. No health, actor
state, platform phase or native position is injected. The synthetic factory
protocol's weak target was changed from 0.8 to 0.4 health so its purpose
remains a one-hit lifecycle test under the new angle-dependent operator.
It is not gameplay evidence. Thirty-five tests pass, including synthetic
long-arc curves, hit immunity, overwritten pending damage, delayed delivery,
and HURT_BY_MONTE=false physical recoil without health loss.

## Actual ares proofs

| Private campaign | Result |
| --- | --- |
| `strike-phase-temple` | 26,421 exact state rows, zero position error; 28 native room transitions, 14 score changes, four kills in order; SEEYA/12,700, eight treasures, two hats, one death |
| `strike-phase-guard` | 2,334 exact state rows, 133 lifecycle rows, fresh guard generation and child removal/birth order |
| `strike-phase-gem` | 15,873 exact state rows, 484 lifecycle rows, physical new gem collected at score 5,700 |

The complete ROM logs 76 actual hit/recovery records: 35 receipts, 33 recovery
completions/deliveries and eight ignored strikes. Every field matches the host
exactly, including applied impulses; six eagle deliveries pass the cue-delay
check. Independent formula error is <= 0.000000062 and health error <=
0.000000003. Guard's 32 records (14 receipts, 13 completions, five ignores)
match exactly too. These are actual controller-driven combat records.

All 162 full-run RSP-bound death matrices match exactly, with six inspection
PNGs and completion present. Guard's 84 matrices agree within 0.000001 and
all three images exist. The final capture shows 12,700 points, two hats and
8/84 treasures. The full run retains twenty PNGs. Twelve host checkpoints at
3810,3819,3970,4084,4135,4514,10780,10817,11000,24700,25180,26420 preserve
all derived transforms and complete gameplay.

Guard reuse still closes two old voices and resets two object caches/one
animation cursor. The new gem resets its pickup cache. Feather regression
passes 5,001 states / 19,878 particle rows, all 39 births/expirations, peak 22.
Moving fire now takes 970 states and passes 60 substeps / 0.0144 health loss;
its timing differs from the prior 990-row fixture as pose/recovery selection
changes moving attachments. Attachment regression passes 1,251 states and
48 matrices, maximum error 0.000002. Fourteen deterministic bundles and all
seven baseline ROMs pass, N3 routes 5/5, expected host 63/125. The short walk
averages 16.820 ms with a 45.958-ms outlier and 3,055,696-byte heap.

Full unsynchronized diagnostic logic average/worst is 10.679/69.068 ms,
draw 10.911/45.783 ms and heap 3,744,160 bytes. This is not a sustained-frame-rate
or high-water claim. AI delivers 14,177,280 frames, peak 23,557, RMS 1,694.9250,
zero clipping/starvation; 997 effects, eleven steals, zero rejects. Ambient
counts stay 32 attempts / three products. Native Mac rebuild and bounded
read-only gameplay audits pass. Final integrated AV/profile remains open.

| Artifact | SHA-256 |
| --- | --- |
| Combat recipes | `ddbe6dee01e292b9bd4b7d98eea13d4053f5e40d9d5e1ce4d4d54e1864103762` |
| Complete controller recording | `83e42b6e7d05616462f957a0dc46ea17b9079bd424cf00d645d9fcca574fa1c5` |
| Complete ROM | `4d2a2245b2d843f1d1cd93fa20ebd5ea7e2b379d1c7ad16aa275d7ccac88f7b6` |
| Guard ROM | `f650b7e487d22f8856aa5cd265d2920f55576c74d23854fe762b3dac1aafef20` |
| Gem ROM | `8cc1af4f297672476239a80cf1f760cf57547843fe939459a4c45bad4199c0d9` |

## Reproduce

Use the private venv and Xcode SDK from N64_RESUME. Native routes are
`torch_replacement.py` (MR64_FACTORY_TARGET=GCGEORGE), `temple_hit_eagles.py`
and `temple_body_deaths.py`, with the entity IDs listed in N64_RESUME.
Set `MONTE_HIT_TRACE` to the fresh output's `hits.csv` and
`MONTE_ENTITY_DAMAGE_STATE=1 MONTE_ENTITY_AI_STATE=1`; run through
`verify_native_feedback.py --clock-step 8 --close-on-stop`.

```sh
clang -std=c2x -O2 -Wall -Werror -ffp-contract=off -In64/engine \
  n64/host/combat_probe.c n64/engine/combat.c -o build/n64/combat_probe
python3 n64/tools/check_strike_reference.py build/n64/assets/t1 \
  build/n64/ref/strike-guard-3 build/n64/ref/strike-temple-2
bash scripts/n64/temple.sh fresh-strikes n4_depth_temple
MR64_FACTORY_DEPTH_PROBE=1 bash scripts/n64/factory.sh guard fresh-strike-guard
bash scripts/n64/factory.sh gem fresh-strike-gem
bash scripts/n64/particles.sh fresh-strike-feathers
bash scripts/n64/fire.sh fresh-strike-fire
bash scripts/n64/torch.sh fresh-strike-attachments
bash scripts/n64/check.sh fresh-strike-baseline
```

`MR64_SNAPSHOT_TICKS` selects completed-tick host checkpoint checks. Next:
room/neighbour residency, final AI-role/fidelity review, secondary emulators
and final integrated AV/performance/Pak/restart gates. N5 still needs a new go-ahead.
