# T2 bounded factory products and scripted cleanup

18 November 2026, `codex/n64-factory-pools`, based on merged PR #42.
Pinned M2 toolchain, ares 148. Game data, original-derived study output,
converted assets, ROMs, traces and captures remain ignored/private.

**PASS for the factory/component slice. N5 remains open.** Full T2 and T2X
now convert through the gameplay path. A direct T2X controller route reaches
the authored exit in ares after spawning all fourteen products, with no
pool rejection. This is an alternate-level component proof, not campaign
progression or normal T2 completion.

## Implementation and compatibility

Non-replacement factories reserve one dormant product lineage per authored
PRODUCE site. T2 data supplies seven gem slots, four SKFACT0 slots and three
SKFACTb slots. This is a storage policy, not a claim that arbitrary repeated
or cyclic production has a finite maximum. Reaching capacity is an explicit
runtime failure; periodic gameplay factories remain rejected by conversion.

MR64FC02 records sharing a factory event form a pool. Each message reserves
one available slot, including multiple messages before a drain. Draining
still requires recursive removal before reusing a lineage. Live products
are never overwritten. Product roots have independent key prefixes, so
another slot cannot alias a product's child. Temple replacements retain their
single proven slot and death-only producer checks.

OBJECT/DIE now dispatches authored actor shrink/lifetime behavior without
applying damage or stopping the controller during that lifetime. The native
generic-object message handler at 00462848 dispatches DIE_ACTIONS, rather
than health damage. The private study is
`local/n64/decomp/n5-object-die-dispatch.c`; no original-derived code was
copied into the portable engine. T2's seven skull products retain health 200
through cleanup. Other target kinds and actors without authored positive
lifetimes remain explicit converter failures for this new message.

Scripted lifetime uses the existing death clock fields while `alive` remains
true; rendering applies the authored depth curve without selecting combat
death animation. SV05 serialization stays unchanged. New assets retain their
own signature. Temple's fourteen bundles and all streamed music/effects are
byte-identical to the merged level-selection baseline.

## Actual ares component proof

Final private run:
`build/n64/level-runs/t2x-factory-pool-final-20261118-3`.
The converter, host feedback, ROM build and ares boot all run through
`scripts/n64/level_factory.sh`. The fixture starts at the first authored
room camera and uses ordinary movement, turning and attacks through the
shared input path. No enemy health, invulnerability or progression state is
injected.

| Check | Final result |
| --- | --- |
| ROM | 1,933,312 bytes; `MR64 DONE ok direct level factory exit frames=1629` |
| Actual exit | T2DOWNX, state 4, one life, two deaths; 1,000 points/one treasure |
| Production | 14 products, zero rejections; seven distinct skull slots observed |
| Portable state parity | 3,223 host/ROM rows, maximum position error zero, tolerance 0.000002 |
| Lifecycle parity | 18,541 host/ROM rows, all match within 0.000002 |
| Save/reset/load | Six host checkpoints, 4,941–4,995 bytes; bytes, joint/draw frames and subsequent replay preserved, including scripted lifetime at tick 2,100 |
| Rendering | 22 actual framebuffer captures; birth, gem and finish images inspected |
| Audio counters | 1,940,480 AI frames, peak 15,027, RMS 1329.3963; zero clipping/underruns, 30,720 audited cache samples with zero mismatches |
| Heap/timing diagnostic | 1,115,048-byte heap; logic 11.168 ms average/47.100 ms worst, draw 12.597/46.994 ms; not a completed-frame production gate |

`parity.json`, `lifecycle.json`, `audio.json`, `hashes.txt`, `host.log` and
`ares/log.txt` retain the measurements. The six checkpoints are ticks 429,
700, 1900, 2100, 2400 and 3000. Pak media and fresh-process reboot for these
assets remain unverified; these are host serialization/restore checks.

## Native comparison and limits

The completed native `spikes-boss-04` reference and the main-level earned
trace each observe seven simultaneously active SKFELLA0 products. All seven
portable constructor positions/velocities agree with the native constructor
within **0.000004**, tolerance 0.00001. The final comparison is in
`native-constructors.json` beside the run: first MR64L samples for each
SKFELLA0 actor slot are compared with each native object's first observed
XYZ/velocity. Source-driven slot counts and
separate native/portable checks are not a claim of native AI identity.

