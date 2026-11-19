# Mixed collision faces in the rotating pad model

Status: **PASS — normal-start BOOJUMP model-contact component to HDKEE in ares;
complete T2 and N5 remain open.** Branch `codex/n64-t2-boojump`, based on
`8ce97a3` (PR #49), 19 November 2026.

## Cause and behavior

The first rotating-pad approach fell below Y=-7.15 before Max could land.
The native route lands and reaches HDKEE. SPIFLIP.VRX has 28 faces in one part:
a two-face decorative section is wrapped in `##NOCOLLIDE` / `##COLLIDE`, and
the remaining 26 faces are solid. The model parser instead disabled the entire
part when it encountered NOCOLLIDE, leaving **zero** collision triangles.

Model faces now retain the shared Face.collide flag, including changes inside
one part. Part.collide summarizes whether any face is colliding. The converter
emits only colliding faces into the rest-model contact mesh; rendering retains
all faces. Entirely nonsolid parts remain nonsolid. SPIFLIP now has **26 contact
triangles**; no runtime force, rocking-path or bumper-response changes were
needed. Only SPIFLIP's contact count changes in the selected T2 model set.

The first active pad pose also agrees with native: angle difference below
0.0000001 radians and origin difference below 0.000001 units. These occur at
different global times and do not establish whole-path clock parity. The new
optional host `MR64_PATH_TRACE_ROOM` records path clocks and matrices without
changing simulation. Native path/body and base-frame telemetry remain distinct.
A fixed-input replay with this diagnostic retains all 11,976 earlier states
exactly (`t2-boojump-paths-20261119-2`). The earlier diagnostic setup omitted
named water telemetry while advancing feedback and failed; its `-1` log stays.

The current portable complete-route fixture now inherits the tested WELL shelf
jump through SpikesN64Well. The BOOJUMP component uses the same adaptation in
its source route's normal inheritance chain. Directly assigning a method that
used zero-argument super to an unrelated private probe class failed before
play; the corrected native probe uses a proper subclass method. That private
`t2-native-boojump-20261119-1` failure is retained.

## Actual ROM and native reference

Final private run: `build/n64/level-runs/t2-boojump-final-20261119-1`.
Reproduce with the private Python/Xcode SDK environment:

```sh
bash scripts/n64/boojump.sh <fresh-label>
```

- Normal T2 start through WORKS/BENDER/BEACH/BOPPER, SKEY, the lower route,
  WELL/HDKEY1 and return, then SKALLEY2, the south rotating pad, the north
  BOOJUMP ledge and HDKEE. **12,151 player states** match host/ROM exactly.
- **12,151 swimming rows** and **60,755 opening-target rows** retain existing
  tolerances; both buttons, all mask/door transitions and 427 submerged BENDER
  rows continue to pass. **3,288 path-pose rows** match within 0.000002,
  including derived transforms after load.
- The checker retains 60 samples in the south-pad landing-height window and
  24 on the north ledge. Final outcome: 8,500 points, ten treasures, three
  lives, no deaths, health/full air 1, HDKEE at 253.918777 seconds after
  12,150 input ticks.
- Six **17,598–17,604-byte** host restores pass. The actual ROM resets,
  reloads and rewrites a **17,598-byte** state during the airborne rotating-pad
  approach at tick **11,927**, then lands and finishes the component. At that
  snapshot Y=-2.406081 and vertical speed is +1.174563; it is not represented
  as a grounded save or Controller Pak proof.
- All **37 retained framebuffers** were inspected in three contact sheets,
  including the moving pad frame, flight, north ledge and HDKEE entrance.
- Actual AI output: **6,758,400 stereo frames**, peak 16,132, RMS 1,396.4593,
  zero clipping/underruns; 61,440 coherent-read samples have zero mismatch.
  No new full T2 completed-frame/memory or native-PCM claim is made.
- ROM **4,341,760 bytes**, SHA-256
  `d9c31ea8e5012894868172d9f2ce0d3df031b638cebd67c763ac04f0171b6ed1`.

The native references `build/n64/ref/t2-native-boojump-20261119-2` and `-3`
pass the source route's pad/HDKEE validator. The third also records base frames.
The current tracked fixture validator passes that retained reference. Native
ends at tick 13,147, 278.970367 seconds, 8,000 points/nine treasures, three
lives/no deaths, health/full air 1. Portable collects one extra 500-point
pearl and its floor is 0.012692 units lower at the entrance. These independent
feedback routes do not prove whole-route native trajectories, timing or score
parity. Reproduce the native profile:

```sh
MONTE_ENTITY_WORLD_FRAME=1 MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_PHYSICS_STATE=1 \
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,ENDOR,MCEAST,WELL,DUH,SKALLEY2,BOOJUMP \
python3 scripts/verify_native_feedback.py <fresh-output> \
  --route scripts/fixtures/spikes_n64_boojump.py --guest-args='-wt2.wpr t2' \
  --clock-step 8 --seconds 380 --frame-every 1200 \
  --entity-ids PLAYER,SKG_ENTER,WATWORKS,FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,SKIN,SKINKEY \
  --close-on-stop
```

The portable BOOJUMP bumper activation counters remain zero in the longer
route: this slice verifies moving model contacts, not activation of its four
moving bumper children. Their activation and all texture triggers remain open.

## Regression scope

63 tests pass in `build/n64/t2-boojump-tests-20261119-3.log`. The new synthetic
case checks mixed face flags within one part, restored collision after COLLIDE,
all-nonsolid parts and retained render faces. An intermediate test invocation
omitted SDKROOT and hit the known Command Line Tools linker/SDK mismatch;
its `-2` failure is retained. Repeating with the documented Xcode SDK passes.

A fresh T2 repeat export matches all 17 actual-ROM binary bundles. Fresh T1
and T2X exports each match all fourteen previous binary bundles, including
objects and save IDs. The ignored comparison report is
`build/n64/inventory/mixed-model-regression-assets-20261119-1.json`. T1/T2X
contact counts do not change; only SPIFLIP changes in T2. The current seven-ROM
baseline, corrected Temple/Pak and T2X factory proofs therefore remain their
separate existing evidence; no new replay of those unchanged assets is claimed.
T2's changed objects alter its save ID; earlier T2 export saves are incompatible.

## Next requirement

The longer host run `build/n64/diagnostics/t2-after-boojump-profile-20261119-1`
passes the switch, reverse rotating pads and return corridors after including
HDBAR telemetry (the earlier model-only diagnostic timed out because it omitted
that named bar). It reaches the northern guard room, then times out fighting
SKG_GUARD at tick 18,525. The guard begins at (66.9824, -0.7080, 30.9209),
moves into the stair region and first drops below -10 at tick 12,197 near
(73.7462, -10.3380, 35.7893). By the fight timeout it is below Y=-62,000 with
all twelve health. See `build/n64/inventory/t2-hdkee-guard-fall-20261119-1.json`.
Investigate native guard navigation/support before changing movement or
collision; this later guard failure is host-only evidence.

Moving bumper activation, texture triggers, inventory UI/BODY_FADEAWAY,
level-specific surface mappings, CONVOY/FUNNEL, fluid fidelity, T2 Pak capacity
and all remaining campaign/bonus/UI/assembled-ROM/performance/full-game gates
remain open.
