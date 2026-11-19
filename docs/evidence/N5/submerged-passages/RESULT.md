# T2 submerged BENDER passage

Status: **PASS — normal-start passage component in ares; complete T2/N5 open.**
18 November 2026, branch `codex/n64-t2-submerged`, based on `d71f105` (PR #44).
This extends the [swimming opening](../swimming/RESULT.md) through BENDER
into BEACH. It does not establish normal surface fidelity or onward dry play.

## Change and source evidence

BENDER uses WATER_ZONE rather than NORMAL_WATER_ZONE. The converter now retains
both classes and their enabled, parent-oriented box frames. Normal volumes
continue to expose a surface; passage volumes keep the player submerged
throughout their authored bounds and test the player's point without extending
by the normal surface band. T2 contains six normal and four passage volumes;
Temple contains neither class. Tilted/reflected/attached frames remain explicit
conversion failures. Only BENDER receives new passage gameplay evidence here.

The completed native campaign independently contains 361 consecutive BENDER
rows, all locomotion mode 2, with declining air. Its private census is
`build/n64/inventory/t2-bender-water-20261118-1.json`. A fresh native run with
the new controller also has 361 BENDER rows, all mode 2. This supports the
passage behavior; the general fluid-force model remains fitted and incomplete.

The N64 controller fixture fixes a harness deadlock near vertical targets:
turning already stops inside a 0.1-unit horizontal band, so stroking must also
allow that band without demanding horizontal yaw alignment. The original
native fixture remains unchanged. The new native/portable comparison uses
`fixtures.spikes_n64_beach`; the complete-route wrapper reuses this steering.

## Actual component proof

Private ROM run: `build/n64/level-runs/t2-submerged-beach-20261118-2`.
Reproduce with the private Python/SDK environment:

```sh
MR64_SNAPSHOT_TICKS=1200,1450,1700,3000,3300,3650 \
bash scripts/n64/swimming.sh <fresh-label> fixtures.spikes_n64_beach BEACH
```

- The normal T2 start reaches both WORKS buttons, crosses BENDER and enters
  BEACH with 1,500 points, three lives and no deaths after 3,703 input ticks.
- All **3,704 player states** match exactly at logged precision. All **3,704
  swimming rows** match within 0.000002; all **18,520 target rows** match enabled
  states exactly and positions within 0.000051 (four-decimal host entities).
- All **428 BENDER rows** are underwater mode 2. The ordinary WORKS mask/door
  transitions and 15.999986-unit pool rise continue to pass. Final BEACH air
  is 0.982834, minimum air 0.317843.
- Six 16,864–16,870-byte snapshots survive reset/load and byte-identical rewrite,
  including derived body/animation transforms. Ticks 3,000/3,300 cover BENDER,
  and 3,650 covers BEACH. This remains host evidence, not T2 Pak support.
- The ROM reports `ok swimming component`, **1,854 rendered frames** and eleven
  retained framebuffers. All eleven were inspected: BENDER's enclosed passage,
  ramp, BEACH underwater view and water surface render; the air readout declines
  to 41% in BENDER and recovers on exit.
- AI counters: 1,863,168 stereo frames, peak 15,299, RMS 1,066.8345, zero clipping
  or underruns; 30,720 audited cache samples have zero mismatch. No exported
  synchronized PCM or completed-fps/full-memory gate is claimed.
- ROM SHA-256:
  `e01133f2c1bb55490b483f804e6e072aff928239070ae8dd9208535003077248`
  (4,276,224 bytes).

## Native comparison and limits

Fresh native run: `build/n64/ref/t2-native-submerged-beach-20261118-2`.
The original BEACH verifier passes (`post-verify.json`). It completes the same controller fixture at 92.824303 seconds versus portable
76.975723. Both retain 1,500 points and three lives; combat timing and health
remain different (0.65 native, 0.95 portable). BENDER spans 8.640747 native
seconds versus 7.583808 portable seconds. These are separate closed-loop input
streams, not identical-input trajectory parity.

Surface behavior differs materially: native finishes in surface mode 3 at
Y=9.564926 with air 1; portable finishes dry at Y=11.238924 with air 0.982834.
Native minimum air is 0.038921 versus portable 0.317843. Normal-water forces,
surface transition/retention and complete motion/contact fidelity remain open.
The first native setup attempt omitted the SKG_ENTER entity required by the
fixture and failed the guard check; that failed evidence is retained as `-1`.

The longer controller route is retained in
`build/n64/diagnostics/t2-after-submerged-20261118-1`: it passes BENDER/BEACH,
then times out at tick 4,057 / 85.45 seconds while swimming toward the shallows,
near (38.594, 7.648, -7.406). Investigate surface-mode retention and dry-beach
entry next. CONVOY, FUNNEL, remaining actions/textures, T2 Pak capacity and all
other N5 campaign/bonus/full-game gates remain open.

## Regressions

55 tests pass in `build/n64/t2-submerged-tests-20261118-2.log`, including fully
submerged volume boundaries and the vertical-controller deadlock. The previous
slice's seven baseline ROMs and actual Pak/reboot proof remain separate; this
slice does not change dry save bytes or Pak policy. Temple integration `build/n64/campaign/t2-submerged-temple-20261118-1` passes
26,421 exact portable states, native room/score/kill/life/completion order,
regeneration, residency, music/effects and audio checks. The focused three
swimming tests also pass after the final fixture/validator adjustments in
`build/n64/t2-submerged-focused-20261118-3.log`.
