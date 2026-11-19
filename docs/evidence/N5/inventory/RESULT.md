# T2 inventory-conditioned maze entry

Status: **PASS — normal-start key/return/maze-lock component in ares; full T2 and N5 remain open.** Branch `codex/n64-t2-inventory`, based on
`e0aa969` (PR #47), 19 November 2026. Complete T2 and N5 remain open.

## Behavior and compatibility

Rotating pickup feedback now reports the body's enabled state and a stable
per-body identity. Previously every moving body was reported active, and
anonymous bodies shared an empty identity. The route incorrectly reported SKEY
as uncollected even though the pickup trace showed collection at tick 7,351.

The converter emits optional `MR64IV01` when a level contains inventory
conditions: named item hashes, pickup bindings, required quantities and consume
flags. T2 has seven item names, 129 pickup bindings (including reserved factory
products) and seven conditioned zones. Unknown condition types, malformed
quantities/flags, duplicate bindings and missing required configuration fail.
Exports without conditions emit no inventory bundle and preserve their bytes.

Pickups add one item to the named stock. On a fresh zone entry, stock must meet
the authored threshold before actions run. INV_DELETE removes **one**, even
when the required threshold is larger; a nonconsuming condition retains stock.
Occupying a blocked zone does not become a new entry when stock changes.
Restart clears inventory; death retains it along with existing earned progress.
The private source study is `local/n64/decomp/n5-inventory-condition.c`:
condition check `4624fc`, one-item deletion `462534`, condition parsing `447f9c`
and entry dispatch `446a44`. These addresses are metadata; no original-derived
source enters the engine.

SV05 feature bit 2 adds an item-count u16 and one u32 per configured item, after
the optional swimming appendix. Header flags 0/1 retain their previous formats;
flags 2/3 support dry/wet inventory. Unknown flags, unconfigured inventory and
mismatched item counts fail before applying state. Legacy layouts reset inventory
to empty. Static inventory configuration changes the asset ID. T2's 30-byte
appendix does not change the Controller Pak's 14,336-byte two-copy write ceiling.

Inventory icons and BODY_FADEAWAY remain **unimplemented**. The native fixture
formerly waited for inserted-key activation; the portable fixture instead checks
the actual SKIN door height. The native fixture's default criterion remains
unchanged. This proves the inventory-controlled path opening, not inserted-key
visual fidelity or a complete inventory UI/cross-level transfer policy.

## Native and actual-ROM evidence

Reproduce using the private Python/Xcode SDK environment:

```sh
bash scripts/n64/inventory.sh <fresh-label>
bash scripts/n64/native_inventory.sh <different-fresh-label>
```

The first native reference, `build/n64/ref/t2-native-inventory-return-20261119-1`,
passes ENDOR key collection, reverse BOPPER pads, return BEACH platform and the
MZENTER lock. It finishes at tick 11,196, 223.089813 seconds, 2,500 points,
one treasure, three lives and health 0.943600297. The corresponding initial
portable run finishes after 10,319 input ticks, 202.407120 seconds and health 1.
Their route controllers independently steer; this is not same-input native
trajectory, damage or timing parity.

Initial actual ROM: `build/n64/level-runs/t2-inventory-final-20261119-1`.
10,320 exact portable player states, 72,240 exact item rows, six host restores
(17,598–17,604 bytes), and the actual 17,598-byte earned-key reset/load/rewrite
at tick 7,351 pass. SKEY changes 0 → 1 at tick 7,351, then 1 → 0 inside the
consuming gate at tick 10,147. The host door rises 2.3319 units. All 19 retained
frames were inspected; the final view faces a wall, so it does not establish
visible door opening. A targeted second run adds actual lock-target transform
telemetry and turns the camera toward the door.

The first wrapper's final checker failed to import the repository package.
Adding its root to the checker path fixes invocation; rechecking retained output
passes. The first host return trial also waited for the unsupported inserted-key
visual; the actual key had already been consumed and the door was moving. Both
failures remain in their original logs.

Final run: `build/n64/level-runs/t2-inventory-final-20261119-2`. The fresh
wrapper passes end to end. All **10,404 player states** match host/ROM exactly,
**72,828 item-count rows** match exactly, **10,404 swimming rows** match within
0.000002 and **52,020 puzzle-target rows** retain the existing 0.000051
position/exact-enabled gate. All 427 BENDER rows remain submerged. SKEY's
7,351/10,147 acquisition/consumption ticks and the six host/actual-ROM restores
remain as above. The door reaches **Y=16.974085** in actual ROM target telemetry;
its host rise reaches 2.4 units. Native final door Y=16.9740849 differs from
the logged ROM value by less than 0.000001. All **19 final captures** were inspected; the
last view now faces the open passage and the first maze skull. Inserted-key
BODY_FADEAWAY and inventory icons remain absent.

The final native comparison, `build/n64/ref/t2-native-inventory-return-20261119-2`,
passes the same route/validator and camera turn: 11,316 ticks, 225.010590 seconds,
2,500 points, one treasure, three lives, no deaths, health 0.943600297. Portable
finishes after 10,403 input ticks at 204.423294 seconds with the same score,
treasure/lives/deaths and health 1. Its final floor is 0.012534 units lower.
These remain independent feedback routes, not whole-route native parity.

Actual AI output: **5,710,848 stereo frames**, peak 16,132, RMS 1,566.5456,
zero clipping/underruns; 61,440 coherent-read samples have zero mismatch.
Native PCM identity, synchronized audio export and full T2 completed-frame/
memory gates remain separate. ROM **4,358,144 bytes**, SHA-256
`fc08b2ce8758ae6f09a75a49519b73ea34c40a58e9ea31c3d04e9d807b3568b8`.

## Regressions and next requirement

61 tests pass in `build/n64/t2-inventory-tests-20261119-3.log`. New synthetic
coverage includes missing stock, thresholds above one, one-item consumption,
nonconsuming gates, held occupancy, reentry, malformed/atomic configuration,
restart, case-insensitive item names, optional export and invalid quantities.
The focused follow-up in `build/n64/t2-inventory-focused-20261119-4.log`
passes four tests after extending held-occupancy and item-count mismatch checks.
Snapshot checks cover inventory-only/combined feature flags, round trips,
legacy defaults and missing configuration, alongside existing corruption tests.

Fresh Temple `build/n64/campaign/t2-inventory-temple-20261119-1` passes
26,421 exact portable states, native event order, regeneration, residency,
music/effects and audio checks. The seven-ROM baseline in
`build/n64/runs/t2-inventory-baseline-20261119-1` passes fourteen deterministic
bundles/music/effects, N3 routes 5/5 and whole-recording host segments 63/125.
Legacy N4 walk remains 37.713 ms average/59.016 ms worst; this is not a new
full-game timing pass. A fresh T2 repeat export has identical inventory,
events and save-ID bundles after the converter's case-insensitive type fix.

The longer host route in `build/n64/diagnostics/t2-after-inventory-20261119-1`
passes key collection and takes the lower SKALLEY/DUH/DIVER route. It stops at
tick 10,399 near CROSS (86.19, -6.97, 41.01), unable to surface through the WELL
shaft. That is the next progression investigation; this is host diagnostic
evidence only. Inventory icons, BODY_FADEAWAY, moving BOOJUMP gameplay, bumper
texture triggers, CONVOY/FUNNEL, underwater reentry fidelity, T2 Pak capacity
and remaining campaign/bonus/UI/assembled-ROM/full-game gates remain open.