Later skull motion/collision still differs substantially. The native alternate
reference exits with zero points/treasures; the portable steering collects
one gem. Both finish with one life, but timings and paths differ. The initial
birth inspection camera is below the arena floor, matching the authored
factory anchor; these are inspection views, not native pixel comparisons.
The inherited HUD banner still says TEMPLE COMPLETE and requires N5 UI work.
Audio counters do not substitute for retained PCM captures.

Full normal T2 conversion is in
`build/n64/assets/t2-pools-final-20261118-1`: 47 rooms and fourteen factory
slots. It retains the eight missing-texture, twelve CONVOY conveyor and one
FUNNEL radial-force warnings. Unhandled normal-level actions remain two
body_fadeaway, three light intensity messages and four path/reset messages.
Normal T2 entry/progression/exit has not passed.

## Verification and reproduction

The host suite has **52 passing tests**, including simultaneous reservation,
pool saturation, slot reuse, scripted cleanup and independent template-root
coverage. Final suite log: `build/n64/factory-pool-tests-final-20261118-3.log`.

`factory-pools-baseline-final-20261118-1` passes fourteen deterministic bundles,
music/effects and all seven baseline ROMs. N3 routes are 5/5; the whole-recording
host result remains 63/125 (median 0.1574, p90 1.9501). The legacy walk remains a
diagnostic limitation: 37.764 ms average/61.022 ms worst, 1,374,992-byte heap.

The final-source complete Temple regression is
`build/n64/campaign/factory-pools-temple-final-20261118-2`. It passes 26,421
exact portable states and native room/score/kill/life/completion order, actual
body-depth matrices, strike records, regeneration, residency and audio-counter
checks. `MR64 DONE ok Temple complete frames=13230`. Earlier complete Temple
runs are retained separately; this is the final-source regression.

Activate private Python and the Xcode SDK per N64_RESUME, then:

```sh
python3 -m unittest discover -s tests
MR64_ENTITY_NAMES=SKB0,SKB1,SKB2,SKCOUNT,SKDEND,SKFELLA0 \
MR64_SNAPSHOT_TICKS=429,700,1900,2100,2400,3000 \
bash scripts/n64/level_factory.sh <fresh-label> t2 T2X.LEV fixtures.spikes_n64_boss
python3 n64/tools/mr64conv.py local/retail-us/DATA/t2.wpr build/n64/assets/<fresh>
bash scripts/n64/check.sh <fresh-label>
bash scripts/n64/temple.sh <fresh-label> n4_depth_temple
```

The component script uses an isolated filesystem/build directory and requires
actual completion, positive lives and product creation. The Temple replay
header is only the host feedback bootstrap; the fixture writes all actual
keys and tick durations into the new recording.

Earlier pool iterations are preserved under `t2x-factory-pool-20261118-*` and
`t2x-factory-pool-final-20261118-1/2`. Review found and corrected the initial
combat-death interpretation of DIE and overlapping template/child keys.
Their passing portable self-comparisons did not establish correct semantics;
the final run above uses the corrected code.

Next: normal T2 progression, authored conveyor/radial-force behavior, remaining
actions/textures and native motion/contact fidelity. Full-game performance,
Pak, campaign, menu, ending and secondary-emulator gates remain open in the
[coverage ledger](../../../N64_N5_COVERAGE.md).

## Halls boss projectiles, 28 November 2026

Two independent native WOODX fights (private wood-boss-10 and wood-boss-11) show the same four DIZZY and four EXPLODE births in MROOMX. Each run also has a persistent inactive copy of each in PRELOAD. Count distinct spans of consecutive ticks for each room, name and address, since the allocator reuses addresses. The first two DIZZY lifetimes measure 15.0159 and 15.0158 stage seconds. The first two EXPLODE lifetimes measure 15.0001 and 14.9911. Later products disappear sooner, the shortest after 0.7839 s. This observation alone cannot determine the cause of every early removal.

