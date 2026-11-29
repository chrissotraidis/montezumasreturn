# N5 coverage ledger

Updated 19 November 2026. N5 is **open**. The [continuation loop](N64_SOL61_LOOP.md)
defines completion; this ledger keeps the initial `t2` work in full-game context.

## Source inventory

`python3 n64/tools/inventory_levels.py local/retail-us/DATA build/n64/inventory/<fresh>.json`
inventories every level-bearing WPR, hashes archives and records, counts resource
types, and retains records the strict parser cannot yet load. The current report,
`build/n64/inventory/n5-20261118-1.json`, contains **18 archives and 28 records**:
nine campaign defaults, nine X alternates, WATERB, and nine bonuses. Inventory
is source coverage evidence, not conversion or runtime evidence.

Campaign order and native finishes come from the
[earned native campaign](evidence/M7/campaign-chain/RESULT.md). Archive mapping
is corroborated by each native trace's `level` column.

| Campaign stage | Archive and records | Current N64 evidence / next requirement |
| --- | --- | --- |
| Temple | t1: T1, T1X | T1 complete in ares under [N4](evidence/N4/completion/RESULT.md); [authored drums/current-asset Pak regression](evidence/N5/wrapped-bumpers/RESULT.md) passes; T1X normal entry/progression not verified |
| Cat Caves | rec: REC, RECX | Records parse; [initial conversion stops on three finite body/force-zone products](evidence/N5/axis-radial/RESULT.md); gameplay NOT RUN |
| Lair of the Lavalord | un: UN, UNX | Records parse; conversion/gameplay NOT RUN |
| Dragonfly Dungeon | water: WATER, WATERB, WATERX | WATER/WATERB parse; WATERX has absent DROPINX link; conversion/gameplay NOT RUN |
| Monkey Madness | platter: PLATTER, PLATTERX | PLATTER has absent PLATEND link; PLATTERX parses; conversion/gameplay NOT RUN |
| Aztec Circus | flingy: FLINGY, FLINGYX | Default has absent TRAPSEC link; alternate has absent TOBOSS link; conversion/gameplay NOT RUN |
| Spikes 'n' Skulls | t2: T2, T2X | Both gameplay conversions pass; [T2X factory/exit component passes in ares](evidence/N5/factory-pools/RESULT.md), native motion/score differences explicit; [normal-start WORKS swimming/buttons pass](evidence/N5/swimming/RESULT.md); [BENDER passage to BEACH passes](evidence/N5/submerged-passages/RESULT.md); [normal-water surface/dry BEACH/platform to BALL passes](evidence/N5/surface-buoyancy/RESULT.md); [BALL/BOPPER to LILINK passes](evidence/N5/bumpers/RESULT.md); [SKEY/return/MZENTER lock passes](evidence/N5/inventory/RESULT.md); [WELL hidden key/return passes](evidence/N5/well-passage/RESULT.md); [mixed-face rotating-pad contacts to HDKEE pass](evidence/N5/mixed-model-faces/RESULT.md); [guard defeat/second hidden key/bar return passes](evidence/N5/walker-support/RESULT.md); [wrapped FUNNEL bumpers/return to MCEAST passes](evidence/N5/wrapped-bumpers/RESULT.md); [timed maze/two hidden-key locks/brass ring pass](evidence/N5/maze-ring/RESULT.md); [SW03 steering/air, post-ring recovery, earned WATKEY/TANK wheel, two actual ROM restores and 91 captures pass](evidence/N5/swim-orientation/RESULT.md); [earned appearances/rope pass](evidence/N5/bull-rope/RESULT.md); [CONVOY boarding/ride/moving restore/SWITCHD pass](evidence/N5/conveyors/RESULT.md); [normal full T2/exit component passes](evidence/N5/t2-completion/RESULT.md), with native fidelity limits explicit; [earned compact T2 Pak/reboot/fallback passes](evidence/N5/sparse-pak/RESULT.md) |
| Rat Race | christ: CHRIST, CHRISTX | Records parse; conversion/gameplay NOT RUN |
| Halls of Montezuma | wood: WOOD, WOODX | WOOD parses; WOODX has invalid FLM reference; conversion/gameplay NOT RUN |
| Bonus 1–9 | bonus1–bonus9: BONUS1–BONUS9 | All nine retained; strict parser rejects TIMER; conversion/gameplay NOT RUN. Source filename `Bonus5.wpr` has mixed case. |

