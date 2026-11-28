# CONVOY capsule platforms

Status: **PASS — normal-start ROM boarding/ride/moving restore/SWITCHD,
native/C comparison, Temple AV, Pak continuation and baseline. Full N5 stays open.**
Based on `5a06e2c`, branch `codex/n64-t2-conveyor`, 19 November 2026.

## Implementation

The existing 64-byte path slot gains a typed capsule payload (kind 7): start
distance, velocity, two radii, axis and endpoints. Body/instance sizes remain
unchanged, as does the SV05 snapshot format. Existing `linear[]` values retain
the conveyor distance. Initialization, restart and factory reset use its
own start field. The converter admits equal positive radii, distinct endpoints,
a perpendicular axis and `orient_along_length=false`. Other profiles fail
explicitly; later levels still require their own behavioral evidence.

The capsule traverses A's half-circle, the outbound straight, B's half-circle
and the return straight. Distance advances in ten float32 additions per tick;
rotation follows the capsule phase and composes with authored BODY_ROTATION.
Inactive rooms pause the clock; scripted awake paths retain existing behavior.
The initial prototype's once-per-frame and double updates drifted by roughly
0.005 units. Substep rounding matches the observations below.

T2 changes only `objects.bin`/`saveid.bin`, to **`78d03c25`**. Seventeen bundles
match in a second conversion; T1's fifteen and T2X's fourteen binary bundles
match their preceding assets. See the private audit
`build/n64/inventory/t2-conveyor-bundles-20261119-1.json`.
No disc/extraction or original-derived engine code changes. Game-bearing
assets, native traces, recordings, ROMs and captures remain private/ignored.

A longer earned restore exposed an existing inactive-child placement bug:
a messaged parent continued moving outside visible rooms while its children
kept an obsolete world position. Snapshot reconstruction recomposed them and
changed their pose. The runtime now recomposes inactive descendants when a
parent changes, retaining their paused local path clocks. A synthetic
three-generation test verifies the clocks, previous/current frames and rebuild.
The ordinary 31,057-state route is byte-identical before/after this fix:
`build/n64/inventory/t2-conveyor-initial-parity-20261119-1.json`.

## Native observations and production C comparison

The fresh original native run
`build/n64/ref/t2-native-conveyor-exit-20261119-1` boards a descending plate,
rides above the final rail and drops into SWITCHD, stopping at fixture tick
32,350 (entity/campaign rows can include its following observation). It ends
with 17,500 points, 21 treasures, two lives and full health. This uses ordinary
controller input, with no teleport or injected state. Its ESCAPE shelf approach
continues the same held steering by 0.55 s when still climbing the tread.

Reproduce with:

```sh
bash scripts/n64/native_conveyor.sh <fresh-native-label>
python3 n64/tools/check_conveyor_reference.py <native-output> <converted-assets> <fresh-output>
```

The checker feeds the converted instance and external tick durations into the
production C body-path kernel. It supplies no player/controller state. Native
matrices are transposed from their stored column-major order. All twelve
platforms over ticks **31,203–32,350** match: **13,776 poses**, maximum position
error **0.000023**, maximum matrix-component error **0.000007639**. Gates are
0.001 units and 0.0001 respectively. Report:
`build/n64/diagnostics/t2-conveyor-native-final-fit-20261119-1/result.json`.
The earlier 11,496-pose native ride window passes independently in
`t2-conveyor-c-fit-20261119-3` under the same diagnostics directory.

Two wrong-model controls are rejected: speed 3 instead of the authored 2.5
reaches 8.905868 units position error; disabling rotation reaches 1.968912
matrix error. Retain
`build/n64/diagnostics/t2-conveyor-native-faults-20261119-1/report.json`.
The private template census inventories six distinct authored simple-conveyor
profiles, including unequal/zero move radii and `orient_along_length=true`;
those unsupported variants are not silently approximated.

The portable fixture lands 0.35 units east of the moving target and follows
that offset, using ordinary directional/jump controls. The unchanged native
fixture's central landing reaches an inverted plate's sloping underside too
far west in the portable contact model and slides away. That failed route is
retained in `build/n64/diagnostics/t2-conveyor-public-full-20261119-1` and its
bounded contact diagnostic. General native/portable contact parity remains
open; path parity and controller outcome are separate claims.

## Actual ROM and saves

Final private component: `build/n64/level-runs/t2-conveyor-final-20261119-3`.
Reproduce `bash scripts/n64/conveyor.sh <fresh-label>`.

- **31,057 exact player states**, including **1,235 CONVOY ticks**.
- **14,820 exact platform rows**, all twelve instances, with distance,
  enable state, full composed matrix and translation; every platform moves.
- **186,342 target rows**, **217,399 inventory counts**, full angular/vitals
  and rope attachment/velocity/cooldown parity. Both earned appearance
  restores and the attached rope restore still pass.
- **Actual moving ROM restore tick 30,569**, **17,666 bytes**, after normal
  boarding and before the last rail. Restart/load/rewrite is byte-identical;
  continued motion and ordinary input reach SWITCHD. Six host restores include
  an attached rope at 26,850 and the moving plate at 30,600, preserving every
  body and actor draw transform.
- Final SWITCHD position `(135.302124, -0.777223, 76.476089)`, stage
  719.845581 s, 17,500 points, 21 treasures, two lives/one death, full health.
- **118 actual captures verified**. All 118 images from the preceding run were
  inspected across ten contact sheets, including boarding, inversion, ride,
  moving restore, final rail, exit and HUD. Every final PNG is byte-identical;
  the final SWITCHD image was also inspected directly. Audit:
  `build/n64/inventory/t2-conveyor-final-images-20261119-1.json`.
