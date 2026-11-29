# N5 coverage ledger

Both ares and Gopher64 now verify the uninterrupted Dragonfly unlock, perfect ANGLES bonus and return to the map from New Game. [Five-stage controller and framebuffer checks](evidence/N5/earned-bonus-map/RESULT.md#dragonfly-bonus-earned-from-new-game)

The original and portable engines collected all eight treasures in the opening canyon, upper cave and entrance hall. The standalone cartridge carried them through Gog to finish with 30/84. [Ordinary Temple collection route](evidence/N5/earned-bonus-map/RESULT.md#eight-opening-treasures-and-the-normal-temple-finish)

The original Mac and Gopher64 each collected all 15 treasures beyond Gog and finished Temple with 22/84, 20,700 stage points and two hats. Gopher64 matched 56 host samples and restarted through Play Again. [Temple treasure chamber](evidence/N5/earned-bonus-map/RESULT.md#temple-treasure-chamber-after-gog)

Temple’s earned Boss Start now restores the original 3/7 enemies on a cold Pak load. The alternate Dragonfly encounter also matched all nine original enemy births and defeats. [Enemy counts and production saves](evidence/N5/alternate-exits/RESULT.md#enemy-counters-at-an-earned-checkpoint-and-after-cold-load)

The shared-beam Temple build passed both complete controller routes in Gopher64 and ares. Its slow boss interval improved to 26.591 and 25.341 fps respectively. [Temple pacing and compatibility](evidence/N5/temple-palette-scale/RESULT.md#shared-directional-beams-on-temple)

Gopher64 earned the Dragonfly bonus from an uninterrupted New Game and collected all 107 treasures in ANGLES. All 729 sampled states matched independent host traces across the five levels. [Earned bonus run](evidence/N5/earned-bonus-map/RESULT.md#dragonfly-bonus-earned-from-new-game)

Gopher64 and ares have cleared all nine bonuses with perfect collections from their ordinary entrances. Bonus 8 finished with 48/48, 30,000 points, one hat and 1.770 seconds left. [Perfect bonus results](evidence/N5/bonus-stages/RESULT.md#perfect-collections-in-all-nine-bonuses)

Ares and Gopher64 both completed the nine default stages from one uninterrupted New Game. The 369,027 inputs matched the independent host at all 1,490 samples, and all 18 entry and exit framebuffers matched between emulators. Both played the full ending and returned to the ninth map slot. [Independent ares campaign](evidence/N5/live-campaign-chain/RESULT.md#independent-new-game-through-the-ending-in-ares)

Normal Dragonfly now has a perfect cartridge clear from WENTER. Gopher64 matched all 59,094 states, earned 60/60 treasures and defeated the nine boss enemies for a 54,500-point WATEND finish. [Perfect Dragonfly route](evidence/N5/dragonfly-water/RESULT.md#perfect-normal-dragonfly-exit)

Gopher64 finished normal Dragonfly with 45/60 treasures and 44,000 points. All 54,682 states matched the host through WATEND. The original Mac engine independently collected all eight opening pearls. [Dragonfly collection evidence](evidence/N5/dragonfly-water/RESULT.md#opening-arc-and-dome-shaft)

Normal Dragonfly has a 36/60 cartridge collection from WENTER through WATEND. All eleven WRITE pearls and nine boss enemies were earned. The 54,301-state trace, mixer and captures pass. The instrumented Gopher64 run averaged 28.617 fps. [Dragonfly collection evidence](evidence/N5/dragonfly-water/RESULT.md#eleven-pearls-in-the-write-pool).

Gopher64 collected 31/48 in Bonus 8 across both rotating drums. The clock expired with 15,500 points, one hat and zero deaths. The original Mac engine independently earned the first three pearls. [Roller crossing](evidence/N5/bonus-stages/RESULT.md#bonus-8-crossing-of-both-drums)

All nine X layouts have direct cartridge exit evidence. Gopher64 completed the six Temple, Cat, Lair, Monkey, Rat and Halls alternates with exact host traces and 24 framebuffer and stereo windows. CHRISTX averaged 26.11 fps. Ordinary campaign selection of these layouts remains unverified. [Alternate exits](evidence/N5/alternate-exits/RESULT.md)

Gopher64 v1.2.2 completed all nine default stages in one 8 MiB New Game session. All 1,490 sampled states matched across 369,027 ordinary inputs. The cartridge played all 1,530 ending pictures, restored the earned Halls results and returned to the ninth map slot. [Uninterrupted campaign](evidence/N5/live-campaign-chain/RESULT.md#new-game-through-the-ending-in-gopher64)

The assembled ROM also played the entire normal Lair from the earned Cat map. All 47,863 ordinary fixed-clock inputs matched the host through UNDONE, followed by the results, map and movement in WENTER. [Continuous Lair evidence](evidence/N5/live-lair/RESULT.md)

The assembled cartridge accepts an earned Lair clear, opens Dragonfly from the map and saves and restores playable WENTER. A flushed 32 KiB Controller Pak retained the original 14,243-byte Lair note alongside the new 13,608-byte Dragonfly note. [Lair-to-Dragonfly cartridge evidence](evidence/N5/lair-dragonfly-transfer/RESULT.md)

Updated 29 November 2026. N5 is **open**. The [continuation loop](N64_SOL61_LOOP.md)
defines completion; this ledger keeps the initial `t2` work in full-game context.

All nine default stages have reached their normal exits on cartridge, including Halls of Montezuma. The original native campaign also cleared all nine. Cat Caves passes 30 fps overall and on its opening route. Its opening audio now matches the original silent fall and audible landing. Sustained slow intervals and local hitches remain open. [Cat opening audio](evidence/N5/light-contributions/RESULT.md#cat-caves-audio-before-and-after-landing) [Cat timing](evidence/N5/light-contributions/RESULT.md) · [Earned Halls ending](evidence/N5/ending/RESULT.md)

WATERX and FLINGYX have direct alternate cartridge exits, and T2X has a separate factory-and-exit route. On the original Mac reference the nine X records rendered from direct starts. WATERB is absent from the retail campaign list. Its index enables ENDSL, whose map and header are absent from the supplied disc. The original rejects that start. The N64 converter accepts WATERB and its ordinary campaign use remains unverified. [Native record inventory](evidence/M7/retail-level-smoke/RESULT.md) · [Water alternate](evidence/N5/dragonfly-water/RESULT.md) · [Circus alternate](evidence/N5/circus-finish/RESULT.md)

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
| Temple | t1: T1, T1X | T1 complete in ares under [N4](evidence/N4/completion/RESULT.md); [authored drums/current-asset Pak regression](evidence/N5/wrapped-bumpers/RESULT.md) passes; T1X directly reached SEEYAX |
| Cat Caves | rec: REC, RECX | [Normal-start REC completion passes in ares](evidence/N5/movable-forces/RESULT.md): 35,886 exact recorded states, all three Jaguars and authored exit, 30.716262 fps / 7,546,880 bytes under the [lighting regression](evidence/N5/light-contributions/RESULT.md), passing audio/residency and 199 health receipts. Sustained slow sections/local hitches, fuller native forces/contact/AI remain open. RECX directly reached ENDITX. [Cold-loaded earned Cat Pak, last jaguar, stage map and Lair handoff](evidence/N5/cat-lair-transfer/RESULT.md) |
| Lair of the Lavalord | un: UN, UNX | [Earned same-session map entry, Lair portrait, pause and controls pass](evidence/N5/cat-lair-transfer/RESULT.md). [Full UN conversion, interactive ROM boot, normal-entry earned fuse and scoped boss mine overlap/restore](evidence/N5/lair-mine-timing/RESULT.md). Ares verified the 5,000-point boss award and UNDONE exit, with 39,078 matching host/ROM states and three lives. Full-run pacing and native combat parity remain open. |
| Dragonfly Dungeon | water: WATER, WATERB, WATERX | [Full 36-room WATER normal entry through both discs and resurfacing in WRITE](evidence/N5/dragonfly-water/RESULT.md) passed on cartridge in ares. WATERX proved BIGMIKE’s first split and fading light. WATERB converts. The host installed both discs, earned and used both keys, defeated all nine enemies in BMIKES and exited through WATEND. The alternate host route also reached WATENDX. Both N64 cartridge routes subsequently reached their exits in ares. [Full cartridge runs](evidence/N5/dragonfly-water/RESULT.md#completed-cartridge-routes) Physical play remains pending. |
| Monkey Madness | platter: PLATTER, PLATTERX | Default PLATTER runs interactively. The normal ares route earns both teeth, defeats Taylor and crosses GONER. All 44,801 states match the host, at 31.26 fps with 7,251,968 bytes peak RAM. PLATTERX reached GONERX from its direct entrance. [Cartridge evidence](evidence/N5/monkey-madness/RESULT.md) |
| Aztec Circus | flingy: FLINGY, FLINGYX | Default FLINGY converts all 35 rooms and boots in Gopher64. The normal cartridge earns and spends the west key, solves the three-button block puzzle and rides the shaft into King George’s arena at full health. All 36,753 states match the host. The cartridge averaged 31.222 fps with a 24.37 fps launcher interval. The full normal and alternate cartridges subsequently reached ENDIT with all 39,639 and 3,457 states matching the host. [Complete Circus evidence](evidence/N5/circus-finish/RESULT.md#verified-full-cartridge-runs) [Arena entry](evidence/N5/circus-arena/RESULT.md) · [West key and return gate](evidence/N5/circus-west-key/RESULT.md) · [Elevator and shaft](evidence/N5/circus-shaft/RESULT.md) · [Ice-ramp comparison](evidence/N5/frictionless-surfaces/RESULT.md) · [Default cartridge](evidence/N5/aztec-circus/RESULT.md) · [FLINGYX alternate](evidence/N5/monkey-madness/RESULT.md) |
| Spikes 'n' Skulls | t2: T2, T2X | Both gameplay conversions pass; [T2X factory/exit component passes in ares](evidence/N5/factory-pools/RESULT.md), native motion/score differences explicit; [normal-start WORKS swimming/buttons pass](evidence/N5/swimming/RESULT.md); [BENDER passage to BEACH passes](evidence/N5/submerged-passages/RESULT.md); [normal-water surface/dry BEACH/platform to BALL passes](evidence/N5/surface-buoyancy/RESULT.md); [BALL/BOPPER to LILINK passes](evidence/N5/bumpers/RESULT.md); [SKEY/return/MZENTER lock passes](evidence/N5/inventory/RESULT.md); [WELL hidden key/return passes](evidence/N5/well-passage/RESULT.md); [mixed-face rotating-pad contacts to HDKEE pass](evidence/N5/mixed-model-faces/RESULT.md); [guard defeat/second hidden key/bar return passes](evidence/N5/walker-support/RESULT.md); [wrapped FUNNEL bumpers/return to MCEAST passes](evidence/N5/wrapped-bumpers/RESULT.md); [timed maze/two hidden-key locks/brass ring pass](evidence/N5/maze-ring/RESULT.md); [SW03 steering/air, post-ring recovery, earned WATKEY/TANK wheel, two actual ROM restores and 91 captures pass](evidence/N5/swim-orientation/RESULT.md); [earned appearances/rope pass](evidence/N5/bull-rope/RESULT.md); [CONVOY boarding/ride/moving restore/SWITCHD pass](evidence/N5/conveyors/RESULT.md); [normal full T2/exit component passes](evidence/N5/t2-completion/RESULT.md), with native fidelity limits explicit; [earned compact T2 Pak/reboot/fallback passes](evidence/N5/sparse-pak/RESULT.md) |
| Rat Race | christ: CHRIST, CHRISTX | Both records convert. Ares verifies normal entry, keys, boss award and exit in 26,833 states. Pacing and native boss movement remain open. [Rat Race cartridge evidence](evidence/N5/rat-race-lift/RESULT.md) |
| Halls of Montezuma | wood: WOOD, WOODX | The normal campaign reaches the WSTART exit, plays the 1,530-picture ending with stereo audio, restores the earned results and returns to the ninth map slot. The boss throw cooldown and conveyor motion have separate native checks. WOODX reached WSTARTX from the alternate entrance. Autonomous boss shots remain open. [Ending](evidence/N5/ending/RESULT.md) · [Boss timing](evidence/N5/halls-throw-timing/RESULT.md) |
| Bonus 1–9 | bonus1–bonus9: BONUS1–BONUS9 | All nine have timed terminal results. Gopher64 and ares cleared every collectible in all nine bonuses, including the 48 moving treasures in BA. The native Mac reference also cleared TRAP. Individual ares receipts are listed in the bonus evidence. The assembled frontend exercised bonus retry and map return from a synthetic perfect Temple result. A naturally earned map unlock remains open. [Bonus stages](evidence/N5/bonus-stages/RESULT.md) · [Map and retry](evidence/N5/earned-bonus-map/RESULT.md) |

Record names above omit `.LEV`. Parser failures must be investigated against
native behavior; do not drop records or relax validation to claim support.
The original Mac game and assembled cartridge both opened the cleared Cat Caves boss room from the map with one hat and an empty checkpoint. Gopher64 restored the new boss note after a cold boot and retained the older Rat and Halls notes. [Cleared Cat map and cold save](evidence/N5/alternate-exits/RESULT.md#cleared-cat-caves-from-the-original-and-cartridge-maps)

The optional 27-layout campaign now opens the earned Temple Boss Start from the map. Gopher64 and ares restored the PLACEX note after a cold boot. In the production ROM, separate notes recovered the regular checkpoint and boss entrance before the first stage clear. [Temple Boss Start and Pak checks](evidence/N5/alternate-exits/RESULT.md#earned-temple-boss-start-on-the-cartridge)

The original campaign menu opened eight earned Boss Start layouts from a copied profile. Cat had no earned checkpoint in that profile. WATERB is absent from the retail campaign list. [Original map evidence](evidence/N5/alternate-exits/RESULT.md#boss-start-from-the-original-campaign-map)

## Full-game gates

| Requirement | Verdict and evidence still needed |
| --- | --- |
| Deterministic assembled cartridge, 64 MB cap | Two builds reproduced the 53,542,912-byte indexed nine-stage, nine-bonus campaign. The optional 27-layout build reproduced the 62,242,816-byte ROM including all nine Boss Start layouts. [Asset checks](evidence/N5/campaign-assets/RESULT.md#optional-boss-start-layouts) The production ROM passed a fresh-process Pak restore. [Cartridge and checksums](evidence/N5/ending/RESULT.md#coherent-ending-playback-from-the-earned-halls-exit) |
| Campaign levels, alternate records, nine bonuses | All nine default stages cleared in sequence and all nine bonuses cleared perfectly from their own entrances on two emulators. The first uninterrupted earned bonus is Dragonfly. All nine alternate layouts have direct exits. The cartridge has opened earned Temple and cleared Cat from their maps. Remaining normal-route collections and alternate map entries need evidence. [Bonus progression](evidence/N5/earned-bonus-map/RESULT.md#dragonfly-bonus-earned-from-new-game) · [Alternate entrances](evidence/N5/alternate-exits/RESULT.md) |
| Campaign progression and ending | Ares and Gopher64 each completed all nine defaults and the ending, restored results and returned to the ninth map in one New Game session. [Campaign receipt](evidence/N5/live-campaign-chain/RESULT.md#new-game-through-the-ending-in-gopher64) |
| Menus, name entry, HUD, pause, restart and recovery | Temple title, controls, pause, restart, results and Pak navigation pass. The campaign route selects eight earned stages from the map. Player name entry and physical controller acceptance remain open. |
| Controller Pak earned saves and failures | PARTIAL — current-code old Temple reader/media controls and earned two-generation T2 Pak/reboot/corrupt-newest fallback pass; assembled title loading restores Cat and recovers to Temple after a damaged Cat save. Physical Pak, live T2 menu-earned save and wider campaign/bonus continuation remain open |
| Representative framebuffers and audio | PARTIAL — Temple/Spikes strict AV and Cat framebuffer/audio-counter regressions pass at their scoped routes; Cat opening silence and subsequent audible windows match the new retail reference. [Cat opening audio](evidence/N5/light-contributions/RESULT.md#cat-caves-audio-before-and-after-landing) All nine stage mixer intervals are now verified on Gopher64. Physical audio and detailed native sound comparisons remain open. [Campaign audio](evidence/N5/live-campaign-chain/RESULT.md#continuous-mixer-coverage-from-new-game-to-the-ending) |
| 8 MiB / 30 completed fps | Current standalone Temple averages 31.264 fps on Gopher64 and 31.174 fps on ares. The slow boss interval reaches 26.591 and 25.341 fps respectively. Peak allocations are 7,673,856 and 7,661,568 bytes. Sustained 30 fps and full-campaign measurements remain open. [Temple measurements](evidence/N5/temple-palette-scale/RESULT.md#shared-directional-beams-on-temple) |
| Secondary emulators | Gopher64 v1.2.2 and ares v148 both completed the assembled campaign and ending. ParaLLEl-N64 has separate standalone Temple routing, timing and cold-Pak evidence. Physical console and Pak checks remain pending. [Temple compatibility](evidence/N64_DEMO/parallel-temple/RESULT.md) |
| Regressions and reproducible handoff | The privately extracted source at 4a179e6 passed 217 core and 11 script tests. It regenerated all 2,725 staged files and both 27-layout cartridge byte orders. [Clean source rebuild](LEGAL_AND_RELEASE.md#source-rebuild-of-the-27-layout-campaign) |
| Movies | The assembled cartridge includes the complete ending. Other original movie sequences remain outside this verified playback path. [Ending](evidence/N5/ending/RESULT.md) |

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

The [post-ending Boss Start run](evidence/N5/alternate-exits/RESULT.md#all-nine-boss-starts-after-one-new-game) verified that a fresh 27-layout campaign reaches all nine alternate entrances with its earned checkpoint values after the normal ending.