Record names above omit `.LEV`. Parser failures must be investigated against
native behavior; do not drop records or relax validation to claim support.
Determine how alternates and WATERB participate in ordinary progression.

## Full-game gates

| Requirement | Verdict and evidence still needed |
| --- | --- |
| Deterministic assembled cartridge, 64 MB cap | OPEN — Temple bundles pass; remaining assets, special MIDI effects/metadata, full-game assembly and repeatability pending |
| Campaign levels, alternate records, nine bonuses | OPEN — table above; prove normal entry/exit, pickups, puzzles, combat and checkpoints |
| Campaign progression and ending | NOT RUN on N64 — complete assembled-ROM campaign required |
| Menus, name entry, HUD, pause, restart and recovery | PARTIAL — Temple and T2 component pause/restart controls pass; live T2 earned-Pak and full-game ordinary flows pending |
| Controller Pak earned saves and failures | PARTIAL — current-code old Temple reader/media controls and earned two-generation T2 Pak/reboot/corrupt-newest fallback pass; live T2 menu-earned save and assembled campaign/bonus continuation remain open |
| Representative framebuffers and audio | PARTIAL — Temple and full normal-start T2 through T2DOWN have inspected gameplay/AV captures and measured audio; remaining campaign/transitions are open |
| 8 MiB / 30 completed fps | PARTIAL — current Temple passes 30.8120186 completed fps / 5,666,816 bytes; prior T2 save-inclusive proof passes 30.4281368 fps / 5,634,048 bytes; current axis-radial T2 AV is pending; other levels and final assembled campaign remain open |
| Secondary emulators | N4 failures/unavailability recorded; full-game configurations pending; physical N64 remains NOT RUN |
| Regressions and reproducible handoff | OPEN — update as each slice gains actual evidence |
| Optional movies | Deferred — no movie payload allocated in the N5 cartridge yet; explicitly reassess at assembly |

## T2 factory slice and immediate dependencies

The [level-selection slice](evidence/N5/level-selection/RESULT.md) fixes the
default `T1.LEV` routing error without changing T1 assets or the T2 viewer.
The [bounded-factory slice](evidence/N5/factory-pools/RESULT.md) resolves the
previous death-only restriction for non-replacement gameplay products:

- SKGEMS receives seven delayed PRODUCE actions from SKCOUNT's counter-3
  action list, at delays 3 through 9 seconds. Multiple live gem slots are needed.
- SKFACT0 receives PRODUCE from WAKEZONE entry and the three placed skulls'
  death actions. SKFACTb receives PRODUCE from the skull death actions.
- The converter reserves seven gem, four first-skull and three second-skull
  lineages. One message reserves one available slot; exhaustion fails explicitly.
- T2X's ordinary controller route produces all fourteen, survives two deaths
  and reaches its authored exit in ares. Scripted cleanup, six host restores,
  3,223 portable states and 18,541 lifecycle rows pass. Native later trajectories
  and the collected-gem outcome differ; normal T2 progression remains open.

The [earned body-appearance component](evidence/N5/body-appearance/RESULT.md)
passes both observed zero-delay T2 profiles, 26,624 exact player states,
159,744 target rows, both ROM activation restores and 45 inspected captures.
T2 save ID is `672c3cfd`. Positive/delayed/unobserved fades stay unhandled.
The [bound rope component](evidence/N5/bull-rope/RESULT.md) now passes ordinary
capture/descent/attached ROM restore/release/door exit to SLIDE: 27,105 exact
states, 162,630 target rows, 66 verified captures/audio. T2 ID `eac5ae5d`, T1
`ddb9f046`; final Temple AV/Pak continuation and scoped controls/media/baseline
checks pass, with 71 tests. Other rope input/contact/camera configurations
remain unverified.