- Actual audio: **16,882,176 frames**, peak **15,654**, RMS **1,523.6891**,
  zero clipping/underruns, **153,600** cache samples audited with zero mismatch.
- ROM **4,472,832 bytes**, SHA-256
  `86502425c997eb12637c71decbbb2ece3c9c8eb4330acf525fce76a1260d8958`.
  The 17,666-byte T2 snapshot still exceeds the two-copy Pak payload capacity;
  heap snapshot success does not establish T2 Pak support.

The initial `t2-conveyor-rom-20261119-1` stops at the newly exposed inactive
child transform mismatch; it is retained. Run `t2-conveyor-rom-20261119-2`
passes the actual in-ROM route and restores but its extractor fails because
new platform telemetry reused the existing campaign prefix. The final run
uses distinct `MR64CV` records and passes the unmodified campaign extractor.
Its normal input/player/entity artifacts and all images match run 2 exactly;
only the diagnostic name and corresponding binary text differ.

**74 tests pass**, including converter profile rejection, inactive/on/off/
reverse/wrap/reset clocks, matrix geometry, duplicate/nonfinite row rejection,
and the three-generation inactive-child regression. Final log:
`build/n64/diagnostics/t2-conveyor-suite-final-20261119-3.log`.

Eight fault controls reject missing/duplicate path rows, wrong distance,
nonfinite matrix, missing/misdated/empty moving ROM restores and a missing
moving host restore. These isolate the new conveyor gates; inherited
rope/appearance gates pass separately in the actual full component result.
Retain `build/n64/diagnostics/t2-conveyor-checker-faults-20261119-1/report.json`.

## Ordinary route and remaining work

The longer ordinary host run
`build/n64/diagnostics/t2-conveyor-host-exit-20261119-2` also defeats all three
SKBROOM skulls, raises SKDEND and reaches the authored T2DOWN completion state
at tick 34,052, with 18,500 points, one life/two deaths and about 0.02 health. That is
host-only onward evidence. Its extra score/treasure relative to older native
full runs remains visible. Complete T2 ROM/campaign verification is still open.

Current shared-kernel Temple regression
`build/n64/campaign/t1-conveyor-av-20261119-1` passes **26,529 exact states**,
native event order, regeneration, animation, residency, music and effect order.
All **13,270 submitted frames complete**, at **30.3508619 completed fps**;
recorder-inclusive footprint **5,646,336 bytes / 8 MiB**, static end 585,448.
All four actual opening/enemy/boss/exit AV images were inspected. Audio:
**14,064,640 frames**, peak **19,593**, RMS **1,700.4627**, no clipping or
underruns, **30,720** cache samples audited with zero mismatch. Local hitches
remain visible (worst logic 60.021 ms, draw 74.855 ms); the passing average
retains the same accepted performance scope as the earlier Temple baseline.

The fresh current-kernel Pak reader
`build/n64/campaign/t1-conveyor-pak-reader-20261119-1` passes **2,529 exact
continuation states**, from the existing earned 13,852-byte checkpoint.
All four reader images were inspected. Its audio passes **1,339,392 frames**,
peak **14,002**, RMS **1,860.9775**, no clipping/underruns, **30,720** cache
samples audited with zero mismatch. The read-only Pak remains SHA-256
`dc09428cef083b7cf3f4fbfa48ebfdf562ca180b113c4a25b37f2c7badadaceb`.
The full Temple trajectory/tape match the preceding rope milestone exactly;
twenty staged asset/recording bundles match the verified preceding Pak reader
and its audited writer mapping, and the tape matches the earned writer:
`build/n64/inventory/t1-conveyor-pak-reuse-20261119-1.json`. Earlier earned
writer/reboot and controls/media checks are reused at that explicit scope:
T1 assets, save encoding, menu, input and Pak I/O code are unchanged. The fresh
reader and full AV run cover this shared path/derived-placement change.

Current `build/n64/runs/t1-conveyor-baseline-20261119-1` passes deterministic
core/optional/music/effect conversion, all **seven ROMs** and required N3
routes **5/5**. Whole-recording host **63/125** and legacy `n4_walk`
**36.689 ms average / 57.443 ms worst** remain diagnostics, not 30 fps gates.
Baseline log: `build/n64/diagnostics/t1-conveyor-baseline-20261119-1.log`.
This accepted component leaves the full-game goal active. Full-game coverage, other conveyor profiles,
FUNNEL radial force, texture triggers, inventory UI/other fades, moving bumper
activation, surface mappings, broader rope/fluid/contact parity, T2 Pak
capacity and all remaining N5 completion gates stay open.

## Halls of Montezuma outbound passage, 28 November 2026

The three CONNIE platforms in CONMAN translate along a straight segment and rotate in place at its ends. The authored zero translation radius and positive turn radius set distinct geometry and timing. Their local X follows the tangent and local Z follows the turn axis. TOCONMAN issues the reverse-direction command before Max enters CONMAN.

The native Halls playthrough and production host C kernel agree on 926 consecutive ticks per platform (19068–19993, instances 178–180). These 2,778 position/matrix comparisons include the first activation and outbound traversal, up to the next direction change. Maximum position error was 0.000016 and maximum matrix element error was 0.000001744, within the existing 0.001 and 0.0001 limits. Private receipt: `build/halls-entry/outbound-check/result.json`. All 185 host tests passed.

Full WOOD conversion now gets past the conveyor. Scene lighting conversion encounters a DLIGHT message targeting objects 422 and 437 that the compiler cannot resolve as placed lights. The baked-light path encounters OBJECT/DIE on EXPLODE objects 425 and 440 without an authored positive lifetime. Full stage loading, a cartridge playthrough and subsequent direction changes remain open.
