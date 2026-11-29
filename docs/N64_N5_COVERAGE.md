# N5 coverage ledger

One new-game cartridge boot now completes Temple, Cat Caves and Lair through their ordinary results and maps, then reaches playable Dragonfly. It consumed 118,208 controller inputs and matched all 477 sampled host states. [Three-stage cartridge run](evidence/N5/live-campaign-chain/RESULT.md)

The assembled ROM also played the entire normal Lair from the earned Cat map. All 47,863 ordinary fixed-clock inputs matched the host through UNDONE, followed by the results, map and movement in WENTER. [Continuous Lair evidence](evidence/N5/live-lair/RESULT.md)

The assembled cartridge accepts an earned Lair clear, opens Dragonfly from the map and saves and restores playable WENTER. A flushed 32 KiB Controller Pak retained the original 14,243-byte Lair note alongside the new 13,608-byte Dragonfly note. [Lair-to-Dragonfly cartridge evidence](evidence/N5/lair-dragonfly-transfer/RESULT.md)

Updated 28 November 2026. N5 is **open**. The [continuation loop](N64_SOL61_LOOP.md)
defines completion; this ledger keeps the initial `t2` work in full-game context.

Normal-start default-level completion is verified for **8 of 9 campaign stages**:
Temple, Cat Caves, Lair of the Lavalord, Dragonfly Dungeon, Monkey Madness, Aztec Circus, Spikes 'n' Skulls and Rat Race. Halls of Montezuma remains. [Dragonfly normal and alternate cartridge evidence](evidence/N5/dragonfly-water/RESULT.md#completed-cartridge-routes) Cat's full
and prefix averages now pass 30 fps under the
[lighting regression](evidence/N5/light-contributions/RESULT.md), while sustained
slow sections, local hitches and its strict silent-opening AV check remain open.
Normal alternate progression, WATERB and campaign entry into the bonus stages remain unverified; the T2X factory/exit
component does not establish its ordinary campaign entry. These are coverage
counts, not a percentage of engineering work completed. Assembled campaign
progression, menus and ending also remain open.

Temple-first owner polish remains open. The latest private standalone cartridge and review bundle are listed in the [current handoff](REVIEW_HANDOFF.md). Candidate 23 remains available for historical comparisons.
The known TREASURE edge retains the candidate-19 correction; physical controls,
listening, GUI save/load and owner acceptance remain open. Correcting the TREASURE edge background does not establish whole-scene
native fidelity or close other texture popping/overlap questions. See the current
[playtest instructions](N64_TEMPLE_PLAYTEST.md),
[history-rendering evidence](evidence/N5/temple-history-rendering/RESULT.md) and
[native coverage evidence](evidence/N5/temple-native-coverage/RESULT.md).

## Source inventory

`python3 n64/tools/inventory_levels.py local/retail-us/DATA build/n64/inventory/<fresh>.json`
inventories every level-bearing WPR, hashes archives and records, counts resource
types, and identifies unresolved neighbor slots. The latest campaign-links report,
`build/links/inventory.json`, parses **18 archives and 28 records**:
nine campaign defaults, nine X alternates, WATERB, and nine bonuses. Inventory
is source coverage evidence, not conversion or runtime evidence.

Campaign order and native finishes come from the
[earned native campaign](evidence/M7/campaign-chain/RESULT.md). Archive mapping
is corroborated by each native trace's `level` column.

| Campaign stage | Archive and records | Current N64 evidence / next requirement |
| --- | --- | --- |
| Temple | t1: T1, T1X | T1 complete in ares under [N4](evidence/N4/completion/RESULT.md); [authored drums/current-asset Pak regression](evidence/N5/wrapped-bumpers/RESULT.md) passes; T1X normal entry/progression not verified |
| Cat Caves | rec: REC, RECX | [Normal-start REC completion passes in ares](evidence/N5/movable-forces/RESULT.md): 35,886 exact recorded states, all three Jaguars and authored exit, 30.716262 fps / 7,546,880 bytes under the [lighting regression](evidence/N5/light-contributions/RESULT.md), passing audio/residency and 199 health receipts. Strict silent-opening AV, sustained slow sections/local hitches, fuller native forces/contact/AI and normal RECX progression remain open. [Cold-loaded earned Cat Pak, last jaguar, stage map and Lair handoff](evidence/N5/cat-lair-transfer/RESULT.md) |
| Lair of the Lavalord | un: UN, UNX | [Earned same-session map entry, Lair portrait, pause and controls pass](evidence/N5/cat-lair-transfer/RESULT.md). [Full UN conversion, interactive ROM boot, normal-entry earned fuse and scoped boss mine overlap/restore](evidence/N5/lair-mine-timing/RESULT.md). Ares verified the 5,000-point boss award and UNDONE exit, with 39,078 matching host/ROM states and three lives. Full-run pacing and native combat parity remain open. |
| Dragonfly Dungeon | water: WATER, WATERB, WATERX | [Full 36-room WATER normal entry through both discs and resurfacing in WRITE](evidence/N5/dragonfly-water/RESULT.md) passed on cartridge in ares. WATERX proved BIGMIKE’s first split and fading light. WATERB converts. The host installed both discs, earned and used both keys, defeated all nine enemies in BMIKES and exited through WATEND. The alternate host route also reached WATENDX. Both N64 cartridge routes subsequently reached their exits in ares. [Full cartridge runs](evidence/N5/dragonfly-water/RESULT.md#completed-cartridge-routes) Physical play remains pending. |
| Monkey Madness | platter: PLATTER, PLATTERX | Default PLATTER runs interactively. The normal ares route earns both teeth, defeats Taylor and crosses GONER. All 44,801 states match the host, at 31.26 fps with 7,251,968 bytes peak RAM. PLATTERX converts (3 rooms). [Cartridge evidence](evidence/N5/monkey-madness/RESULT.md) |
| Aztec Circus | flingy: FLINGY, FLINGYX | Default FLINGY converts all 35 rooms and boots in Gopher64. The normal cartridge earns and spends the west key, solves the three-button block puzzle and rides the shaft into King George’s arena at full health. All 36,753 states match the host. The cartridge averaged 31.222 fps with a 24.37 fps launcher interval. The full normal and alternate cartridges subsequently reached ENDIT with all 39,639 and 3,457 states matching the host. [Complete Circus evidence](evidence/N5/circus-finish/RESULT.md#verified-full-cartridge-runs) [Arena entry](evidence/N5/circus-arena/RESULT.md) · [West key and return gate](evidence/N5/circus-west-key/RESULT.md) · [Elevator and shaft](evidence/N5/circus-shaft/RESULT.md) · [Ice-ramp comparison](evidence/N5/frictionless-surfaces/RESULT.md) · [Default cartridge](evidence/N5/aztec-circus/RESULT.md) · [FLINGYX alternate](evidence/N5/monkey-madness/RESULT.md) |
| Spikes 'n' Skulls | t2: T2, T2X | Both gameplay conversions pass; [T2X factory/exit component passes in ares](evidence/N5/factory-pools/RESULT.md), native motion/score differences explicit; [normal-start WORKS swimming/buttons pass](evidence/N5/swimming/RESULT.md); [BENDER passage to BEACH passes](evidence/N5/submerged-passages/RESULT.md); [normal-water surface/dry BEACH/platform to BALL passes](evidence/N5/surface-buoyancy/RESULT.md); [BALL/BOPPER to LILINK passes](evidence/N5/bumpers/RESULT.md); [SKEY/return/MZENTER lock passes](evidence/N5/inventory/RESULT.md); [WELL hidden key/return passes](evidence/N5/well-passage/RESULT.md); [mixed-face rotating-pad contacts to HDKEE pass](evidence/N5/mixed-model-faces/RESULT.md); [guard defeat/second hidden key/bar return passes](evidence/N5/walker-support/RESULT.md); [wrapped FUNNEL bumpers/return to MCEAST passes](evidence/N5/wrapped-bumpers/RESULT.md); [timed maze/two hidden-key locks/brass ring pass](evidence/N5/maze-ring/RESULT.md); [SW03 steering/air, post-ring recovery, earned WATKEY/TANK wheel, two actual ROM restores and 91 captures pass](evidence/N5/swim-orientation/RESULT.md); [earned appearances/rope pass](evidence/N5/bull-rope/RESULT.md); [CONVOY boarding/ride/moving restore/SWITCHD pass](evidence/N5/conveyors/RESULT.md); [normal full T2/exit component passes](evidence/N5/t2-completion/RESULT.md), with native fidelity limits explicit; [earned compact T2 Pak/reboot/fallback passes](evidence/N5/sparse-pak/RESULT.md) |
| Rat Race | christ: CHRIST, CHRISTX | Both records convert. Ares verifies normal entry, keys, boss award and exit in 26,833 states. Pacing and native boss movement remain open. [Rat Race cartridge evidence](evidence/N5/rat-race-lift/RESULT.md) |
| Halls of Montezuma | wood: WOOD, WOODX | All three CONMAN conveyors now reproduce their native outbound transforms. WOOD conversion next stops at a produced DLIGHT child, or the boss’s throw-action factory producers in the baked-light path. [Native projectile lifetimes and cartridge check](evidence/N5/factory-pools/RESULT.md) [Halls conveyor comparison](evidence/N5/conveyors/RESULT.md) WOODX has six rooms and explicitly omits the ordinary post-movie. Conversion next stops at light-action target resolution. |
| Bonus 1–9 | bonus1–bonus9: BONUS1–BONUS9 | All nine convert and reach a timed-stage terminal result in ares. Bonuses 1, 2 and 5 also pass perfect collection. Campaign unlock and return remain open. [Bonus evidence](evidence/N5/bonus-stages/RESULT.md) Source filename `Bonus5.wpr` has mixed case. |

Record names above omit `.LEV`. Parser failures must be investigated against
native behavior; do not drop records or relax validation to claim support.
Determine how alternates and WATERB participate in ordinary progression.

## Full-game gates

| Requirement | Verdict and evidence still needed |
| --- | --- |
| Deterministic assembled cartridge, 64 MB cap | PARTIAL — [eight defaults and nine bonuses share a filesystem in a reproducible 41,517,056-byte playable cartridge](evidence/N5/campaign-assets/RESULT.md). Remaining stages, gameplay transitions, special MIDI effects/metadata and the ending remain open |
| Campaign levels, alternate records, nine bonuses | OPEN — table above; prove normal entry/exit, pickups, puzzles, combat and checkpoints |
| Campaign progression and ending | PARTIAL — the [earned Temple clear opens Cat Caves](evidence/N5/temple-cat-transfer/RESULT.md). The [complete disc finale plays at its original duration with stereo audio](evidence/N5/ending/RESULT.md) in a dedicated cartridge. Later transfers, earned Halls entry into the movie, and campaign return remain open |
| Menus, name entry, HUD, pause, restart and recovery | PARTIAL — N4 Temple controls only; full-game ordinary flows pending |
| Controller Pak earned saves and failures | PARTIAL — current-code old Temple reader/media controls and earned two-generation T2 Pak/reboot/corrupt-newest fallback pass; assembled title loading restores Cat and recovers to Temple after a damaged Cat save. Physical Pak, live T2 menu-earned save and wider campaign/bonus continuation remain open |
| Representative framebuffers and audio | PARTIAL — Temple/Spikes strict AV and Cat framebuffer/audio-counter regressions pass at their scoped routes; Cat strict silent-opening AV still fails. Remaining campaign/transitions are open. |
| 8 MiB / 30 completed fps | PARTIAL — current lighting regressions pass whole-run averages: Temple 30.308880 fps / 7,493,632 bytes, full Cat 30.716262 / 7,546,880, Cat prefix 30.371881 / 7,141,376, Spikes 30.923829 / 6,408,192. Temple is slightly slower than its prior 30.565051-fps baseline. All sixteen inspected captures match their baselines. Sustained/local deadlines remain open, including Cat windows at 19.996842 / 21.742005 fps; full assembled campaign and hardware remain open. See [lighting evidence](evidence/N5/light-contributions/RESULT.md). |
| Secondary emulators | N4 failures/unavailability recorded; full-game configurations pending; physical N64 remains NOT RUN |
| Regressions and reproducible handoff | OPEN — 177 host tests and current Cat/Temple/Spikes regressions pass; native Temple event order has a reproducible checker. Remaining full-game requirements still need evidence. |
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