The [CONVOY component](evidence/N5/conveyors/RESULT.md) now passes ordinary
boarding/ride/moving ROM restore/exit into SWITCHD: 31,057 exact states,
14,820 platform poses, 118 verified captures/audio. Native/C comparison passes
13,776 poses within 0.000023 units / 0.000007639 matrix error. T2 ID `78d03c25`;
T1/T2X and SV05 unchanged. 74 tests, current Temple AV (30.3508619 completed
fps / 5,646,336 bytes), fresh 2,529-state Pak reader and all seven baseline
ROMs/N3 5/5 pass. Unequal/zero-radius and orientation variants remain
unsupported. General contact parity stays open; portable landing uses an
easterly controller waypoint on the inverted plate's tip. Inactive descendants
now follow awake moving parents without advancing their paused local clocks.

The [normal full T2 component](evidence/N5/t2-completion/RESULT.md) now reaches
its authored exit in ares: 34,052 exact states, 18,924 lifecycle rows/all fourteen
products, mixed living/dead boss restore and 162 verified capture contents.
Full T2 AV completes 24,002 frames at 30.5443354 fps / 5,531,648 bytes. The
renderer follows elapsed input time, preserving fixed live cadence. Current
Temple AV completes all 13,483 frames at 30.5160289 fps / 5,666,816 bytes.
79 tests and controller/Pak/media checks pass at the scope in the evidence.
Fresh native also reaches its exit; later combat/trajectory, collected reward,
health, score and timing differ. Whole-scene native fidelity is still open.

The [compact earned-Pak slice](evidence/N5/sparse-pak/RESULT.md) now fits T2
in 11,706 bytes: two actual generations/reset/load, 34,052 exact writer states,
7,205 exact states in both newest/fallback fresh processes, and preserved
unrelated note/Pak images. Full save-inclusive AV completes 24,002 frames at
30.4281368 fps / 5,634,048 bytes; 80 tests, old Temple reader/current media
controls pass. Save pause/local hitches and live T2 menu-earned save scope
remain explicit. Continue FUNNEL radial-force/native evidence next.
The [axis-radial slice](evidence/N5/axis-radial/RESULT.md) is in progress:
318 native evaluations / 36 scalar cases, 34,841 exact full-T2 states,
fourteen products, earned restores, 172 verified images and current Pak
newest/fallback continuation pass. T2 ID `d8edf224`; 84 tests and current
Temple AV (30.8120186 fps / 5,666,816 bytes) pass. Current T2 save-inclusive
AV/final regressions remain pending. Cat Caves' finite point-radial factory
products are the next campaign dependency; nested source fields were outside
the original 58-field inventory scope.

Other conveyor profiles, remaining body
fade/light/path-reset actions, missing texture references, inventory UI and
native motion/contact fidelity. Generic direct-level completion/restart text
and T2 live opening/menu/restart now pass; assembled campaign/menu/Pak
integration and the remaining records still need their own proof.

Both completed native traces independently show seven distinct SKFELLA0 objects,
with a peak of seven simultaneously active. First-observed ticks are 37,372,
38,069, 38,110, 38,447, 38,477, 38,559 and 38,589; observations end at 38,716.
The private summary is `build/n64/inventory/t2-factory-observation-20261118-1.json`.
These observations establish simultaneous capacity, not removal cause, full
lifetimes, or which factory owns each object.

Before the renderer correction, the conservative triangle-query bound fixed
an N2b regression (33.613 ms) and passed the unchanged seven-ROM baseline at
33.376 ms (limit about 33.430 ms), with N3 5/5. The N64 differential query
passes 262,144 cases / zero mismatches and 85 host tests pass. These timing
numbers precede the GPU correction. The current renderer passes the normal
3,000-input-tick Temple prefix with all 3,019 player/entity rows unchanged and
122 personally inspected screenshots. Its new canonical baseline passes
at `build/n64/runs/renderer-final-baseline-20261120-1` (observed exit 0): seven
ROMs, N3 5/5, all three timed walks and the added synthetic rendering gate.
N2b worst is 33.322 ms. Fresh full Temple/T2/Pak/AV checks are serialized by
`build/n64/diagnostics/renderer-full-pipeline-20261120-1.sh`; inspect its live
handle and terminal results before acceptance. Full-game N5 remains open.

**Rendering failure (20 November):** fresh dense Temple opening screenshots
show ordinary-view missing geometry/black holes during CANNY descent. The [GPU precision correction](evidence/N5/render-precision/RESULT.md) restores
the failing frame and passes synthetic N64 8/8. Full current temporal/gameplay/
performance acceptance remains pending.