Both normal WOOD EXPLODE recipients have an authored LIFETIME of 15 and no DIE_ACTIONS. OBJECT/DIE dispatches that empty list. A finite flyer now starts a lifetime at placement or birth while combat death uses its independent delay. Empty DIE dispatch leaves the birth clock alone. Flyers with distinct authored death behavior retain the previous death representation. A synthetic factory test on host and actual MIPS exercises birth, elapsed time, an empty DIE during flight, natural removal and a second generation with the full clock. The existing scripted shrink/lifetime and timed-force cases also passed. All 186 host tests passed. The private receipt under build/halls-entry/flyer includes the ares result for n5_timed_factory.z64 and a byte comparison of the entire regenerated Temple filesystem with the reviewed stick candidate.

Normal WOOD baked-light conversion now reaches the factory producer check. MBOSS places its MFACT and MEXFACT PRODUCE commands in the land controller's THROW0_ACTION and THROW1_ACTION lists. Later commands in each list address the boss again after 16 seconds. These lists need runtime dispatch and a normal route exercising it. With scene lighting enabled, DLIGHT targets one placed child and a second child reserved for the produced actor. Support for light fades across those live generations and full stage startup remain open.

### Halls projectile light attachment

Two new isolated original-engine WOODX boss sessions reached the final face
kick and 10,000-point award. In the world-frame run the four DIZZY births
each had exactly one DLIGHT child in MROOMX. Their inclusive tick spans
were 207–1,020, 1,177–1,937, 2,062–2,877 and 4,286–4,345. Across all 2,451
sampled ticks the child and actor had identical update-active flags, and all
three coordinates of the light's world-frame translation exactly matched the
actor's position getter. The actor address was reused all four times while
each light had a different address. A distinct PRELOAD light existed outside
these live spans. The observations support spawning and retiring an attached
point light with each live projectile generation. Its fractional intensity
was not recorded. A cartridge implementation and normal Halls entry remain open.

The private captures are in `build/native/halls-light-frames-20261128/` and
`build/native/halls-light-generations-20261128/` in the main checkout. Repeat
the [WOODX original fight](../../M7/live-halls/RESULT.md) with
`MONTE_ENTITY_WORLD_FRAME=1`, include `DLIGHT` in the entity filter, and
pair records by tick and home room. The light has no position getter, so use
its world translation columns. Compare those with DIZZY's x, y and z.

### Halls projectile lights on the cartridge

A fresh original WOODX boss fight tracked DIZZY with DLIGHT and EXPLODE with MEXLIGHT. Each projectile appeared four times. Its point light shared its activity on every one of 2,451 DIZZY samples and 1,820 EXPLODE samples. Each light was inactive on its birth sample. Every sampled child translation matched its owner's position getter on all three axes. Both factory product definitions, including the child controls and placements, compare identically between the normal WOOD and alternate WOODX layouts.

The converter now distinguishes these two produced lights from their placed PRELOAD namesakes. A birth or removal resets only the affected light's controller, fraction and list membership. Messages to a dormant slot leave it unchanged. During play the lights follow the current actor origin. The source light programs retain DIZZY's color controller and EXPLODE's intensity flicker.

The host and the MIPS component probe each checked all 4,838 ticks of recorded actor movement, the 4,263 active light positions and all eight generation boundaries. Both verified independent reset and a synthetic fade challenge through ordinary event messages. The MIPS serial log ended with `ok Halls projectile light generations`. The original movement was supplied to this isolated lighting comparison. The test did not drive the boss controller or boot the normal WOOD stage.

A second original run with the optional read-only `MONTE_ENTITY_LIGHT_STATE=1` observation recorded fractional intensity, fade status, target and rate. On its first birth DIZZY began at zero toward one at ten units per second. It reached 0.160000011 on the next tick. EXPLODE began at one, then measured 0.843999982 during its first fade toward 0.35. These original fractions have not yet been compared against dispatch from the normal cartridge boss controller. Both scene-light targets now convert as live children. Full WOOD conversion next requires its authored MBOSS throw lists to dispatch factory production.

Prepare the archived comparison with `python3 n64/tools/halls_light_fixture.py local/retail-us/DATA NATIVE_RUN_DIRECTORY FS_ROOT/halls-light`, then build the `n5_halls_light.z64` target with that FS_ROOT. The original trace must include both projectiles and both lights, their world frames and original fixed-clock campaign rows. The private world and intensity traces are in `build/native/halls-projectile-children-ab` in the main checkout and `build/native/halls-fractions` in the halls-light-attachment worktree. The component run is in that worktree under `build/halls/ares`. All 196 host and 10 script tests passed.
