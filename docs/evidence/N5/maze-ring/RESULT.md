# Timed skull maze, hidden-key locks and brass ring

19 November 2026. N5 component; complete T2 and the full-game goal remain open.

## Change and reproduction

The unchanged portable full fixture died from damage at the first MZRIGHT
turn with 0.08 health. Its native steering durations reached the skull at a
different phase after the preceding fights and puzzles. The portable fixture
now observes the authored bouncing bodies before crossing: the first skull
near X=64.002426 passes the 14.16–14.47 window while falling, and the second
near X=67.605110 passes that window while rising. Ordinary directional inputs
then follow the existing waypoints. There are no supplied player positions
or scripted damage/pickup outcomes.

A `maze_turn` hook keeps the native fixture's existing steering as its default.
The portable full route and a normal-start ring component share the phase
observer. The component also turns normally after pickup to capture a raised
keyhole instead of ending with the camera against the north wall.

Use the private Python/Xcode environment from N64_RESUME, then run:

```sh
bash scripts/n64/ring.sh <fresh-label>
```

Changes are limited to controller fixtures, the component harness and checks.
The portable kernel, converter and save format are unchanged from wrapped-bumper
merge `1593ba8` (PR #52). All seventeen T2 binary bundles, including save ID
`af09ac61`, are identical to that slice, as recorded in
`build/n64/inventory/t2-ring-assets-20261119-2.json`. Temple's 30.3627056-fps /
5,629,952-byte AV proof, earned Pak/reboot and baseline/control proofs remain
applicable; they are reused rather than represented as fresh runs here.

## Actual ROM and save evidence

`build/n64/level-runs/t2-ring-final-20261119-2` passes:

- 19,278 exact host/ROM player/swimming states through normal start, both
  hidden keys, FUNNEL return, MZENTER, MZRIGHT, MZT, MZEXIT and MAZER.
- 134,946 exact inventory counts. HDKEY1 changes 0→1 at tick 10,434, 1→2 at
  16,027, 2→1 at 18,807 and 1→0 at 18,986. Both decrements occur inside actual
  authored consuming gates. SKEY changes 0→1→0; RING changes 0→1 at 19,197.
- An actual 17,668-byte snapshot/reset/load/rewrite at tick 18,807, inside
  the first consuming lock with one key left. Continuation spends the second
  key once and collects the ring. Six host restores include ticks 18,825
  between the consumptions and 19,050 after both keys are spent.
- 6,156 actual MAZER body-target rows match host activation/position state
  within 0.000051 (host target output has four decimal places). Repeated
  KEY1/KEY2 names on the two pedestals are compared as complete groups.
  The two selected keyhole maxima are Y=17.896402 and 17.921331; RING's
  enabled state changes 1→0.
- Health remains 0.0808 from MZRIGHT entry through the final ring view.
  Ending: MAZER, stage 447.994110, 11,000 points, twelve treasures, three
  lives, zero deaths and full air.
- All 61 framebuffer captures inspected in six contact sheets, including
  maze passage, the initially visible ring and the final raised-keyhole view.
  This is rendering evidence alongside the inventory/target checks; native
  pixels and inventory-icon fidelity are not claimed identical.
- Audio: 9,916,416 frames, peak 14,947, RMS 1459.1414, zero clipping or
  underruns and zero mismatches in 61,440 audited samples.

The private ROM is 4,374,528 bytes, SHA-256
`b77c4d6cb3006dd5782b213c774f043bd09a646af892dd4b9832bfd6cd5ffc0a`.
The snapshot remains above the 14,336-byte Pak limit; this component does not
establish T2 Controller Pak capacity or fresh-process continuation.

The earlier `t2-ring-final-20261119-1` passes the state/save checks with 19,221
states, but its late camera views face the wall. It is retained. The second
run adds the ordinary post-pickup turn and allows the second keyhole to reach
its full stop. All 66 tests pass in `build/n64/t2-ring-tests-20261119-1.log`.

## Native comparison and next requirement

The completed native reference `build/native/spikes-earned-01` reaches the
same two locks and ring. Native keyhole maxima are Y=17.8964043 and 17.9213352.
Native pickup is near (57.0323524, 17.3812904, -48.266655); portable pickup is
near (57.062748, 17.385824, -48.286217), within 0.037 world units. Native has
10,000 points/ten treasures/three lives/health 0.078400135 there; portable has
11,000/twelve/three/0.0808. Timing, paths, pickups, damage and pixels differ.
Private comparison: `build/n64/inventory/t2-ring-native-outcome-20261119-2.json`.

The public full fixture reproduces the earlier private timing probe exactly
through its later failure: host CSV and controller recording are byte-identical
in `build/n64/diagnostics/t2-maze-public-full-20261119-1/parity.json`. It takes
the existing ordinary BEACH recovery after a return-maze death, collects WATKEY
and reaches TANK. It stops after 25,545 fixture ticks (final trace row 25,546)
while trying to descend toward the wheel: 13,500 points, fifteen treasures,
two lives and one death. Those later outcomes remain host-only.

Next investigate the TANK surface/dive transition from native command/state
traces. Native pitch begins changing while the reported locomotion is still
surface mode 3; the corresponding portable surface rows retain zero pitch.
This observation is a diagnostic lead, not a completed fluid-parity claim.
BODY_FADEAWAY/inventory UI, texture triggers, fluid fidelity, moving-bumper
activation, FUNNEL/CONVOY forces, surfaces, T2 Pak capacity, later T2 rooms and
all remaining campaign/bonus/UI/assembly/performance/emulator/hardware gates
remain open.
