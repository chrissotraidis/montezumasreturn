# Swimming orientation, air and the earned water-wheel passage

Status: **PASS — normal-start T2 water-wheel component and final-kernel Temple
AV/Pak continuation; complete T2 and full N5 remain open.** Work based on
`1293a02`, branch `codex/n64-t2-surface-dive`, 19 November 2026.

## Behavior and compatibility

SW03 separates physical swimming pitch from camera pitch. Entry pitch follows
the observed linear vertical fraction of velocity, scaled by the pitch limit.
Underwater turns use their own acceleration and speed; the camera catches the
body at its existing easing rate. Surface forward control tilts down 0.2
radians and retains three quarters of forward input. The angular deadzone
stops acceleration while retaining rotation.

Water sampling receives the player's room. TANK and DIVER have overlapping
world-space boxes: applying both volumes had overridden TANK's submerged mode
and accumulated an unrelated restoring force. Only water authored in the
player's current room participates. Synthetic checks cover this exclusion.

Air is charged once per game tick and replenishes immediately on surfacing.
After it empties, health loses 1/15 per second rather than causing instant
death. Native charges a full tick of health loss on the first empty-air tick.
This is essential to the observed TANK recovery, not a route exemption.
The same GASP waypoint also stalls below the roof in native; prolonging that
attempt did not establish an air refill. The verified route refills at TANK.

SW03 appends maximum turn rate and surface tilt to SW02's thirteen floats and
reinterprets the legacy refill slot as drowning health loss per second.
Turn rate comes from typed executable constant `457ef2`; breath duration,
drowning rate, surface tilt/input retention are native observations. The
manifest distinguishes measured values. SW01/SW02 retain their earlier
steering, air and exhaustion behavior. Source studies and game-bearing data
remain ignored; no original-derived code was copied into the engine.

SV05 optional feature bit 4 adds physical pitch to its swimming extension.
Legacy wet records derive it from camera pitch; dry layout stays unchanged.
Readers reject the extension without compatible swim assets. Tests cover
separate camera/body angles, legacy defaults and atomic rejection of invalid
body pitch with a valid CRC. T2's final asset ID is **`a5d6f6b7`**. Only swimming
and save-ID binary bundles differ from the ring component. Both fresh final
conversions have seventeen identical binary bundles; T2X's fourteen bundles
and save ID remain unchanged. Older prototype SW03 data is superseded.

## Native evidence and limits

Fresh private references are `build/n64/ref/t2-native-tank-steering-20261119-1`,
`t2-native-surface-steering-20261119-1` and
`t2-native-held-orientation-20261119-1`. They use ordinary native commands.
They are bounded behavior references, not new completed campaign runs.
Native physical orientation is observed separately from camera globals.

`build/n64/diagnostics/t2-water-controls-bounded-20261119-3` passes:

| Window | Samples | Maximum position error | Maximum camera/body error |
| --- | ---: | ---: | ---: |
| TANK entry, 26468–26479 | 11 | 0.000073086 | 0.0000000871 |
| TANK submerged, 26484–26496 | 12 | 0.000069243 | 0.000002981 |
| Air exhaustion, 26218–26250 | 32 | 0.000074620 | 0.000528810 |

Gates: 0.001 position units, 0.001 radians, angular rates within 0.01 and
vitals within 0.000002. Health matches exactly in all three windows; maximum
air error is 0.00000000047. Another 87 native exhausted-air rows match the
proposed one-tick health calculation within 0.0000000005. Reports are
`t2-drowning-observations-20261119-1.json` and
`t2-water-refill-observations-20261119-1.json` under `build/n64/inventory/`.
The probe seeds native pose, velocity, available body angular state and
explicit held-jump/timer/air/health state. It does not restore a native world.
These windows use static water/geometry before wheel activation.

Earlier accepted coast/pulse/60-tick held position windows retain maximum
errors 0.000079361, 0.000596841 and 0.000900593, reported in
`t2-water-legacy-windows-20261119-1` and `t2-water-legacy-held-20261119-1`.
They precede the final air-only refinement and do not reach exhaustion.
Longer checks remain failures: entry through tick 26486 differs by 0.01149
at a wall contact; the 56-tick underwater extension reaches 0.16045 error;
a fresh 120-tick held window reaches 0.013184. Passive surface body/camera
leveling still differs. A restoring-force pitch-reset experiment did not
match native and was removed. Retain `t2-tank-dive-window-*` and
`t2-held-dive-window-*`; full fluid/contact parity is not claimed.

Reproduce the native checks after building the host simulator:

```sh
python3 n64/tools/check_water_segments.py \
  build/n64/ref/t2-native-tank-steering-20261119-1 <final-assets> <fresh-output> \
  --movement --jump-spent --orientation-tolerance .001 --vitals-tolerance .000002 \
  --window tank_entry:26468:26479 --window tank_deep:26484:26496 \
  --window exhausted_air:26218:26250
```

## Actual cartridge component

`build/n64/level-runs/t2-water-wheel-final-20261119-2` passes normal start,
WORKS buttons/water rise, submerged BENDER, both BOOJUMP pads, guarded hidden
keys, both maze locks/RING, ordinary BEACH recovery after one return-maze
death, earned WATKEY, DIVER/UP/GASP, TANK breathing/dive and wheel clearance.

```sh
bash scripts/n64/water_wheel.sh <fresh-label>
```

