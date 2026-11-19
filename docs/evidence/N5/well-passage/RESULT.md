# T2 authored noncolliding room faces and WELL ascent

Status: **PASS — normal-start WELL key and return component in ares; complete T2 and N5 remain open.**
Branch `codex/n64-t2-well`, based on `038ce25` (PR #48), 19 November 2026.
Complete T2 and N5 remain open.

## Cause and behavior

The longer route stalled at CROSS Y=-6.9678. Four WATER1 triangles in WELL
span the shaft at Y=-6.480339; the player stopped one collision radius below
them. Native traces cross this plane upward and downward. Surface-jump edges
were ruled out: the retained failure stays submerged in mode 2. SAT/TSM did
not give WATER1 a noncolliding surface entry, so neither texture naming nor
opacity supplies the rule.

WELL.VRX explicitly wraps the faces in `##NOCOLLIDE` / `##COLLIDE`. The static
parser discarded those directives as comments. It now preserves a collision
flag on each face, and the N64 converter excludes marked faces from ordinary
collision while retaining them for rendering and BSP/render diagnostics.
Other Face callers keep the default colliding value. The native BSP constructor
`411694` copies the source triangle's flag at +0x22 through `41a4f8`/`41a148`;
`41a580` tests that flag before producing contacts. Private study output remains
ignored; original-derived code is not copied into the engine.

The first broad filter exposed an existing N64 dependency: Temple's twelve
NEWDRUM1 skin triangles are also marked nonsolid, but the accepted drum adapter
uses them as launch primitives. `t2-well-temple-20261119-1` fails in the host
preflight at tick 19,102 in DRUM after filtering them. The converter now retains
those special drum contacts under the existing adapter; this is an explicit
preservation of that approximation, not a claim that native drum skins are
ordinary solid geometry. It excludes the two WATERWAY water faces in T1 and
all marked ordinary T2 faces. T2's render-marked groups include BALL/BOPPER,
BOOJUMP, SKALLEY/SKALLEY2, TRAP and eight water faces in WELL/UPTO. Only the
exercised route is verified; moving BOOJUMP/UPTO gameplay remains open.

## Actual ROM and native reference

Reproduce with the private Python/Xcode SDK environment:

```sh
bash scripts/n64/well.sh <fresh-label>
```

Initial ascent/key component: `build/n64/level-runs/t2-well-final-20261119-1`.
It goes from the normal T2 start through WORKS/BENDER/BEACH/BOPPER, collects
SKEY, crosses the lower ELBOW/FUNNEL/SKALLEY/DUH route, swims DIVER/CROSS and
passes the authored plane into WELL, then earns HDKEY1 on its shelf.
FUNNEL's radial force remains unimplemented; reaching it is not a force proof.

- **10,410 exact portable player states**, 10,410 matching swimming rows and
  52,050 puzzle-target rows pass the existing tolerances. Both WORKS buttons,
  all mask/door transitions and all 427 submerged BENDER rows still pass.
- **72,870 exact inventory rows** retain SKEY and add HDKEY1 at tick **10,382**.
  Shaft samples cross from Y=-10.165416 to -6.184718. The six host saves and
  actual earned-SKEY ROM restore pass. That ROM restore precedes HDKEY1;
  it is not a post-HDKEY1 save proof.
- All **22 retained framebuffers** were inspected: underwater CROSS, the
  rendered water plane during passage, WELL shelf and hidden-key approach.
- Ends after 10,409 input ticks, 204.567307 seconds, 4,500 points, five
  treasures, three lives, no deaths, health 1 and full air.
- Actual AI: **5,766,656 stereo frames**, peak 16,132, RMS 1,477.4349,
  zero clipping/underruns; 61,440 coherent-read samples have zero mismatch.
  Full T2 completed-frame/memory and synchronized/native-PCM gates remain open.
- ROM **4,325,376 bytes**, SHA-256
  `bd522a22215995a25e746d674961413a7850dd491c68eb63e11fb43f315064b8`.

The fresh native reference `build/n64/ref/t2-native-well-key-20261119-1` passes
its lower-route/hidden-key validator through ordinary inputs. It finishes at
tick 11,177, 228.862366 seconds, 4,000 points/four treasures, three lives,
health/full air 1. Portable collects one extra 500-point treasure; score,
trajectory and timing parity are not established. The shared outcome is the
normal-entry WELL passage and actual HDKEY1 collection. Reproduce natively:

```sh
MONTE_ENTITY_PHYSICS_STATE=1 MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,ENDOR,MCEAST,WELL \
python3 scripts/verify_native_feedback.py <fresh-output> \
  --route scripts/fixtures/spikes_n64_well.py --guest-args='-wt2.wpr t2' \
  --clock-step 8 --seconds 320 --frame-every 1200 \
  --entity-ids PLAYER,SKG_ENTER,WATWORKS,FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,SKIN,SKINKEY \
  --close-on-stop
```

## Final ordinary-input return proof

The passive return initially stalls at the surface. The portable route now
jumps from the dry shelf before reentry, supplying enough momentum to dive;
no fluid-force changes were made. Native independently passes the same ordinary
controller sequence. Final run:
`build/n64/level-runs/t2-well-return-final-20261119-2`, reproduced by the current
`well.sh` command above, now ending back in dry DUH.

- **10,919 exact portable player states**, 10,919 matching swimming rows,
  54,595 puzzle-target rows and **76,433 exact inventory rows** pass. The
  checker verifies DUH → DIVER → CROSS → WELL → CROSS → DIVER → DUH in order,
  HDKEY1 acquisition at tick 10,382 and retained stock through the return.
- Six **17,598–17,604-byte** host restores pass, including **three after
  HDKEY1 collection** (10,400/10,800/10,850). The actual ROM also retains its
  earned-SKEY reset/load/rewrite at tick 7,351. That ROM restore precedes HDKEY1.
- All **22 final captures** were inspected, including the shaft, WELL shelf
  and final dry DUH corridor. The final component ends after 10,918 input ticks,
  220.078552 seconds, **5,000 points/six treasures/three lives/no deaths**,
  health 1 and air 0.819972. Native air is already full; refill timing differs.
- Actual AI: **6,041,600 stereo frames**, peak 14,459, RMS 1,451.9682,
  zero clipping/underruns; 61,440 coherent-read samples have zero mismatch.
- Final ROM **4,325,376 bytes**, SHA-256
  `5160e2e0423fe923ae04ed590f57dfd39b9446998cc1d0b005f759eb2a2ff5ed`.

Native return: `build/n64/ref/t2-native-well-return-jump-20261119-1`, tick
11,744, 245.262009 seconds, dry DUH, the same 5,000 points/six treasures/three
lives/no deaths, health/full air 1. Its private trial controller is the same
shelf-jump sequence now in `spikes_n64_well`; the current stricter native
validator was also run against that retained trace and passes. The native
command above uses the tracked fixture to reproduce the complete return.
These are independently steered routes, not whole-route trajectory parity.

The first return proof completed the ROM route but its wrapper correctly
rejected only five host restores: tick 11,000 was beyond the 10,918-tick route.
That failure remains in `t2-well-return-final-20261119-1`. The fresh final run
moves the sixth restore to 10,850 and passes end to end; the runner default
now uses those six reachable ticks.

## Regressions and next requirement

62 tests pass in `build/n64/t2-well-tests-20261119-2.log`, including the shared
format tests. The new case verifies default/disabled/restored face flags,
retained render faces, ordinary collision filtering and preserved drum launch
primitives. A fresh T2 export after the drum-adapter correction has all 17
binary bundles identical to the actual ROM's assets; no T2 drum skin exists.
The first Temple failure is retained above; its corrected regression is
`t2-well-temple-20261119-2`. The corrected actual Temple run passes **26,321
exact portable states**, all 28 native room transitions/score/kill/life/
completion order, regeneration, residency, music/effects and audio checks.
Removing the nonsolid WATERWAY faces changes the feedback route's timing from
26,421 states; this is not an unchanged-recording identity claim. The current
Pak proof `build/n64/campaign/t2-well-pak-20261119-1` passes the actual 13,468-byte
earned checkpoint, 26,321-state writer and 2,321-state fresh-process continuation,
with byte-identical read-only Pak and seven host restores. Static collision
changes the save asset ID; prior-export saves are not interchangeable. The
Controller Pak's capacity policy and SV05 layouts are unchanged. The seven-ROM
baseline `build/n64/runs/t2-well-baseline-20261119-1` passes fourteen deterministic
bundles/music/effects, N3 routes 5/5 and host segments 63/125. Legacy N4 walk
remains 37.746 ms average/58.916 ms worst; no new completed-frame timing pass
is claimed.

A bounded native return diagnostic is retained in
`build/n64/diagnostics/t2-well-return-native-segment-20261119-1`: four samples
from ticks 11,463–11,467 have maximum error 0.0162935 units under its declared
0.05-unit diagnostic gate. Four samples do not establish return-fluid parity.

The longer host diagnostic `build/n64/diagnostics/t2-after-well-20261119-1`
now collects HDKEY1, then stalls at tick 10,699 while diving back from WELL
into CROSS: (86.13, -6.39, 41.37), surface mode 3. The return fixture waits
without diving input. Diagnose native surface/gravity/return input before
changing physics. An ignored controller experiment,
`build/n64/diagnostics/t2-well-return-jump-20261119-1`, jumps from the dry shelf
before reentry. It returns through CROSS/DIVER to dry DUH with 5,000 points,
then passes SKALLEY2 and stops at tick 11,975 in BOOJUMP: `fell below the first
rotating pad`, near (73.77, -7.40, 45.38), 7,500 points. The shelf-jump return is now verified in native and ROM components above;
investigate the moving pads next. The later BOOJUMP portion remains host-only evidence. T2's level-specific T2.TSM mappings also remain absent from
the current MONTE.TSM-only gameplay reader; surface friction/damage fidelity
needs its own audit. Inventory icons, BODY_FADEAWAY, moving BOOJUMP, bumper
texture triggers, CONVOY/FUNNEL, T2 Pak capacity and all full-game gates remain
open. This component does not establish passive-return fluid parity or a complete T2 playthrough.