- **25,913 exact player states**, plus 25,913 matching angular and vitals
  states. All **181,391 inventory counts** match. SKEY is collected/spent;
  HDKEY1 follows 0→1→2→1→0; RING is retained; WATKEY follows 0→1→0.
- 129,565 opening target rows plus 25,913 wheel poses match within 0.000051.
  WATKEY is spent at tick 25,840; wheel motion begins at 25,856. Its measured
  0.511719-second delay matches the authored 0.5-second path message within
  one tick (action 102, gate 304). Wheel X moves 88.796906→85.995430.
- Two actual **17,666-byte in-ROM save/reset/load/rewrite** checks: tick 1,296
  has camera −0.0150796454/body −1.29173791, feature flags 7; tick 25,564 has
  air 0/health 0.99786669. Continuation survives and refills at tick 25,605.
  These are snapshots, not a T2 Controller Pak capacity claim. Six host
  restores also pass.
- Ending TANK: stage 620.236328, 14,500 points, sixteen treasures, two lives,
  one death, health 0.912534297 and air 0.777062893. Native also opens the
  wheel; timing, pickups/score and damage differ between independently
  steered runs.
- All **91 framebuffer captures** inspected in eight contact sheets. They
  show both pad landings, zero-air health loss, surface recovery and wheel
  displacement/open passage. Actual AI output has **12,503,552 stereo
  frames**, peak 20,891/RMS 1419.9013, no clipping or underruns; 92,160 cache
  samples audited with zero mismatches.
- Component ROM **4,423,680 bytes**, SHA-256
  `1ae23f07479f21130c0cf69c61368a11c20925584e3888bb03370fedc533b946`.

The first wheel run finishes in ares but its pipeline rejects duplicate host
vitals telemetry. Corrected host input, CSV and entity files are byte-identical;
its recovered numerical/audio checks pass. The final second run fixes that
logging error and retains more BOOJUMP/TANK captures; its complete pipeline
passes. Earlier BEACH proof `t2-surface-dive-beach-20261119-2` is intermediate.

The verifier requires complete angular/vitals/inventory coverage and matching
restored state. It rejects altered inventory, a nonfinite wheel pose, missing
orientation/restore telemetry, wrong restored health and duplicate vitals.
All six negative controls and the positive control pass in
`build/n64/diagnostics/t2-water-wheel-checker-faults-20261119-2/report.json`.

The route uses ordinary surface walking/jumps, waits for the actual upper
button, follows both pads with launch support, and anticipates underwater
angular braking from successive visible camera poses. The native fixture's
default upper-button hook emits no extra commands. The canonical full fixture
now shares these hooks through `SpikesN64RouteBase`/`SpikesN64WaterRoute`.
No player pose, inventory or puzzle result is supplied to cartridge replay.

## Temple regression and saves

The final kernel passes
`build/n64/campaign/t1-surface-dive-av-20261119-2`: **26,529 exact states**,
native room/score/life/kill order, regeneration, residency, animation and
music/effect order. All four AV windows were inspected. All **13,270 submitted
frames complete at 30.3650486 fps**, with **5,638,144-byte footprint (5.38 MiB)**.
Audio: 14,058,496 frames, peak 19,644/RMS 1700.0491, no clipping/underruns,
30,720 cached samples audited with zero mismatches.

Temple's earned 13,852-byte checkpoint writer/reset/load passes in
`t1-surface-dive-pak-20261119-1`, with 26,529 writer and 2,529 reboot states;
all eighteen retained captures were inspected. After the SW03-only oxygen/
drowning refinement, a fresh final-kernel reader also passes **2,529 exact
continuation states** in `t1-surface-dive-pak-final-reader-20261119-1`; its four
captures and audio pass. The Pak remains byte-identical, SHA-256
`dd0d054c3323d7f072a687a80e1f582a1d34ff5e3ef581a7ac806b62fabf9734`.
Save code, dry layout and T1 assets stay unchanged by that refinement.

Intermediate baseline `t1-surface-dive-baseline-20261119-1` passes deterministic
conversion, all seven ROMs and N3's required 5/5 routes; whole-host 63/125 and
n4_walk timings remain diagnostic. `t1-surface-dive-controls-20261119-1` passes
all four menu/restart/Pak-media/fallback/incompatible/unrelated-note fixtures.
These unaffected checks are reused explicitly after the SW03-only follow-up;
final-kernel Temple AV and Pak loading are independently repeated above.
All **66 tests pass** in `build/n64/t2-surface-dive-tests-20261119-6.log`.

## Next requirement

The public full route `t2-water-wheel-public-full-20261119-1` has a byte-identical
input/state prefix through all 25,913 component states, then reaches UPTO and
lower ENDOR. RING is consumed at tick 26,576, the boss checkpoint is set and
APPROACH moves. BULLRING remains disabled: its gate's action 45 is the still
unimplemented BODY_FADEAWAY targeting that body. It times out after 26,787
fixture ticks, at stage 647.20. Inventory confirmation is retained in
`t2-approach-inventory-20261119-1`. Implement and verify that normal fade/rope
activation next; do not compensate with additional fixture waits.

Full T2, T2 Pak capacity, fluid/contact fidelity, remaining BODY_FADEAWAY and
UI/texture/surface/force/conveyor requirements, all other campaign/bonus
records, assembled full-game progression, T2/full-game performance and
secondary-emulator/hardware gates remain open. Temple AV proves Temple only.
