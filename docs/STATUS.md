# Current status

## Source beta 1 · December 17, 2026

[Source beta 1](https://github.com/chrissotraidis/montezumasreturn/releases/tag/v0.1.0-beta.1) is available in [PadMint 0.6.17](https://github.com/chrissotraidis/padmint/releases/tag/v0.6.17). All three player builds passed before tagging and again from the public release. The [release checklist](PADMINT.md#before-public-release) covers the clean builds, source audit, catalog and post-publication checks. The only release attachments are the recipe and its checksum. Keep all personal builds private.

- **Apple** — The campaign reached the ending on Mac and both iOS Simulators. A physical iPad Pro passed import, touch and Temple. A full physical-device playthrough and current iPhone and iPad checks remain open.
- **N64** — Emulator-tested only. In ares, all nine stages and all nine bonuses passed in one New Game. The cold boot restored the bonus records. [Console testing](BUILD_AND_PLAY.md#physical-n64-playtest) remains open, including sound, pacing, input and Controller Pak reload.
- **Android** — The [FZ color fix](evidence/BETA/temple-fz/RESULT.md#pixel-vertex-colors) passed the opening, Temple scenery and touch checks on a Pixel 9 Pro XL running Android 17 with M64Plus FZ Pro and Software-Renderer. Earlier FZ builds can show holes and dark wedges in the scenery. Save and reload checks used virtual Android 15. A physical Kishi remains untested.

See the [test record](BETA_RELEASE_RECORD.md) for the individual builds and results.

## Prior test results

**All nine bonuses earned from New Game.** In ares on macOS, one cartridge cleared all 18 stages perfectly. All 2,458 checkpoints matched the host. A cold process restored all nine 100% bonus records and reopened BA with matching CRC `faee79f7`. [Full campaign receipt](evidence/N5/live-campaign-chain/RESULT.md#all-nine-bonuses-earned-in-one-new-game-in-ares)

**Halls bonus earned in ares.** Halls cleared 69/69, BA cleared 48/48 and a cold Pak reopened BA with matching CRC `3afc3370`. The Spikes, Monkey, Circus and Lair standalone perfect routes matched the host on every tick in ares. [Halls and standalone results](evidence/N5/live-campaign-chain/RESULT.md#halls-bonus-earned-from-new-game-in-ares)

**Current private N64 release, `137475f5`.** The title offers Start Campaign on the full game and Play Temple on the standalone cartridge. Both appear as US games in stock FZ on virtual Android 15. Temple and campaign cold-loaded NGCAVE with CRCs `4c845bb9` and `4a1531fa`. The same campaign cartridge cold-loaded Cat Caves in NEWJAG with CRC `6fd51302`. [Menu and cold-load evidence](evidence/BETA/temple-fz/RESULT.md#main-menu-and-android-release-at-137475f5)

**Rat Race bonus earned in ares.** Rat cleared 84/84, GEMBOX cleared 30/30, and a cold Halls save reopened GEMBOX with matching CRC `ba95dd74`. [Rat Race receipt](evidence/N5/live-campaign-chain/RESULT.md#rat-race-bonus-earned-from-new-game-in-ares)

**Cat Caves bonus earned in ares.** From New Game the cartridge cleared Cat 88/88 and WHIRL 82/82. A cold Lair save reopened WHIRL with the same Pak CRC `19baa61c`. The standalone Cat cartridge also matched the host on all 69,437 states with zero tolerance. [Campaign evidence](evidence/N5/live-campaign-chain/RESULT.md#cat-caves-bonus-earned-from-new-game-in-ares)

**Normal-stage treasure.** The 16 ms host clears Cat 88/88, Monkey 113/113, Spikes 109/109, Rat 84/84, Halls 69/69, Lair 129/129 and Circus 99/99. Each full route reproduced on a second run. The ares cartridges matched every host state for Rat Race (47,839) and Halls (50,000). The original Mac game also collected all four gems behind John's Wall. [Host routes](evidence/N5/live-campaign-chain/RESULT.md#perfect-lair-and-trap) · [Statue solution](evidence/N5/live-campaign-chain/RESULT.md#johns-wall-and-the-perfect-cat-caves-host-route)

**Room timing coverage.** In ares on macOS, all 317 normal-stage and 12 bonus room samples passed paired fixed-tick and catch-up checks. The table lists the rate for each room, profiles the slow samples and accounts for the 15 other level records. [Room measurements](evidence/N5/campaign-room-pacing/RESULT.md)

**Halls and RBOSS.** The earlier Halls chute route cleared with 42/69 on the 16 ms host. In ares, alternate-draw rat limbs raised RBOSS from 27.25 to 28.65 fps. The experiment stays private. [Route](evidence/N5/live-campaign-chain/RESULT.md#halls-treasure-route-december-2) · [Timing](N64_PROFILING.md#rboss-half-rate-limb-experiment)

**Private N64 PadMint build.** A clean checkout built all four main-menu cartridges in 209.44 seconds on macOS. Both ParaLLEl files matched the release byte for byte. The FZ files matched its game data and loadable code. [Build details](PADMINT.md#december-3-main-menu-build)

**December 2 emulator checks.** Campaign-FZ-20 saved and cold-loaded in Cat Caves on stock FZ, virtual Android 15 (CRC b56c919f). In ares, Spikes SKBROOM measured 30.14 fps with catch-up and passed the separate fixed-tick check. [FZ evidence](evidence/BETA/temple-fz/RESULT.md#cat-caves-cold-load-on-december-2) · [Spikes timing](N64_PROFILING.md#spikes-skull-fight-on-december-2)

**December 2 finish loop.** The ordinary Halls, Temple, Dragonfly and Cat statue-room routes clear on the 16 ms host. The native Mac Cat probe reaches the fallen head. The owner approved adding an N64 PadMint target and testing half-rate limb animation in an experimental RBOSS player ROM. [Route evidence](evidence/N5/live-campaign-chain/RESULT.md#december-2-finish-loop--ordinary-route-checks)

**December 2, 2026: FZ built-in profile fix.** Both FZ cartridges (`Temple-FZ.z64` `335d2fbf…2411`, `Campaign-FZ.z64` candidate 16 `18fc7411…e041`, source `a477c07` on `codex/n64-temple-slide`) now play, save, exit and cold-load on FZ's unedited built-in **Software-Renderer** profile in stock FZ 3.0.335 on virtual Android 15. Before this every built-in FZ profile crashed about a second after Start, because FZ's arm64 recompiler crashes on MIPS branch-and-link instructions; the fix stores the program uncompressed and rewrites libdragon's three decompressors without those instructions. GlideN64/Glide64/Rice still cannot run libdragon homebrew. Physical phone untested. [Evidence](https://github.com/chrissotraidis/montezumasreturn/blob/a477c07/docs/evidence/BETA/temple-fz/RESULT.md#fix-both-fz-cartridges-now-run-on-fzs-built-in-software-renderer)

**Wrap-up (December 1, 2026, evening).** Work is paused at a clean point. [RESUME_HERE.md](RESUME_HERE.md) is the short, current summary: what passed on which build and platform, private download locations, what is left and the next goal. New since the beta state below: the standalone Temple now has its own M64Plus FZ cartridge (`Temple-FZ.z64` `69fd6b2d…3f26`, source `55aa58f`, now the head of `codex/n64-temple-slide`). It passed title → Start Temple → touch play → save → FZ Exit → cold Start → Load Game in stock FZ 3.0.335 on virtual Android 15. A Harkinian Pad touch skin for FZ (`scripts/n64/overlay/harkinian_fz_skin.py`) imported through FZ's Touchscreen settings and drove the same game. Still open: physical phone, Kishi and N64 console tests; seven bonuses that cannot yet be unlocked through normal campaign play; rooms under 30 fps; FZ's default profiles; merging the N64 source into `main`; PadMint re-check and an N64 target. [Temple FZ results](https://github.com/chrissotraidis/montezumasreturn/blob/55aa58f/docs/evidence/BETA/temple-fz/RESULT.md)

**Beta state (December 1, 2026): emulator-tested beta, console playtest pending.** The tested N64 source is `371ec24`, the head of `codex/n64-temple-slide`. It rebuilds the delivered campaign ROM byte for byte. On that game data, New Game through all nine stages and the ending matched the host at every sampled state in ares. The release Temple passed 84/84. The release FZ cartridge (candidate 15) passed save, exit, cold launch and load in stock FZ on virtual Android 15. The private beta ZIP adds the FZ file, the Harkinian Pad overlay and an updated play guide. The native Mac app and the iPhone/iPad touch controls passed their checks. Physical phone, Kishi and N64 console tests remain. [Release record](BETA_RELEASE_RECORD.md) · [Campaign results](https://github.com/chrissotraidis/montezumasreturn/blob/371ec24/docs/evidence/BETA/campaign-8dd5052/RESULT.md)

The stock M64Plus FZ 3.0.335 Android app now plays the campaign from the FZ cartridge on `codex/n64-fz-compat` (`da78ad8`, candidate 13, SHA-256 `71a7b1bd…cf93`). It boots through libdragon's signed IPL3 trampoline, so the same file reaches the title in ares and desktop RetroArch; console behavior is untested. On virtual Android 15 it reached the title, started Temple, moved Max by touch, saved to the Controller Pak, exited, and reloaded the same note at the same position. It needs a copy of FZ's Software-Renderer profile with the cached interpreter and threading off. The delivered RetroArch ROM still fails in FZ. Physical phone, Kishi and console tests are pending. [FZ acceptance and causes](https://github.com/chrissotraidis/montezumasreturn/blob/8d42fbb/docs/evidence/N64_DEMO/android-mupen/RESULT.md#stock-m64plus-fz-new-game-temple-control-save-exit-and-reload) Candidate 13 also passed the same save, fresh-launch and load test in stock RetroArch on virtual Android 15 with the shipped per-game options and the Harkinian Pad overlay. A front-end test built the same way passed menu navigation and Pak round trips in ares and Gopher64 ([results](https://github.com/chrissotraidis/montezumasreturn/blob/8dd5052/docs/evidence/N64_DEMO/android-mupen/RESULT.md#candidate-13-beyond-the-title)).

The iPhone and iPad app now uses the owner's Harkinian Pad N64 touch controls and its three-dot menu rules. On the iPhone 17 Pro and iPad Pro 13-inch Simulators, Max walked, jumped, strafed and punched in Temple. The gameplay controls hid while ••• was open, and the red Start opened and closed the original Pause. Physical iPhone and iPad tests are pending. A matching RetroArch overlay passed the same touch checks in stock RetroArch on virtual Android 15, plus pause, save with L and Load Game with R ([overlay results](https://github.com/chrissotraidis/montezumasreturn/blob/f027ae9/docs/evidence/N64_DEMO/android-mupen/RESULT.md#harkinian-pad-style-touch-overlay-in-stock-retroarch)). [Simulator results](evidence/BETA/harkinian-touch/RESULT.md) · [Mapping decision](DECISIONS.md)

The native Mac candidate `d0faba1` passed. A clean arm64 build and signature check, `verify_temple.py` and the profile check all passed. The real app ran from a fresh play folder and was tested with ordinary input: create a player, enter Temple, walk, pause, quit, then relaunch to the restored player. Audio ran without late or starved buffers. An exact-input replay of all nine campaign stages matched the November 9 reference on every one of 313,548 ticks. All nine saves were byte-identical, and the finale movie played. The run exposed a test-harness defect: headless audio followed the wall clock on fast pinned runs, which made the original game quit with "increase MAX_SOUNDS". `port/overlays/headless-pinned-audio.patch` fixes it without changing the app executable. The owner's Mac playtest is deferred. [Mac results](evidence/M11/mac-candidate-d0faba1/RESULT.md)

The standalone Temple, rebuilt from the current N64 source (`codex/n64-fz-compat` `8dd5052`, game code `e02248a`, `Temple-Demo.z64` SHA-256 `c84217b5…4cba`), replayed 84/84 from New Game in ares on December 1. All 152 sampled states matched the host. It scored 65,450 total, and Play Again restarted Temple. Audio was clean, with no clipping or underruns. Pacing averaged 30.1 fps, but FLEX (17.7 fps minimum) and AC (23.5) dip below 30. The same code restored a copy of a save written by the earlier delivered Temple ROM exactly. In Gopher64 the same ROM logged every control: walk, turn, strafe, look, jump, punch and kick. It paused, saved, quit, then cold-loaded back to the saved position in a fresh process. A session played by a person is still pending. [Temple results](https://github.com/chrissotraidis/montezumasreturn/blob/9ca4315/docs/evidence/BETA/temple-8dd5052/RESULT.md)

Ares completed the standalone Temple cartridge with 84/84 treasures. All 165 sampled states and 83 pickup inputs matched the host. The results screen showed 65,450 points, and Play Again restarted Temple. Both emulators earned the assembled BOUNCE round, collected 20/20, saved in Cat Caves and reopened BOUNCE from a cold Pak load. [Perfect Temple route and results](evidence/N5/earned-bonus-map/RESULT.md#all-84-temple-treasures-from-new-game)

The latest completed standalone timing comparisons in ares measured 25.657 fps in the slowest Temple interval with combined portal clipping and rope detection, and 25.443 fps with the newer pose change. Both averaged above 31 fps and reproduced the reference states and images. [Cartridge timings](evidence/N5/temple-gog-matrices/RESULT.md)

Normal Cat Caves has reached 74/88 with ordinary inputs on the portable host. Max collected all 24 turtle pearls, all nine flooded-pipe pearls and all eight wind-platform treasures, three statue-room pedestal coins and all three lower-cave coins, then cleared the three Jaguars and ENDIT. [Routes and counts](evidence/N5/live-campaign-chain/RESULT.md#the-24-turtle-pearls-from-normal-entry)

The integrated 27-layout campaign reproduced both 62,259,200-byte production ROMs across three builds, including a rebuild from the source review ZIP. All 2,725 staged files matched. [Source rebuild and checksums](LEGAL_AND_RELEASE.md#source-rebuild-of-the-27-layout-campaign)

The original Mac and Gopher64 each collected all 15 treasures beyond Gog and finished Temple with 22/84, 20,700 stage points and two hats. Gopher64 matched 56 host samples and restarted through Play Again. [Temple treasure chamber](evidence/N5/earned-bonus-map/RESULT.md#temple-treasure-chamber-after-gog)

Temple’s earned Boss Start now restores the original 3/7 enemies on a cold Pak load. The alternate Dragonfly encounter also matched all nine original enemy births and defeats. [Enemy counts and production saves](evidence/N5/alternate-exits/RESULT.md#enemy-counters-at-an-earned-checkpoint-and-after-cold-load)

Gopher64 earned the Dragonfly bonus from an uninterrupted New Game and collected all 107 treasures in ANGLES. All 729 sampled states matched independent host traces across the five levels. [Earned bonus run](evidence/N5/earned-bonus-map/RESULT.md#dragonfly-bonus-earned-from-new-game)

Gopher64 and ares have cleared all nine bonuses with perfect collections from their ordinary entrances. Bonus 8 finished with 48/48, 30,000 points, one hat and 1.770 seconds left. [Perfect bonus results](evidence/N5/bonus-stages/RESULT.md#perfect-collections-in-all-nine-bonuses)

The current standalone Temple review is `build/n64/review/temple-beams-20261129/Temple-N64-Review.zip`. Gopher64 and ares averaged 31.264 and 31.174 fps. The slow boss interval measured 26.591 and 25.341 fps. Both passed rendering, audio, navigation and the 4 MiB notice. Physical playtesting remains pending. [Temple review and measurements](evidence/N5/temple-palette-scale/RESULT.md#shared-directional-beams-on-temple)

The original Mac game and assembled cartridge both opened the cleared Cat Caves boss room from the map with one hat and an empty checkpoint. Gopher64 restored the new boss note after a cold boot and retained the older Rat and Halls notes. [Cleared Cat map and cold save](evidence/N5/alternate-exits/RESULT.md#cleared-cat-caves-from-the-original-and-cartridge-maps)

The optional 27-layout campaign now opens the earned Temple Boss Start from the map. Gopher64 and ares restored the PLACEX note after a cold boot. In the production ROM, separate notes recovered the regular checkpoint and boss entrance before the first stage clear. [Temple Boss Start and Pak checks](evidence/N5/alternate-exits/RESULT.md#earned-temple-boss-start-on-the-cartridge)

Ares and Gopher64 both completed the nine default stages from one uninterrupted New Game. The 369,027 inputs matched the independent host at all 1,490 samples, and all 18 entry and exit framebuffers matched between emulators. Both played the full ending and returned to the ninth map slot. [Independent ares campaign](evidence/N5/live-campaign-chain/RESULT.md#independent-new-game-through-the-ending-in-ares)

Normal Dragonfly now has a perfect cartridge clear from WENTER. Gopher64 matched all 59,094 states, earned 60/60 treasures and defeated the nine boss enemies for a 54,500-point WATEND finish. [Perfect Dragonfly route](evidence/N5/dragonfly-water/RESULT.md#perfect-normal-dragonfly-exit)

The perfect Dragonfly route also passes with Max's playable body, the release campaign setting. December 2: the ares cartridge matched all 60,811 host ticks exactly and finished WATEND with 60/60 treasures and 54,500 points, at about 29.7 fps. [Perfect Dragonfly with Max's playable body](evidence/N5/dragonfly-water/RESULT.md#perfect-dragonfly-with-maxs-playable-body)

The cartridge and original Mac engine both earned all twelve exterior gems in Bonus 8. Gopher64 finished this route with 30/48 and 21,000 points. [Both drum exteriors](evidence/N5/bonus-stages/RESULT.md#all-twelve-bonus-8-exterior-gems)

The standalone indexed Temple builds cold-loaded each other’s port-one saves in stock RetroArch and Gopher64. Both restored the original CRC and stage clock. [Transfer instructions and receipts](evidence/N64_DEMO/cartridge/RESULT.md#moving-a-temple-pak-between-gopher64-and-retroarch)

Gopher64 finished normal Dragonfly with 45/60 treasures and 44,000 points. All 54,682 states matched the host through WATEND. The original Mac engine independently collected all eight opening pearls. [Dragonfly collection evidence](evidence/N5/dragonfly-water/RESULT.md#opening-arc-and-dome-shaft)

The indexed Temple build for RetroArch/ParaLLEl-N64 averages 30.918 fps. Its slowest boss interval improved from 19.142 to 22.679 fps. The packaged launcher cold-restored a fresh Controller Pak note. [ParaLLEl review and measurements](evidence/N64_DEMO/cartridge/RESULT.md#indexed-temple-on-parallel-n64).

Bonus 8 now reaches 33/48 and 19,000 points in Gopher64 by riding the far drum to collect five exterior gems. The original Mac engine earned all six exterior gems on the first drum. [Bonus 8 evidence](evidence/N5/bonus-stages/RESULT.md#exterior-gems-on-the-rotating-drums).

The assembled campaign with the indexed Temple renderer is in `build/n64/review/campaign-indexed-20261129/`. Two independent 53,542,912-byte production builds matched. Gopher64 verified all eighteen asset sets and cold-restored an ordinary Temple save. [Build and save evidence](evidence/N5/campaign-assets/RESULT.md#assembled-preview-with-the-indexed-temple-renderer).

Gopher64 collected 31/48 in Bonus 8 across both rotating drums. The clock expired with 15,500 points, one hat and zero deaths. The original Mac engine independently earned the first three pearls. [Roller crossing](evidence/N5/bonus-stages/RESULT.md#bonus-8-crossing-of-both-drums)

The room-indexed Temple renderer reached 31.264 fps in Gopher64 and 26.111 fps during its slowest boss interval. All 26,526 states, four render windows, the ordinary exit and a production cold Pak restore passed. [Temple measurements](evidence/N5/temple-palette-scale/RESULT.md#drawing-objects-in-room-order)

All nine X layouts have direct cartridge exit evidence. Gopher64 completed the six Temple, Cat, Lair, Monkey, Rat and Halls alternates with exact host traces and 24 framebuffer and stereo windows. CHRISTX averaged 26.11 fps. The earned Temple map entry is verified below. The other eight map entries await equivalent evidence. [Alternate exits](evidence/N5/alternate-exits/RESULT.md)

Gopher64 v1.2.2 completed all nine default stages in one 8 MiB New Game session. All 1,490 sampled states matched across 369,027 ordinary inputs. The cartridge played all 1,530 ending pictures, restored the earned Halls results and returned to the ninth map slot. [Uninterrupted campaign](evidence/N5/live-campaign-chain/RESULT.md#new-game-through-the-ending-in-gopher64)

The native Cat Caves entrance is silent for the first two seconds and audible after landing. The normal ares prefix, full ares route and a fresh Gopher64 fall pass that audio and framebuffer check. [Cat opening audio](evidence/N5/light-contributions/RESULT.md#cat-caves-audio-before-and-after-landing)

The standalone Temple review in `build/n64/review/temple-prewarmed-20261129/` completes the full reference route at 31.03 fps in ares and 31.18 fps in Gopher64. The boss-room low remains below 30. Its ordinary controller route, frontend captures, stereo checks and cold Pak restore passed. [Temple timing and review](evidence/N5/temple-palette-scale/RESULT.md#reusing-validated-room-vertices)

Eight of the nine timed bonuses now have perfect Gopher64 collections. TRAP collected 58/58 for 33,500 points on Gopher64 and the native Mac reference using the same controller. Bonus 8 has an eleven-pearl cartridge route. [Bonus evidence](evidence/N5/bonus-stages/RESULT.md#both-trapezes-and-the-trap-finish)

The assembled ending now plays from earned Halls through results and the ninth map slot with zero ares cache-coherence warnings. Two production builds matched and the new cartridge passed a cold Pak restore. [Ending evidence](evidence/N5/ending/RESULT.md#coherent-ending-playback-from-the-earned-halls-exit)

Bonus 8 now places all 48 collectibles on their moving drums and applies the authored ice and lethal lava. An earlier ordinary cartridge route collected eleven pearls. The native reference and cartridge also both lost the initial hat after sliding into the lava. [Roller and lava evidence](evidence/N5/bonus-stages/RESULT.md#bonus-8-roller-contacts-and-lava)

Ares and Gopher64 both completed four consecutive normal stages from New Game and entered playable Monkey Madness. A separate earned Monkey Pak run continued through the four remaining stages, all 1,530 ending pictures and the ninth map location. Its 645 sampled gameplay states matched. [Campaign evidence](evidence/N5/live-campaign-chain/RESULT.md#independent-four-stage-run-and-earned-monkey-to-ending-run) · [Standalone Temple compatibility](evidence/N64_DEMO/parallel-temple/RESULT.md)

The earned normal Halls exit now plays the complete ending in the assembled 8 MiB emulator cartridge. Fifty ordinary inputs from the key-return save triggered all 1,530 pictures and the stereo finish, followed by the 36,500-point results and the ninth map location. All nine default stages and nine bonuses passed the linked asset audit. Physical playtests remain pending. [Earned ending](evidence/N5/ending/RESULT.md#earned-wstart-exit-movie-and-return-to-the-campaign-map) · [Stage transfers](evidence/N5/rat-halls-transfer/RESULT.md)

Normal Halls completed on the 8 MiB cartridge with 31,500 points. All 26,900 states matched the host through the boss, key and WSTART exit. All nine default stages now have individual cartridge exits. Halls averaged 31.23 fps. The opening descent was silent and the later gameplay clips were audible. [Halls cartridge evidence](evidence/N5/halls-throw-timing/RESULT.md#normal-halls-cartridge-exit)

One new-game cartridge boot now completes Temple, Cat Caves and Lair through their ordinary results and maps, then reaches playable Dragonfly. It consumed 118,208 controller inputs and matched all 477 sampled host states. [Three-stage cartridge run](evidence/N5/live-campaign-chain/RESULT.md)

The assembled ROM also played the entire normal Lair from the earned Cat map. All 47,863 ordinary fixed-clock inputs matched the host through UNDONE, followed by the results, map and movement in WENTER. [Continuous Lair evidence](evidence/N5/live-lair/RESULT.md)

The assembled cartridge accepts an earned Lair clear, opens Dragonfly from the map and saves and restores playable WENTER. A flushed 32 KiB Controller Pak retained the original 14,243-byte Lair note alongside the new 13,608-byte Dragonfly note. [Lair-to-Dragonfly cartridge evidence](evidence/N5/lair-dragonfly-transfer/RESULT.md)

The normal playable campaign cartridge now carries the full finale. A playback diagnostic using the identical DragonFS presented all 1,530 frames with synchronized stereo sound. [Finale cartridge evidence](evidence/N5/ending/RESULT.md#finale-in-the-normal-playable-cartridge)

The current private standalone Temple bundle is in `build/n64/review/temple-fenced-20261128/`. Its full reference replay averaged 30.70 fps, with a 22.61 fps low over a thousand inputs. Its full live run reached SEEYA and Play Again with clean stereo output. All 49 frontend captures matched the previous review, and a separate Gopher64 process cold-restored the exact production cartridge’s Pak note. The Temple controller now accepts movement and a new attack while the menu button is still held. The cartridge regression reproduces the old input loss and covers the corrected return from Pause, one Pak save and two exact restores. The assembled Cat-to-Lair handoff retains its earned exit and matches the host through the first turn and pause. [Controller evidence](evidence/N64_DEMO/resume-controls/RESULT.md)

**Earlier in-game HUD cartridge.** The private bundle is in `build/n64/review/temple-in-game-20261128/`. During gameplay the HUD shows hats, health, score and treasure. A recent hit leaves a short trail on the meter, and pickup feedback keeps the new treasure total visible. The cartridge completed Temple at 30.39 fps. Four actual gameplay captures are beside the ZIP in `gameplay.png`. [In-game HUD evidence](evidence/N64_DEMO/temple-interface/RESULT.md#in-game-health-lives-and-collection)

Normal Aztec Circus supplies the eighth verified default campaign exit. It finished with 18,500 points and 39,639 matching host states at 31.10 fps overall. The alternate also cleared. [Circus results](evidence/N5/circus-finish/RESULT.md#verified-full-cartridge-runs)

Normal Dragonfly supplied the seventh exit. The cartridge reached WATEND with 32,500 points and matched 46,730 host states. Normal Dragonfly averaged 28.26 fps and clipped two samples. The alternate reached WATENDX at 31.28 fps with clean audio. [Dragonfly cartridge results](evidence/N5/dragonfly-water/RESULT.md#completed-cartridge-routes)

**The first assembled campaign handoff passes in ares.** A full controller recording earned the Temple clear and selected Cat Caves from the map. The 8 MiB cartridge accepted normal Cat movement, pause and resume. The shared filesystem now contains eight default stages and nine bonuses across 300 rooms. Halls, later campaign transfers and the ending remain open. [Temple to Cat Caves](evidence/N5/temple-cat-transfer/RESULT.md) · [Cartridge contents](evidence/N5/campaign-assets/RESULT.md)


**Bonus-stage cartridge checks.** All nine archives convert and reach a normal-start terminal outcome in ares. Bonuses 1 and 5 also earn perfect collection. The integrated Temple frontend retains all 42 reviewed frames and both Pak restores. [Detailed checks](evidence/N5/bonus-stages/RESULT.md)

**Temple rapid-pickup candidate.** The private playable bundle is in `build/n64/review/temple-burst-20261128/`. The revised HUD shows the five-pickup run in DRUM, then restores the level total. The full Temple route passed at 30.56 fps. All 48 menu captures, the Pak save and both restores matched the stick-navigation build. [Cartridge evidence and hashes](evidence/N64_DEMO/temple-interface/RESULT.md)

**Earlier on 28 November.** Rat Race supplied the fifth verified normal exit. Rat Race reaches the boss, earns its 5,000-point award and exits through RATEND with 26,833 matching host/cartridge states. Its 29.79 fps average misses the 30 fps target. Lair previously reached its normal exit with 19,200 points at 28.96 fps. [Rat Race cartridge evidence](evidence/N5/rat-race-lift/RESULT.md) · [Lair evidence](evidence/N5/lair-mine-timing/RESULT.md)

**Temple HUD and menu upload cost reduced.** All 42 frontend views and Pak checks pass. The HUD background takes 274 µs through RDP completion in the scoped test, down from 949.5 µs. [Timing and ROM evidence](evidence/N64_DEMO/hud-uploads/RESULT.md).

**27 November — standalone Temple cartridge.** Both ROM byte orders build. The little-endian image boots directly in ares and plays through the opening in stock Gopher64, including a Controller Pak save and fresh-process load. Physical console and wider emulator checks remain open. [Cartridge evidence](evidence/N64_DEMO/cartridge/RESULT.md).

**Delivered for review on another machine.** The latest Temple demo and frontend
are on `main` (PR #106). Use [the review handoff](REVIEW_HANDOFF.md) for the private
playable download, checksums, portable launcher and both source build paths.
The original checkout's older uncommitted experiments are preserved on a
separate source-checkpoint branch. The earlier campaign deferral ended with the November 27 continuation.
The older milestone/deadline notes below are retained as history.


**Current milestone: finish the Temple demo frontend.**
Follow [the demo goal loop](N64_DEMO_GOAL_LOOP.md), deadline
**23 November 2026, 16:58:50 UTC / 10:58:50 America/Chicago**.
The earlier development menu was rejected. Follow [the finish plan](N64_DEMO_FINISH_PLAN.md):
retail title artwork, controller navigation, matching HUD, safe confirmations
and verified menu/Pak flows. The original deadline has passed; do not reset it.
Full-game N5 remains deferred.

**The controller-driven frontend is implemented and passes emulator checks.**
All ten screens, a real Pak save and two exact restores pass, with menu clock
freezing asserted. All 179 host tests and 72 legacy HUD pixel cases pass.
The title uses retail artwork, and the live HUD/menus share the stone skin.
See [frontend evidence](evidence/N64_FRONTEND/RESULT.md). Physical Enter/Pause
is owner-confirmed; synthetic pad tests are not full manual play evidence.

**Earlier interactive Temple baseline (before frontend replacement).**
The isolated build command produces a 5,128,192-byte live ROM from retail inputs,
without private reference recordings. Two fresh builds are byte-identical; the
final ROM boots in ares v148. Temple completes with 26,526 matching states,
and 63 target images were inspected across seven rooms. Synthetic live-loop
controls and Pak save/load pass; physical Enter/Pause was later owner-confirmed. Full manual keyboard/gamepad
play is still separate from synthetic input tests.
Use [the demo guide](N64_DEMO.md) and [evidence](evidence/N64_DEMO/RESULT.md).
Full N5 is deferred; this does not complete the entire N64 game.

**Room-light contribution reuse passes scoped ares checks.**
Cat's prefix improves from 29.779292 to 30.371881 fps; full Cat reaches
30.716262 fps with 35,886 exact states. Temple and Spikes retain 26,526 /
34,836 exact states at 30.308880 / 30.923829 fps. Temple is slightly slower
than its 30.565051-fps baseline; this is a route-specific tradeoff. All four
route averages pass 30 fps within 8 MiB. All 177 host tests, the actual MIPS
probe, 10,000 original-shader comparisons and fresh native Temple event order
pass. All sixteen inspected PNGs and four DFS payloads match their baselines.
Cat's silent-opening AV failure and sub-30 sustained windows/local hitches
remain open. Normal exits stay **3/9 defaults**; full N5 and native fidelity
remain open. Candidate 23 is unchanged. See
[lighting evidence](evidence/N5/light-contributions/RESULT.md).

**Cat Caves now reaches its normal exit in ares.**
The movable-body/force/ownership change retains 35,886 exact recorded states
through both balloon rides, all three Jaguars and the authored exit. Full Cat
averages 30.428347 fps / 7,346,176 bytes with passing profile/audio/residency and
199 matching enemy-health receipts. Its strict silent-opening AV check and the
earlier 29.779292-fps prefix/local-hitch requirements remain open. All 172 host
tests and the actual ownership probe pass. Fresh Temple/Spikes retain 26,526 /
34,836 exact states and pass shared gates at 30.565051 / 30.961069 fps. All sixteen
raw PNGs (Cat prefix/full plus both shared routes) were inspected. Normal-start
exits are now verified for **3/9 defaults**; full N5 and native fidelity remain
open. Candidate 23 is unchanged. See
[movable evidence](evidence/N5/movable-forces/RESULT.md).

**Native parabolic bounce paths now cross Cat's cart.**
Actual C follows 108 native cart displacements within 0.000211 units; all 168
host tests and the N64 bounce probe pass. Actual Cat retains 25,094 exact states
through all three keys, the main door and balloon shelf at 31.246222 fps /
6,891,520 bytes. Its balloon capture, full-level and silent-opening AV gates
remain open. Actual Temple and Spikes complete with 26,526 / 34,836 exact states
and passing shared gates at 30.601093 / 30.971064 fps; all twelve PNGs were
inspected. Six host restores preserve both recordings exactly. New ordinary
controls retain landing checks; Spikes observes pad orientation and finishes
without a death. Balloon parent physics is the next missing behavior.
Candidate 23 is unchanged; full N5 stays open with **2/9** completed defaults.
See [bounce evidence](evidence/N5/parabolic-bounce/RESULT.md).

**Authored path directions and reversal now work.**
Backward paths initialize/reset correctly; reverse toggles current direction.
All 167 tests and the actual N64 probe pass. Actual Cat retains 16,976 exact
states at 31.253103 fps / 6,457,344 bytes and launches its cart, but the later
landing, full-level and silent-opening AV gates remain open. Actual Temple and
Spikes complete with 26,196 / 33,043 exact states and passing profile/audio/
residency/AV checks at 30.564730 / 30.940202 fps. All twelve PNGs were inspected;
Temple's four remain byte identical to PR100. Three host restores preserve the
cart recording exactly. Bounce fidelity and balloon parent motion remain next.
Candidate 23 is unchanged; full N5 stays open with **2/9** completed defaults.
See [path-direction evidence](evidence/N5/path-directions/RESULT.md).

**Vertical ropes now retain native stopping motion.**
AC06 integrates authored damping and retains vertical velocity; the native
50-sample stopping check stays within 0.000313 units. All 163 tests and the
actual N64 dynamics probe pass. Actual Cat retains 16,976 exact states through
the wind key and upper exit ledge, then stops at the cart. Its 31.253099-fps
prefix passes audio/residency; full-level/strict AV and local hitches stay open.
Actual Temple and Spikes complete with exact states and passing shared gates
at 30.567809 / 30.901846 fps. Their captures were inspected. The public fixture
reproduces Cat's tested controls and earned recovery. Cart direction semantics
are the next correction. Candidate 23 is unchanged; full N5 stays open with
**2/9** completed defaults. See [rope evidence](evidence/N5/vertical-rope-damping/RESULT.md).

**Invisible solid bodies now retain their collision geometry.**
Actual Cat executes 14,925 exact host/ROM states through the turtle pool, second
key and earned checkpoint recovery. Its longer prefix averages 31.251252 fps /
6,330,368 bytes; full-level/strict AV gates remain unpassed, and the shorter
28.468150-fps window and local hitches remain open. Actual Temple and Spikes
complete with exact states and passing profile/audio/residency/AV checks at
30.680465 / 30.939603 fps. Captures were inspected; all 162 tests pass.
Further host controls reach the wind key and expose missing vertical-rope
stopping inertia. Candidate 23 is unchanged. Full N5 stays open with **2/9**
completed defaults. See [hidden-collision evidence](evidence/N5/hidden-collision-bodies/RESULT.md).

**Missing-texture fallback now matches the native source table.**
The matched Spikes skull-arena capture replaces solid black limbs with the
existing ASTON128 texture. All 159 tests pass. Actual Spikes retains 33,065 exact
states at 30.943807 fps / 6,318,080 bytes, with passing audio/residency/AV and enemy
health checks; all four images were inspected. Temple's rebuilt ROM is identical
to the verified PR97 ROM. Actual Cat retains 7,129 exact key-route states;
28.450730 fps and its silent opening leave performance/strict AV gates unpassed.
All four Cat images were inspected. A longer native timing trace lets the host
route reach Turtle's first shelf; the next timed moving-platform jump fails.
Candidate 23 is unchanged. Full N5 stays open with **2/9** completed defaults.
See [fallback evidence](evidence/N5/missing-texture-fallback/RESULT.md).

**Cat’s first key and blade exit now pass on N64.**
Authored pickup actions execute, and disabled directional fields stop applying
force. The ordinary route retains 7,129 exact host/ROM states, returns to
CKWHALLZ with 6,600 points/three lives, and passes host reset/restores. All 155
tests pass. Temple’s actual regression passes at 30.657527 fps / 7,268,352 bytes;
Spikes passes at 30.905525 fps / 6,313,984 bytes. Both full runs retain exact
states and passing audio/residency/AV checks; all eight captures were inspected.
Cat’s 28.462151-fps prefix and silent opening
leave performance/strict AV gates unpassed. Further play reaches Turtle but
fails the first shelf jump. Candidate 23 is unchanged, and full N5 remains open with **2/9** completed defaults. See
[pickup/field evidence](evidence/N5/pickup-actions-force-gates/RESULT.md).

**Land punch recovery passes shared gameplay regressions.** The authored
`STUN_WHILE_PUNCHING` override now distinguishes interrupted hits from continued
nearby attacks. Normal Cat inputs defeat Tony; a longer route earns the first
key's 6,600 points
and retains 7,210 exact host/ROM states. Its 29.022417 fps fails the performance
target; missing pickup-action conversion prevents blade verification. Actual
Temple completes with 26,196 exact host/ROM
states at 30.726275 fps / 7,276,544 bytes; native event order, audio, residency and
four inspected AV images pass. A fresh ordinary Spikes controller completes in
the host with 18,000 points/two lives; its actual N64 replay matches all 33,065
states at 30.868081 fps / 6,313,984 bytes, with passing audio/residency/four AV
windows and 55 exact enemy-health observations. All four images were inspected;
native gray/textured skull limbs contrast with black N64 limbs in different
poses, leaving a concrete visual follow-up.
All 152 tests, 19 unchanged converted bundles per baseline level and nine host
reset/restores pass. Previous fixed recordings diverge after the combat change;
these are fresh adaptive completions. Candidate 23, its known GUI dips, and the
**2/9** completed-default count are unchanged. Full N5 remains open. See
[punch-recovery evidence](evidence/N5/land-punch-recovery/RESULT.md).

**Cat Caves now converts and executes from its normal entrance; progression remains open.**
The continuous profile retains authored sprite/light/sound children and uses a
1,024-slot shared pool with explicit exhaustion. A stale bumper whitelist now
validates already-supported conveyors. The actual 2,830-input entrance/fight
prefix retains **2,831 exact host/ROM states**, **1,490 completed frames**, measured
**31.240797 fps / 5,470,208 bytes**, and passing residency/audio counters. Four
images match the inspected prior run. Tony leaves the fight area and drops;
he is not defeated. No active fireball area or level exit is reached. The short
run does not pass the full profile gate, and its silent opening leaves the
four-nonsilent-window AV gate unpassed. BALLYUP's axis-radial force and a texture
warning also remain unresolved. All 150 host tests, 19 unchanged binary bundles
each for Temple/Spikes, and 26,529 exact Temple host states pass. Candidate 23
and the **2/9** default completion count are unchanged. See
[normal-entry evidence](evidence/N5/continuous-retail-entry/RESULT.md).

**Large continuous-product saves pass scoped host and N64 Pak checks.**
SV05 bit 1024 losslessly omits positive-zero float groups only when the previous
encoding exceeds the unchanged Pak target. An 82-product synthetic checkpoint
shrinks **15,365 → 9,305 bytes**; two 37-page generations, reset/load, fresh
newest/fallback readers and a separate 512-byte note pass in ares. Shared
scene/particle compaction also passes at 9,391 bytes. All 145 host tests pass;
26,528 full-route Temple host snapshots retain their exact bytes. An actual
Temple earned-Pak continuation retains 2,529 states/four inspected images,
clean audio and unchanged media. Existing fitting records and dense-save
reading remain compatible. This preserves every live product; it changes no
pool budget or exhaustion policy. Candidate 23 is unchanged. Normal Cat
conversion/resource policy, live performance, broader fidelity and full N5
remain open. See [compact-particle evidence](evidence/N5/compact-particle-saves/RESULT.md).

**Temple candidate 23 is available for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-23/Launch Temple.command`.
Clean merged source `0ddbbc9` includes [PR #92](https://github.com/chrissotraidis/montezumasreturn/pull/92).
All 619 source hashes match that commit; all 196 core assets match candidate 22.
ROM: **5,177,344 bytes**, SHA-256
`e9bd170779ad2cecc9a9019b1a9e2a48b396d08e80a0fb31313e45cde2a1b61f`.
The first ROM load renders NGCAVE without reload; the retained TIME 2:17 image
was inspected, and normal Quit unloads the ROM and closes ares. The matching
full-route AV benchmark passes at **30.672495 completed fps / 7,260,160 bytes**,
with worst draw **40.365 ms**. However, actual idle GUI play has early five-second
submitted-draw windows as low as **23.74 fps**, later settling around 30 fps.
This is **not sustained live 30-fps acceptance** or hardware evidence. Candidate
22 also has early sub-30 windows. Broader visual fidelity, physical controls,
listening, GUI Pak interaction and owner acceptance remain open. Candidates
21–23 share the lighting profile; switching from 20 or earlier needs a new save.
All earlier folders/saves and the older root Finder shortcut are preserved.
Full N5 remains open. See [object-pose evidence](evidence/N5/object-pose-prewarm/RESULT.md).

**Cat Caves hidden-product accumulation is reproduced natively.** Two ordinary
180-second stationary holds preserve their route prefixes exactly. One peaks
at three fireballs; at the second position, live products grow **2 → 82** while
both factories remain active and products receive zero active updates. A small
fixed pool inferred from moving-route observations is therefore unsafe. The
native allocation/save policy still needs evidence; full conversion remains
guarded. This adds no normal-start completion. See
[continuous-particle evidence](evidence/N5/continuous-particles/RESULT.md).

**Initial object pose preparation passes Temple and shared Spikes gates.**
Temple worst draw improves **44.515 → 40.365 ms**, with **30.672495 fps** /
**7,260,160 bytes**, 26,529 exact states, 14 unchanged normal images and four
unchanged inspected AV images. Memory rises 40 KiB; local hitches remain open.
The actual source uses existing matrix sets and N64-only point-kernel alignment;
it changes no scalar lighting math or command-cache policy. All 145 host tests,
the N64 lighting primitive, Temple fresh-Pak continuation and menu controls pass.
Shared Spikes completes 33,927 states at **30.717955 fps / 6,445,056 bytes**,
with unchanged AV images and byte-identical earned two-generation Pak media.
Both fresh 7,080-state readers retain eight images each and unchanged media.
Candidate 23 packages this source; candidate 22 is preserved. Broader fidelity,
physical input/listening, owner acceptance and full N5 remain open. See
[object-pose evidence](evidence/N5/object-pose-prewarm/RESULT.md).

**Temple candidate 22 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-22/Launch Temple.command`.
Clean merged source `cbb9d05` comes from [PR #90](https://github.com/chrissotraidis/montezumasreturn/pull/90).
All 619 source hashes match that commit; all 196 core assets match candidate 21.
ROM: **5,177,344 bytes**, SHA-256
`c65823ab957460e9d0bf78d9db9c65b9e958daa982a6b64eee2a0713e09c18b3`.
The direct launcher renders NGCAVE on its first load without reload. Its saved
TIME 0:22 image was inspected; normal Quit unloads and closes ares. It includes
the WATERWAY correction and the verified **72.305 → 44.515-ms** worst-draw
improvement. Candidate 21 and earlier folders/saves remain preserved; 21 and 22
share a profile, while switching from 20 or earlier requires a new save. The
private guide clarifies that compatibility. The older root Finder shortcut is
unchanged. Physical controls/listening, GUI Pak interaction, broader fidelity,
local hitches, owner acceptance and full N5 remain open. See
[prewarm evidence](evidence/N5/room-light-prewarm/RESULT.md).

**Initial room lighting preparation passes Temple verification.** Moving immutable
room frames/default colors to loading reduces worst production draw **72.305 →
44.515 ms** and improves completed frame rate **30.292087 → 30.563593 fps**.
Measured footprint is **7,219,200 / 8,388,608 bytes**. All 26,529 states, 14
standard images and four inspected AV images remain unchanged. A fresh earned-Pak
reader preserves 2,529 states/four images and all media bytes; pause/restart and
menu save/load fixtures pass. All 145 host tests pass. The remaining worst draw
still exceeds one frame interval; broader fidelity and physical testing remain
open. Candidate 22 packages this change; candidate 21 is preserved.
See [prewarm evidence](evidence/N5/room-light-prewarm/RESULT.md).

**Temple candidate 21 is available for owner playtesting.** Its direct launcher is
`build/n64/playtests/temple-polish-20261122-21/Launch Temple.command`.
Clean merged source `ffdd342` comes from [PR #88](https://github.com/chrissotraidis/montezumasreturn/pull/88).
All 619 packaged source hashes match that commit; all 196 core staged assets
match the verified lighting bundle. ROM: 5,177,344 bytes, SHA-256
`8a8f74ae76e444f60e39372d5e01d3fd7f250d96523f275957e0fb63317075cf`.
The direct launcher renders NGCAVE on its first ROM load without reload;
the saved TIME 0:34 image was inspected, and normal Quit unloads then closes ares.
Room lighting includes the WATERWAY darkest-color correction. The matching
AV benchmark completes at 30.292087 fps / 7,256,064 bytes, but its 72.305-ms
worst draw and broader fidelity remain open. Start a new save: earlier candidate
profiles are incompatible; candidate 20 and all earlier folders/saves are preserved.
The older root Finder shortcut is unchanged. Physical controls, listening, GUI
Pak save/load and owner acceptance remain unverified. Full N5 remains open.
Private audit: `cat-lava-20261122-1/owner21-package-audit-1.json`.

**Temple lighting and compact scene saves pass scoped integration checks.**
Temple's rebuilt AV ROM is byte-identical to the measured 30.292087-fps /
7,256,064-byte ROM. The Spikes compact-codec prototype completes all 33,927
states at 30.782560 fps / 6,400,000 bytes, with four unchanged inspected AV images.
The unchanged two-generation cap holds: each earned note is 14,131 bytes.
Final-source fresh generation-2 and corrupt-newest generation-1 readers each
match 7,080 states, preserve unrelated notes and leave media unchanged. All
145 host tests, the final N64 codec and Temple control/Pak failure fixtures pass;
all 26,528 Temple snapshot hashes remain unchanged. Local hitches and broader
fidelity remain open. Candidate 21 packages the merged foundation as recorded above; candidate 20
and its saves are preserved. Full N5 remains open. See
[compact-save evidence](evidence/N5/compact-scene-saves/RESULT.md) and
[lighting-cost evidence](evidence/N5/room-lighting-cost/RESULT.md).

**Cat Caves continuous-fireball foundation is in progress.**
All **144 host tests pass**. Explicit controller export now connects through the
normal N64 live/replay initialization, event delivery, completed-pose tick,
restart and snapshots. Temple completes with **54 controllers / six messages**:
all **26,529** gameplay rows match the previous baseline and host exactly.
A real earned ares Pak checkpoint uses **12,810 bytes / 51 pages**; reset/load
and a fresh **2,529-state** continuation pass, preserving all Pak bytes. Three
host reset/load checkpoints also preserve the full route. Default Temple/Spikes
asset bundles remain identical (15/17); Spikes controller export succeeds, but
its new runtime still needs verification.

The optional normal room path now corrects a reproduced WATERWAY black ledge:
its missing native 17% darkest-color transfer is implemented and the actual
capture retains texture. All 65,024 observed native shade-table entries match an
independent reconstruction. The corrected full Temple route retains 26,529 exact
states / 13,483 frames; all 144 host tests and the N64 shader primitive pass.
Performance, broader visual fidelity and owner promotion remain open. See
[palette-transfer evidence](evidence/N5/room-palette-transfer/RESULT.md).

Experimental flat-face room lighting now runs through the normal Temple draw
path: all 26,529 gameplay rows remain exact. Finite directional shading and signed
surface coefficients match 7,020 / 73,710 controlled native samples. A bounded
CPU color cache preserves all 14 experimental captures and reduces raw mean draw
time from 25.893 to 13.009 ms. The initially black WATERWAY ledge is corrected by the native palette transfer
described above; whole-scene fidelity remains open.
The completed AV experiment fails performance at **22.772539 fps**; all 13,483
frames finish, memory is 6,944,768 / 8,388,608 bytes and four AI capture windows
pass. Recorded-command reuse subsequently preserves all 26,529 states / 14
images and reduces raw mean draw time further to 10.308 ms; its AV timing is
not yet run. This optional
experiment is not an accepted visual fix or owner package. Objects retain baked
shading; native light ordering and Cat's periodic-product resource/save policy
remain open. Candidate 20 is
unchanged. See [continuous-particle evidence](evidence/N5/continuous-particles/RESULT.md).

The sprite, audio and material paths have separate component evidence. Eight
synthetic N64 geometry views and four privately exported BLOW2 room views are
inspected. Moving the room test light changes 28,750 pixels, then returning it
restores the exact image. Temple/T2 converted binary bundles remain identical
(15/17). These views do not prove normal Cat Caves gameplay or fix all reported
texture defects. Complete scene lighting/order, resource and save-size policy,
retail conversion and full-level performance remain open. Candidate 20 remains
the owner build. See
[continuous-particle evidence](evidence/N5/continuous-particles/RESULT.md).

**Cat Caves factory-force support is in progress.** The native first-key
route and a fresh control match all 7,006 states. The prototype matches 232
native force vectors; 118 host tests and two asset-free N64 components pass.
Existing Temple/T2 binary assets are unchanged. Full Temple passes 26,529
states, 31.258287 fps and four unchanged inspected AV images. Shared T2
passes 33,927 states, 30.918415 fps, unchanged earned Pak and both 7,080-state
fresh readers. TURTLE's independent conveyor radii now pass 7,228
native/C poses; full Cat Caves conversion explicitly stops at LAVFACT's periodic
particle-emitter constraint. Candidate 20 remains the owner build, and normal Cat Caves
N64 gameplay/full N5 remain open. See
[factory-force evidence](evidence/N5/factory-force-zones/RESULT.md).

**Temple candidate 20 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-20/Launch Temple.command`.
Clean source `e6d2d73`, merged in [PR #85](https://github.com/chrissotraidis/montezumasreturn/pull/85).
All **587** package source hashes match that commit and merged code at delivery;
all **193** staged assets match candidate 19. ROM **5,046,272 bytes**, SHA-256
`12d8da4a7c788d2f97d5ee353a8d2cfaa595ad902bd31573feaf478f26e1eddd`.
The real root Finder shortcut renders NGCAVE at TIME 0:12 on its first load,
without reload. Its saved TIME 0:24 screenshot was inspected; normal Quit
unloads the ROM and exits ares. The early player hitch improves **33.480 →
27.463 ms**; full Temple remains 31.258281 fps. All 81 targeted transition
views match candidate 19. The measured footprint rises by 24,576 bytes and
mean player time is slightly worse. Candidate 19 and earlier saves remain
preserved; candidates 16–20 share the save format. Physical controls,
listening, GUI save/load, owner acceptance, broader fidelity/local hitches
and full N5 remain open. See [collision-grid evidence](evidence/N5/collision-grid-bounds/RESULT.md).

**Temple collision-grid bounds reuse passes scoped verification.** The early
player-update hitch falls **33.480 → 27.463 ms**, with 26,529 exact states,
13,483 completed frames and 31.258281 fps. All 81 targeted transition views
and four AV images are unchanged. Measured footprint rises 24,576 bytes to
6,473,728 bytes; mean player time and the boss window are slightly worse.
Shared T2 passes 33,927 states at 30.974400 fps / 6,301,696 bytes, unchanged
earned Pak media and both 7,080-state fresh readers. All 113 host tests and
512 N64 grid cases pass. Candidate 20 packages this source;
physical testing, broader fidelity and full N5 remain open. See
[collision-grid evidence](evidence/N5/collision-grid-bounds/RESULT.md).

**Temple candidate 19 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-19/Launch Temple.command`.
Clean source `c472b20`, merged in [PR #83](https://github.com/chrissotraidis/montezumasreturn/pull/83).
All **585** package source hashes matched that commit and merged main at
delivery. ROM **5,046,272 bytes**, SHA-256
`9ef4eb07850236129ac9cd7bfc57b028e410e2d0e1636b235fdaed7ee1e2d66b`.
The root Finder shortcut renders NGCAVE at TIME 0:12 on its first ROM load,
without reload. Its saved TIME 0:31 screenshot was inspected; normal Quit
unloads the ROM and closes ares. The known 29-pixel TREASURE edge now retains
scene colors. Full Temple completes at 31.258280 fps; 21 other views have 105
reviewed small edge-pixel changes. Candidate 18 and its saves are preserved;
candidates 16–19 share the same save format. Physical controls, listening,
GUI save/load, owner acceptance, other native fidelity/local hitches and full
N5 remain open. See [history-rendering evidence](evidence/N5/temple-history-rendering/RESULT.md).

**Temple frame-history rendering passes its scoped runtime gates.** The known
29-pixel TREASURE opening now retains preceding scene colors. Full Temple
matches 26,529 states and completes all 13,483 frames at 31.258280 fps /
6,449,152 bytes. Of 775 main/secret-loop images, 753 are unchanged; the gap and
105 reviewed edge-pixel changes account for the other 22. Shared T2 passes
33,927 states, 30.973404 fps / 6,301,696 bytes, both fresh 7,080-state readers
and unchanged earned Pak media. All 31 control and 16 reader images match
candidate 18. Candidate 19 now packages this verified source, as recorded
above. Physical input/listening, owner acceptance, broader native fidelity
and full N5 remain open. See [history-rendering evidence](evidence/N5/temple-history-rendering/RESULT.md).

**Temple frame-history investigation, 22 November:** native after-world markers
confirm previous-frame retention at five tested TREASURE gap samples. A private
full N64 replay preserves all 26,529 states and fills the known 29-pixel gap,
but copying history before drawing also changes 105 edge pixels in 21 other
captures. A depth-limited alternative preserves all 53 images in a 2,000-input
prefix. These diagnostic results preceded the completed source and delivery
checks above; candidate 18 was then the owner build. See [frame-history evidence](evidence/N5/temple-frame-history/RESULT.md).

**Temple candidate 18 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-18/Launch Temple.command`.
Clean source `bddb7fa`, merged in [PR #80](https://github.com/chrissotraidis/montezumasreturn/pull/80).
All **585** package source hashes matched that commit and merged main at
delivery. ROM **5,046,272 bytes**, SHA-256
`434fe90360879ff09951fb4816722d8c0f46a7b1de7efd02266df02bc397ce6b`.
The root Finder shortcut renders NGCAVE at TIME 0:35 on its first ROM load,
without reload. Its saved TIME 0:51 screenshot was inspected; normal Quit
unloads the ROM and closes ares. The production boss window improves
**28.60 → 31.11 fps**, with all 775 route images unchanged. Candidate 17 and
its saves remain preserved; candidates 16–18 share the same save format.
Physical controls, listening, GUI save/load and owner acceptance remain open,
along with other local hitches, native fidelity and full N5. See
[boss-pacing evidence](evidence/N5/temple-boss-pacing/RESULT.md).

**Temple collision-cache validation passes its scoped gates.** The production
boss window improves **28.60 → 31.11 fps**, with 26,529 exact states, all
13,483 frames completed, clean audio and 6,436,864 bytes. All 109 host tests,
524,288 N64 differential cases, baseline/control, current/older Pak readers and
775 pixel-identical route images pass. Shared T2 passes 33,927 states, all
23,937 frames, 30.879974 fps / 6,289,408 bytes and both 7,080-state Pak readers.
Candidate 18 packages this verified source after [PR #80](https://github.com/chrissotraidis/montezumasreturn/pull/80).
Other local hitches, native fidelity, owner acceptance and full N5 remain open. See
[boss-pacing evidence](evidence/N5/temple-boss-pacing/RESULT.md).

**Temple candidate 17 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-17/Launch Temple.command`.
Clean source `951ba0e`, merged in [PR #78](https://github.com/chrissotraidis/montezumasreturn/pull/78).
All **582** package source hashes matched that commit, source and merged
main at delivery. ROM **5,046,272 bytes**, SHA-256
`309547d0fadc2d8d40106c0935328363b7e3cad68092e8a168ce623de913279b`.
The Finder shortcut renders NGCAVE at TIME 0:17 on its first ROM load without
reload. The saved screenshot was inspected; normal Quit menus unload the ROM
and close ares. Physical controls, listening, GUI save/load and owner acceptance
remain unverified. Candidate 16 and its saves are preserved; the private guide
clarifies their shared save format. Worst Temple draw falls 42.608 → 30.919 ms,
with all 775 route images unchanged. The late boss-fight window remains about
28.6 fps, and native fidelity/background presentation/full N5 stay open. See
[model-prewarm evidence](evidence/N5/temple-model-prewarm/RESULT.md).

**Model catalogue prewarm passes its scoped gates.** Full Temple's worst draw
falls **42.608 → 30.919 ms**, with 26,529 exact states, 13,483 completed frames,
31.258206 fps / 6,416,384 bytes and clean audio. All 775 main/side images and
camera records match candidate 16; current/older Pak continuations pass.
Shared T2 passes 33,927 states, 23,937 completed frames, 30.850318 fps /
6,277,120 bytes and newest/fallback continuations (7,080 states each).
All 107 host tests and baseline/render/control/media gates pass. The existing
320 KiB model cap is unchanged; larger catalogues keep demand loading.
Mean Temple draw rises 0.056 ms; the late boss window remains 28.6 fps.
Candidate 17 now packages this verified source.
See [model-prewarm evidence](evidence/N5/temple-model-prewarm/RESULT.md).

**Temple candidate 16 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261121-16/Launch Temple.command`.
Clean source `c6c934f`, merged in [PR #76](https://github.com/chrissotraidis/montezumasreturn/pull/76).
All **582** package source hashes match that commit and merged main at
delivery. ROM **5,046,272 bytes**, SHA-256
`4e05ce5b3acacf51070198717fc5fcbd1d37fa089138232c312fe2cf3dc8d683`.
The Finder shortcut renders NGCAVE at TIME 0:13 on its first actual ROM load
after focusing the viewport, with no reload. Its saved screenshot was inspected;
normal Quit menus unload the ROM and close ares. Physical controls, listening,
GUI save/load and owner acceptance remain unverified. Candidate 15 and its
saves are preserved. FLEX improves 27.88 → 31.36 fps without changing effect
quality; 775 route images remain identical. The 42.608-ms draw hitch, known
TREASURE opening and full N5 completion remain open. See
[audio-pacing evidence](evidence/N5/temple-audio-pacing/RESULT.md).

**Temple audio-pacing change passes its scoped gates.** Explicit plain VADPCM
preserves all 683 whole-disc PCM inputs' predictor/residual data and all
13,827,072 paired RSP output frames (70 streams / 280 pitch/restart cases).
Production FLEX improves **27.878818 → 31.363085 fps** with unchanged gameplay.
All 107 host tests, baseline/render/control/media and isolated audio checks
pass. Full Temple: 26,529 exact states, 13,483 completed frames, 31.258223 fps /
6,404,096 bytes, clean audio and current/older Pak continuations. All 775
main/side images and camera records match candidate 15. Shared T2 AV/Pak
passes 33,927 states at 30.846978 fps / 6,223,872 bytes; newest/fallback
continuations each preserve 7,080 states and unchanged media. Worst Temple
draw remains 42.608 ms; late stalls and native fidelity remain open.
Candidate 16 now packages this verified source.
See [audio-pacing evidence](evidence/N5/temple-audio-pacing/RESULT.md).

**TREASURE source coverage is now classified.** A measured native projection
and framebuffer-marker control reproduce the same thin source-edge opening
in the original 640×480 renderer. The complete control preserves all 26,110
reference states and the earned exit/profile result. This rules out treating
the strip as a packed-mesh-only crack; native retained framebuffer contents
and N64 clearing still differ in presentation. Candidate 16 preserves this
geometry while improving audio pacing.
The current FLEX interval measures 27.878818 fps; a 6,001-state diagnostic
passes and identifies player, music and particle costs for the next polish
step. See [native coverage and pacing evidence](evidence/N5/temple-native-coverage/RESULT.md).

**Temple candidate 15 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261121-15/Launch Temple.command`.
Clean source `21386ea`, merged in [PR #73](https://github.com/chrissotraidis/montezumasreturn/pull/73).
All **579** package source hashes match that commit, current source and merged
main. ROM **4,915,200 bytes**, SHA-256
`da3d9f3a8b950a2594b784ca2cf2d906aa02edde76d93a5ea8efc1f05593db68`.
The Finder launcher renders FUNNEL at TIME 0:08 on its first ROM load, then
NGCAVE. Its saved screenshot was inspected; normal Quit menus unload and close
ares. Automated Return/Right holds did not reach ares's polled game input;
physical controls, listening and owner acceptance remain unverified. Candidate
14 and its saves remain preserved. Worst production Temple draw improves
60.938 → 44.850 ms; the hitch and TREASURE's 29 exposed pixels remain. Full N5
stays open. See [evidence](evidence/N5/temple-floor-and-hitch/RESULT.md).

**Temple texture prewarm and command reuse: gates pass.**
The full Temple production run reduces worst draw from 60.938 to 44.850 ms,
with 31.258221 completed fps and a 6,395,904-byte footprint. All 107 host
tests, seven baselines, controls/media, main/secret routes and current/older
Pak readers pass. All 775 route captures match the accepted precision source
pixel for pixel. Sixty-one paired views around the cold draw also match,
with unchanged camera/state and no exposed background. The hitch and
TREASURE's 29-pixel opening remain; its later native coverage classification
is recorded above. T2's 33,927-state component and semantic mixed-boss restore audit pass;
shared T2 AV/Pak and fresh-process newest-generation/corrupt-newest fallback
continuations also pass (7,080 states each). Candidate 15 now packages this accepted source. See
[investigation evidence](evidence/N5/temple-floor-and-hitch/RESULT.md).

**Temple candidate 14 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261121-14/Launch Temple.command`.
Clean package source `35c9a25`; all **578** source hashes and the ROM match.
ROM **4,915,200 bytes**, SHA-256
`6602cbd16e01b030d923bf6da75841a4d26e2daa6d6ad82a0eaa4303bd03cb14`.
It includes the verified room precision fix. The Finder launcher renders NGCAVE
from its first ROM load, and normal Quit menus unload and close ares. The saved
launch screenshot was inspected. Candidate 13 and its saves remain preserved.
TREASURE, brief hitches, physical input/listening and owner completion remain
open. See [room-precision evidence](evidence/N5/room-precision/RESULT.md).

**Temple room precision passes its scoped gates.** Finer room coordinates close
four brief DRIGHT openings across 201 consecutive paired views, with unchanged
player/camera states. All 104 tests, seven baselines, controls/media, the
26,529-state main and 21,922-state secret routes, and both old/current save
readers pass. All 529 main and 246 side images were reviewed; no new exposed
background appears. Production AV completes all 13,483 frames at 31.258333 fps
with a 6,273,024-byte footprint and clean counters. TREASURE's 29-pixel opening,
a 60.938-ms draw hitch, native fidelity and owner acceptance remain open.
Candidate 14 is now packaged for owner playtesting. See
[room-precision evidence](evidence/N5/room-precision/RESULT.md).

**Temple candidate 13 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261121-13/Launch Temple.command`.
Clean package source `2edba15`; all **578** source hashes and the ROM match.
ROM **4,915,200 bytes**, SHA-256
`fb9105bf81af1e290445f30bf56e3a942e3b60a88bbb3ecb5910d47aeaae1c27`.
The Finder launcher renders NGCAVE on first launch without reload. Normal ares
Quit menus unload the ROM and close the app. The guide covers held W/S, release,
remaining gaps/hitches and save compatibility. This verifies GUI launch/render/
shutdown; physical input/listening and owner completion remain open. Candidate
12 and older saves stay preserved. Full N5 stays open.

**Temple camera source passes its verification gates.** The opening fall,
glance release and drum bounce views preserve the observed automatic target.
All 102 tests, baseline/control/media/save gates, 26,529-state main and
21,922-state secret-loop ROM checks pass. Main AV: 31.258224 fps / 6,281,216 bytes,
with clean audio. All 529 main, 76 focused opening and 246 side images were
reviewed. Prior small gaps and a 61.177-ms draw hitch remain. See
[camera evidence](evidence/N5/temple-camera/RESULT.md).

### Earlier Temple evidence (preserved)

**Temple candidate 12 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261121-12/Launch Temple.command`.
Clean package source `988ffa1`; all **578** source hashes and the ROM match.
ROM **4,915,200 bytes**, SHA-256
`031f452769c3e89f415de0627849c9754bd29c4e6e55637f94bdab5fcf5247a8`.
The Finder launcher renders NGCAVE on first launch without reload; ares' normal
Quit menus unload the ROM and close the app. The private guide explains held
W/S (C-Up/C-Down), release, controls and remaining issues. This proves GUI
launch/render/shutdown, not physical input/listening or owner completion.
Candidate 11 and older saves remain preserved. Full N5 stays open.

**Temple's final look/sky source passes the core runtime gates.** C-Up/C-Down
now change the view; hidden cloud faces and ENTER's dropped sky link are fixed.
Source `0727258` passes all 102 host tests, seven baselines, render/memory checks,
and early/steady gates at 30.543079 / 31.255313 fps. Full Temple matches 26,529
states, completes all 13,483 frames at 31.258290 fps / 6,277,120 bytes, and has
clean audio counters. Controls/media and 2,529 older earned-save states pass;
the Pak bytes stay unchanged. Four AV and two glance images were inspected.
All 514 main images were reviewed; only ENTER's 1,650 former clear pixels
change. Moving-bar/full side-loop match 17,688 / 21,922 states; all 233 / 246
images were reviewed with zero exposed background. Source snapshots match.
Candidate 12 is packaged and GUI-checked; candidate 11 and older saves remain
preserved. Initial automatic pitch, small gaps, a 61.158-ms draw hitch, physical
controls/listening and owner acceptance stay open. See
[look/sky evidence](evidence/N5/look-and-backfaces/RESULT.md).

**Consecutive Temple visual check passes:** 1,150 actual frames across five
bounded fall/rope/transition windows are pixel-identical under black and magenta
backgrounds, with zero exposed background pixels. Both runs match 21,922 states.
All normal frames were inspected in consecutive sheets. This adds bounded
coverage; unscripted views, native appearance, physical input/listening, hitches
and owner acceptance remain open. See [capture evidence](evidence/N5/temple-temporal/RESULT.md).


**Current side-loop state:** ordinary host and original-game inputs now complete
SECROT → SECTOUP → UPWEGO → AC → TOJAMES → JAMES → SECROT. The wrapping-path
ROM matches 21,922 states and captures the full return. That investigation also
finds static child pearls missing their parent's BODY_ROTATION. The correction
matches eleven native pearl positions within 0.00002 units, passes 101 host tests,
and removes an erroneous 750-point JAMES pickup. The corrected ROM matches all
21,922 states, has 246 normal-background captures and clean audio. The earlier
zero-magenta count cannot establish side-loop surface coverage because that
run cleared to black. Main
Temple's 26,529 host states remain identical. Interaction/visual acceptance is
incomplete. Grouping the pose/animation code reduces measured instruction-cache
misses; production early/steady now pass at **31.244054 / 31.259683 fps**, with
101 host tests passing. Full main ROM also passes: 26,529 exact states, all
13,483 frames complete at 31.258239 fps / 6,277,120 bytes, with clean audio.
Baseline/render/memory/control/Pak checks and all 502 pixel-identical views now
pass. The paced side loop also passes: 21,922 exact states, 11,179 completed
frames at 31.258962 fps / 4,343,808 bytes and clean audio. Reproducible input
fixtures are in scripts/fixtures/temple_side_loop{,_n64}.py. Candidate 11 is
packaged from clean c63cbcb: all 577 source hashes and the ROM hash match. Its
Finder launcher renders CANNY/NGCAVE on first launch without reload and quits
normally. Physical controls/listening and continuous camera acceptance stay open. See [evidence](evidence/N5/temple-side-loop/RESULT.md).


**Earlier Temple candidate 11 (preserved).** Open
`build/n64/playtests/temple-polish-20261121-11/Launch Temple.command`.
ROM SHA-256 `00f72d0dfc0f7f71cd93a983e126eaade2e38caa79c29feadda129efb8877f02`,
4,915,200 bytes. Source c63cbcb; all 577 committed source hashes match.
The complete side loop and normal exit pass. Worst main draw is 57.884 ms;
physical controls, listening, continuous camera/transition checks and owner
acceptance remain open. Candidate 10 and older profiles/saves are preserved.
Full N5 stays open; later campaign expansion remains deferred. See
[playtest](N64_TEMPLE_PLAYTEST.md) and [evidence](evidence/N5/temple-side-loop/RESULT.md).

### Earlier Temple candidates (preserved)

**Temple candidate 10 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261120-10/Launch Temple.command`.
Clean source `85efb40`; all 574 package source hashes match committed source.
Full source checks pass: 101 host tests, seven baselines, rendering/memory/live/
control/media and older earned Pak; 26,529 exact states, 502 pixel-identical views,
31.258242 completed fps / 6,281,216 bytes and zero audio errors. Early/steady:
30.496423 / 31.260353 fps. Candidate 10 renders FUNNEL/NGCAVE on first launch
without reload and quits through the normal menu. First-entry draw worst
61.649 ms and local FLEX slowdown remain. Physical controls, listening, five
side-loop rooms and owner acceptance remain open. Candidate 9 and older saves
are preserved. Full N5 stays open; later campaign expansion remains deferred.
See [playtest](N64_TEMPLE_PLAYTEST.md) and
[evidence](evidence/N5/warm-payloads/RESULT.md).

**Temple candidate 9 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261120-9/Launch Temple.command`.
[PR #65](https://github.com/chrissotraidis/montezumasreturn/pull/65) merges the
particle-query optimization and capture-integrity fix. All 101 host tests,
baseline/render/live/control/save checks and older earned-Pak continuation pass;
26,529 exact states, 502 pixel-identical views, 30.639 completed fps / 5,941,248
bytes. FLEX improves to 27.048 fps; a 61.375-ms draw hitch remains. Candidate 9
renders FUNNEL/NGCAVE on first launch without reload and quits normally.
Physical controls, listening and owner acceptance remain open. Candidates 8/7/6
and their saves are preserved. Full N5 stays open; later-level expansion remains
deferred. See [playtest](N64_TEMPLE_PLAYTEST.md) and
[evidence](evidence/N5/empty-regions/RESULT.md).

**Temple candidate 8 is ready for owner playtesting.** Source `b7c9f13` in
[PR #64](https://github.com/chrissotraidis/montezumasreturn/pull/64) skips empty
particle slots while preserving behavior. All 97 host tests, seven baseline
ROMs, rendering/live/control/save gates and the older earned Pak continuation
pass. The normal route has 26,529 identical states and 502 pixel-identical
captures. Full AV: 30.661359 completed fps, 5,937,152 / 8,388,608 bytes, zero
audio clips/underruns. The FLEX test window improves 21.56 to 24.50 fps; a
61.213-ms draw hitch remains. Candidate 8 visibly renders NGCAVE after a GUI
reload and exits normally; physical controls/listening remain unverified.
Candidates 7/6 and saves are preserved. Owner acceptance and full N5 stay open.
See [playtest](N64_TEMPLE_PLAYTEST.md) and [evidence](evidence/N5/particle-span/RESULT.md).

Temple source optimization is verified (`7460016`, runner `c6c567d`): 101 host
tests, baselines/render/live/control/save checks and an older earned Pak pass.
Full AV: 26,529 exact states, 30.639048 completed fps, 5,941,248 bytes; all 502
views match candidate 8 with zero exposed background. FLEX improves to 27.0484
fps; the 61.375-ms hitch remains. Candidate 9 packaging is next; candidate 8
remains the handoff. See [evidence](evidence/N5/empty-regions/RESULT.md).


**M7 passed on macOS. The iPhone and iPad Simulator campaigns passed.
The game runs on a physical iPad Pro; iPhone hardware is the next check.**

## N64 ROM

Following [the N64 goal loop](N64_GOAL_LOOP.md). **N0–N4 pass in ares.
N5 completes the normal-start T2 component through its authored T2DOWN exit; a direct T2X factory/exit component also passes.**

**Final N4 audit:** [completion evidence](evidence/N4/completion/RESULT.md),
engine `3e40560` / final runner `f93c081`, 18 November 2026. Temple completes
with 12,700 points, native event order and 26,421 exact host/ROM states.
All 13,218 submitted frames complete at **30.2960 fps**, recorder-inclusive
footprint **5,650,432 bytes / 8 MiB**. Four actual AI/PNG windows, final SV05
Pak/fresh-process continuation, controls/restart, 44 tests, fourteen
deterministic bundles and seven baseline ROMs pass (N3 5/5; host 63/125).
Known AI/contact approximations, local hitches, the 37.731-ms legacy walk,
secondary failures/unavailability and untested physical hardware remain explicit.

The `t2` viewer loaded 47 rooms, 70 textures, 54 object models and 268
instances. It completed 24 frames in ares and retained eight framebuffer
captures from native FOYA and WORKS camera poses. The initial gameplay-factory
conversion restriction is resolved by the newer slice below. See the [resume plan](N64_RESUME.md#n5-initial-t2-viewer)
for the private results and conversion limits.

The [N5 level-selection slice](evidence/N5/level-selection/RESULT.md) selects
the archive's own LEV by default and preserves explicit alternate records.
Its rebuilt T2 viewer retains eight pixel-identical images. The
[coverage ledger](N64_N5_COVERAGE.md) tracks all 18 archives/28 level records,
including nine bonuses and parser gaps.

The [bounded-factory slice](evidence/N5/factory-pools/RESULT.md) produces all
fourteen T2X products and reaches its authored exit in ares: 3,223 exact portable
states, 18,541 lifecycle rows, six host save/restores, 22 framebuffer captures
and zero pool/audio rejections. Native constructor error is at most 0.000004;
later trajectories and score differ. Normal T2 progression, conveyors/radial
force, remaining actions/textures, UI and full-game gates remain open.

The [swimming opening](evidence/N5/swimming/RESULT.md) now passes from the
normal T2 start through both WORKS buttons: 2,371 portable states/swimming rows,
11,855 target rows, six host restores and eight captured frames. The pool rises
16 units and the HUD shows air. Native water interval differs by 0.320365 s;
fluid/contact fidelity remains open. The longer route stalls descending toward
BENDER. T2 snapshots exceed the preserved two-copy Pak limit, so T2 Pak support
also remains open.

The [submerged-passage slice](evidence/N5/submerged-passages/RESULT.md) adds
BENDER's distinct WATER_ZONE behavior. Normal T2 now reaches BEACH in ares:
3,704 matching portable states/swimming rows, all 428 BENDER rows submerged,
six host restores and eleven inspected captures. Native also stays submerged
in BENDER, but surface mode/position and air differ. The next longer-route
failure is entry to the BEACH shallows; full T2 and N5 remain open.

The [surface-buoyancy slice](evidence/N5/surface-buoyancy/RESULT.md) extracts
normal-water force parameters and passes three bounded native coast/jump
windows within 0.001 units. Normal T2 now reaches BALL through the dry beach
and moving platform in ares: 5,207 matching portable states/swimming rows,
six host restores and fourteen inspected captures. A fresh native route passes
the same room/score/life order. Later held-jump underwater re-entry still differs;
The [bumper slice](evidence/N5/bumpers/RESULT.md) now passes BALL/BOPPER to
LILINK: 6,123 exact portable states, four pad launches, eight matching bounce
cues, six host restores and an actual in-ROM restore, plus 21 inspected frames.
Four native bounce windows stay within 0.000080 units. Moving BOOJUMP gameplay
and bumper texture-animation triggers remain open. A longer host route passes
the hammers/crusher, then its SKEY check fails in ENDOR. A trace confirms collection at tick 7,351;
rotating-body telemetry is stale. Correct that and add inventory-conditioned
locks next. Complete T2 and full-game gates remain open.

The [inventory slice](evidence/N5/inventory/RESULT.md) corrects rotating pickup
feedback and adds named stock/entry conditions. Normal start through SKEY,
reverse BOPPER and return BEACH to the MZENTER lock passes in ares: 10,404 exact
portable states, 72,828 exact inventory rows, six host restores, an actual
earned-key ROM restore and 19 inspected captures. SKEY is consumed once and the
actual door rises. A fresh native route passes the same progression outcome.
Inventory icons remain open; inserted-key appearances are verified below. The longer host
route's next blocker is swimming upward from CROSS into WELL, near
(86.19, -6.97, 41.01); complete T2/full-game gates remain open.

The [WELL passage slice](evidence/N5/well-passage/RESULT.md) preserves static
`##NOCOLLIDE`/`##COLLIDE` face flags. Marked room geometry remains rendered;
ordinary contact is omitted, with the accepted drum launch adapter preserved.
Normal start through WELL/HDKEY1 and back to dry DUH passes 10,919 exact portable states, 76,433 exact
inventory rows and 22 inspected captures. Native also collects HDKEY1, with
explicit timing/treasure differences. Corrected Temple/Pak regression passes
26,321 exact writer states and a 2,321-row fresh-process continuation.

The passive WELL return still stalls at the surface. A private host experiment
jumps from the dry shelf, returns through DIVER/DUH and reaches BOOJUMP, then
misses its first rotating pad. The shelf-jump return now passes in native and ROM components; investigate
BOOJUMP moving pads next. T2.TSM surface mappings, inventory
UI/other fades and all full T2/full-game gates remain open.

The [mixed-model-face slice](evidence/N5/mixed-model-faces/RESULT.md) restores
SPIFLIP's 26 solid faces while retaining its two nonsolid decorative faces for
rendering. Normal start over the rotating pad to HDKEE passes in ares: 12,151
exact portable states, 3,288 matching path poses, six host restores and an
actual airborne pad-approach restore, plus 37 inspected captures. Native also
reaches HDKEE; portable has one extra 500-point pearl. T1/T2X exports retain all
fourteen binary bundles and save IDs exactly; 63 tests pass.

The [walker-support slice](evidence/N5/walker-support/RESULT.md) prevents the
HDKEE guard's unsupported pursuit into the pit. Its normal-start component
defeats the guard, raises HDKEY1 stock from one to two and returns through the
bars: 16,322 exact player states and matching guard rows, 114,254 exact inventory counts, an
actual mid-fight restore, six host restores and 38 inspected captures. Native
also defeats the guard on the upper floor; fight paths and damage differ.
Temple again passes 26,321 exact states, native event order and regeneration;
64 tests pass. Navigation remains an approximation, not full Land AI 2.6.

The [wrapped-bumper slice](evidence/N5/wrapped-bumpers/RESULT.md) resolves
legacy OBJATTRIBS roots, restoring both FUNNEL return bumpers and Temple's
twelve authored drums. New drum skins remain rendered and nonsolid; the
texture bounce adapter is retained for older converted assets only. T2 now
reaches MCEAST through an actual post-impact restore: 16,557 exact player
states, 115,899 inventory counts, 87,621 bumper rows/nine cues and 57 inspected
captures. Native also reaches MCEAST, with different timing/score/damage.

Temple's changed assets pass 26,529 exact writer states, native event order,
regeneration and a 13,852-byte earned Pak save; a fresh process continues
2,529 exact states. Baseline and synthetic controls/media pass; 66 tests pass.
T1/T2 save IDs change deliberately. T2X's fourteen bundles remain identical.
The final kernel passes 30.3627056 completed fps / 5,629,952-byte footprint
in the full Temple AV pipeline; all four AV windows were inspected.

The [maze/ring slice](evidence/N5/maze-ring/RESULT.md) observes skull phases
before the narrow MZRIGHT crossings and reaches both hidden-key locks and
the brass ring through normal inputs. The ROM passes 19,278 exact player/
swimming states, 134,946 inventory counts and 6,156 target rows, with an actual
17,668-byte restore inside the first consuming lock. Both keys are spent once;
RING is collected, health stays 0.0808 through the maze, and all 61 captures
are inspected. Native reaches the same outcome; score, timing and damage differ.

The [swimming orientation/air/water-wheel slice](evidence/N5/swim-orientation/RESULT.md)
supersedes that TANK blocker. SW03 separates body/camera pitch, limits water
effects to the player's room, charges oxygen once per tick, refills immediately
and applies gradual drowning damage. Three bounded native windows pass with
exact health and position errors below 0.000075. The normal-start cartridge
component passes **25,913 player/angular/vitals states**, **181,391 inventory
counts**, both pad landings, WATKEY consumption, TANK recovery and wheel opening.
Two 17,666-byte in-ROM restores cover different body/camera angles and zero air;
all 91 captures and audio pass. T2's save ID is now `a5d6f6b7`; T1 and T2X stay
unchanged. T2 Controller Pak capacity remains open.

Final-kernel Temple AV passes **30.3650486 completed fps / 5,638,144-byte
footprint**, 26,529 exact states and native event order. A fresh final-kernel
Pak reader passes 2,529 exact continuation states and preserves the existing
13,852-byte checkpoint/Pak image. Baseline/media proofs and 66 tests pass;
their exact reuse scope is recorded in the slice evidence.

The [earned body-appearance slice](evidence/N5/body-appearance/RESULT.md) now
supports both observed T2 BODY_FADEAWAY profiles through existing ENABLE
state. Normal start passes **26,624 exact player states**, **159,744 target
rows**, **186,368 inventory counts**, both actual 17,672-byte activation ROM
restores, all 45 inspected captures and audio. SKINKEY enables with SKEY
consumption at 18,063; BULLRING enables with RING consumption at 26,598 and the
boss checkpoint sets. Positive/delayed/unobserved fades remain unhandled.
T2 save ID is now **`672c3cfd`**; only two action bytes and the save ID change.
Fresh Temple/T2X bundles are identical, so the accepted Temple AV/Pak/media
proofs above are reused; **68 tests pass**.

The [bound bull-ring rope slice](evidence/N5/bull-rope/RESULT.md) now passes
normal start through capture, attached save/reset/load, release and the bull
door to SLIDE: **27,105 exact player/attachment states**, **162,630 target
rows**, **189,735 inventory counts** and 66 verified captures/audio. Two bounded
native C windows measure horizontal dynamics; other rope fidelity remains
explicit. AC06 binds rope events/parent frames. Current IDs: T2 **`eac5ae5d`**,
T1 **`ddb9f046`**, T2X unchanged. Final Temple AV passes **30.3648432 completed
fps / 5,642,240-byte footprint** and all 26,529 states. Earned Pak writer/reboot
and a fresh final reader pass; controls/media, baseline and 71 tests pass at
the exact scope recorded in the evidence. T2 Pak capacity remains open.

The [CONVOY slice](evidence/N5/conveyors/RESULT.md) now passes normal start,
boarding, ride, actual moving reset/load and exit into SWITCHD in ares:
**31,057 exact states**, **14,820 platform rows**, **118 verified captures**
and clean audio. Native/C comparison passes **13,776 poses** within 0.000023
units and 0.000007639 matrix error. T2 ID becomes **`78d03c25`**; T1/T2X
assets and SV05 stay unchanged. An earned restore also fixes stale placement
of inactive children under an awake moving parent. **74 tests, current Temple
AV (30.3508619 completed fps / 5,646,336 bytes), fresh 2,529-state Pak reader
and all seven baseline ROMs/N3 5/5 pass.**
The [normal T2 completion slice](evidence/N5/t2-completion/RESULT.md) now
passes **34,052 exact states**, **18,924 lifecycle rows**, fourteen factory
products, actual mixed living/dead boss restore and the authored T2DOWN exit.
All **162 captures** are verified. Elapsed-time rendering fixes the variable-dt
tape's every-other-tick limit: full T2 completes **24,002 submitted frames** at
**30.5443354 fps / 5,531,648 bytes**. Current Temple completes all **13,483
frames** at **30.5160289 fps / 5,666,816 bytes**, with native event order and
26,529 exact states. Four AV windows per level are inspected; audio is clean.
**79 tests**, controller/Pak/media fixtures, the T2 live menu/restart path and
scoped earned-Pak/baseline reuse pass. The final paused-label-only fix is
covered by the live smoke test; exact AV reuse scope is in the evidence.

Fresh native T2 also reaches its authored exit; its explicit terminal observer
preserves the distinction from a controller STOP. Native combat paths, score,
collected factory treasure, health and timing still differ from the portable
run. The [compact earned-Pak slice](evidence/N5/sparse-pak/RESULT.md) now
saves T2 in **11,706 bytes**, preserving the 14,336-byte two-copy cap and old
Temple records. Actual two-generation writer/reset/load, fresh generation-2
reader and corrupt-newest generation-1 fallback pass: **34,052 / 7,205 /
7,205 exact states**, unchanged reader Pak images and an unrelated note.
Save-inclusive full T2 completes all **24,002 frames at 30.4281368 fps /
5,634,048 bytes**; synchronous save pause/local hitches remain explicit.
**80 tests**, current legacy Temple reader and controller/media checks pass.
Next: FUNNEL radial force and native fidelity. Other conveyor profiles,
inventory UI/other fades, texture triggers, moving bumper
activation, surfaces, broader native fidelity and full N5 gates remain open.

The slice history below retains its original measurements; the final audit
above supersedes earlier pending-integration notes.

- **Works in ares 148:** the full Temple controller replay reaches SEEYA
  state 4 with 12,700 points and two hats after one death. All 26,421 state rows match the host at the
  recorded precision, and all 28 room transitions, 14 score changes and
  four kills match native order. Actors, pickups, portals, ropes, switches,
  moving bodies, checkpoints and completion events run in the ROM.
  [Contact damage and regeneration](evidence/N4/damage-respawn/RESULT.md)
  pass native spawn, health, inventory and enemy-damage preservation checks.
- **Proof commands:** after activating the private Python environment and
  Xcode SDK in [the resume plan](N64_RESUME.md), run
  `bash scripts/n64/check.sh <fresh-label>` for the baseline and
  `bash scripts/n64/temple.sh <fresh-label>` for the complete controller run.
  Baseline N3 routes remain 5/5 and host segments 63/125. Inputs, ROMs,
  captures and logs stay ignored under `build/n64/`.
- **Animation:** [original KIP key playback](evidence/N4/kip-playback/RESULT.md)
  works for 68 clips and 18 instances. The latest sampler passes 5,340 pose checks;
  George is upright and Gog is posed. The full route still matches all
  host state rows and native event ordering, using about 3.12 MB heap.
  [Nested controller programs](evidence/N4/animation-programs/RESULT.md)
  now supply selected rates, frozen poses, timed defaults and repeats;
  exact original AI transition/phase matching is still unproven.
- **HUD and controller loop:** [HUD, pause/resume and complete restart](evidence/N4/hud-liveplay/RESULT.md)
  pass. After resetting a 6,700-point boss-checkpoint run, the whole replay
  still matches all 25,785 host state rows. `n4_play` is the interactive ROM;
  synthetic pad samples prove its mapping/menu path and ~31 fps pacing.
  Physical controller input remains unverified; the synchronized music
  probe below verifies wall-clock pacing.
- **Music:** [room XMIDI streaming and loop captures](evidence/N4/room-music/RESULT.md)
  pass, including exact full-route state parity, native events and all
  thirteen music requests. The corrected mixer-event loop path has no
  saturation or starvation. Opening/loop PCM comparisons pass; synchronized
  live play reports ~31 fps and advances with wall time. Temple's music is
  1.56 MB; the disc-wide music audit is 19.35 MB of its 20 MB allocation.
  Baseline and fifteen tests pass. See [N64_AUDIO](N64_AUDIO.md).
- **Effects:** [script-bound WAV64 playback](evidence/N4/sound-effects/RESULT.md)
  passes isolated PCM/pitch/MIDI captures and all fifteen portable pickup
  bindings. The final full replay preserves all 25,785 rows and native event
  order, with 937 cues, no clipping and no audio starvation. Separating codec
  channel classes fixes an assertion after Gog. The whole-disc PCM audit is
  12.85 MB of a revised 14 MB allocation. The profiling slice below measures
  and reduces the effects overhead; local frame spikes remain.
- **Controller Pak:** [complete progress snapshots](evidence/N4/controller-pak/RESULT.md)
  pass real filesystem save/reset/load at the earned boss checkpoint and
  process-reboot continuation. All 25,785 full-run rows and 1,785 reboot
  suffix rows match. Two versioned/checksummed notes preserve the older
  generation. Menu, missing/full media, CRC fallback, rotation and another
  note's preservation pass. The final I/O audio path has no starvation.
- **Profiling and paired audiovisual windows:** [full synchronized replay](evidence/N4/profiling-av/RESULT.md)
  passes all state/native/audio checks at a measured 30.7578 fps average.
  Retained opening/enemy/Gog/exit images and actual AI windows confirm the
  HUD, music and effects. Indexed pickup-sound bindings reduce the effects
  step from 2.372 to 0.672 ms/tick. The conservative memory bound is
  6,559,744 of 8,388,608 bytes, including the proof recorder. RSP activity
  is sampled; RDP completion is a pipeline bound because ares's busy-cycle
  register is unsupported. Local hitches and a 7.938-second sampled deadline
  backlog remain visible; the full-run average does not prove every room
  sustains 30 fps. Twenty-two host tests and the fresh seven-ROM baseline
  pass, with eleven deterministic bundles, N3 5/5 and host 63/125.
  See [N64_PROFILING](N64_PROFILING.md).
- **Named objects and treasure total:** [native initial census and full replay](evidence/N4/named-objects/RESULT.md)
  pass after accepting named RAT object blocks. The golden DRUM pearl was
  skipped by the anonymous-only parser. All 34 rooms now match native counts:
  429 non-player objects, seven initial enemies and 84 treasures. The 99-pickup
  ROM still matches all 25,785 prior/host rows and native event order, and its
  HUD shows 84. Twenty-three tests and the fresh seven-ROM baseline pass.
- **Initial non-enemy controllers:** [torchbearer retreat and full regression](evidence/N4/torch-controllers/RESULT.md)
  pass. IS_ENEMY is a statistics flag: native has nine controllers, including
  two scared torchbearers, despite seven enemies. All nine now run; IDs retain
  sixteen bytes. A strict authored-index rule binds the renamed weapon part,
  leaving zero unmatched KIP tracks. The retreat probe matches all 1,251
  host/ROM rows; native navigation paths differ. The complete route preserves
  all 25,785 prior/host rows and native event order. Twenty-six tests and the
  fresh seven-ROM baseline pass, with N3 5/5 and host 63/125.
  The later slices below implement the attachment and health damage;
  the later factory slice below implements replacements.
- **Shared object/joint poses:** [native body-frame audit and complete replay](evidence/N4/attachment-poses/RESULT.md)
  pass. Actor roots, model geometry and joint-attached children share portable
  transforms; authored BODY_ROTATION/OFFSET now place geometry and triangle
  contacts correctly. Both initial native flame frames match within 0.0000034
  units. All 21 sampled attachment matrices and 1,251 short-run rows match
  host/ROM; all 25,785 full/prior rows and native order still pass. Seven
  host save/reset/load checkpoints preserve derived transforms exactly.
  Visibility-aware updates freeze unseen controllers' pose work. Twenty-seven
  tests and the fresh seven-ROM baseline pass (N3 5/5, host 63/125).
  The following slice implements health damage; recursive removal and factory
  production are covered by the later slice below. Repeat final AV/Pak evidence with integrated assets.
- **Moving fire and close-range defense:** [native rate audit and actual contact](evidence/N4/fire-damage/RESULT.md)
  pass. The authored oriented box applies 0.15 health/second through the ten
  player substeps; the native trace's 44 fire-loss ticks agree within one
  substep. A separate native 0.1 hit corrects the earlier blanket restriction
  on scared-controller attacks. The ares contact probe matches all 954 host
  rows and 60 damaging substeps (0.0144 health); the full 25,785-row route and
  native order remain unchanged. Twenty-eight tests and the seven-ROM baseline
  pass (N3 5/5, host 63/125); the short N4 walk's 45.122 ms outlier remains.
- **Death lifetimes and gameplay factories:** [guard replacement, physical gem and complete replay](evidence/N4/factory-lifecycle/RESULT.md)
  pass. Authored die times precede recursive child removal and queued spawning.
  Both guard trees are validated for slot reuse; the secret guard creates a
  physical gem at its final location. The key-only ares probes match all
  1,862/15,524 rows and 132/522 lifecycle records; collection adds 1,000 points
  and one treasure after the 1,500-point guard reward. The complete 25,885-row
  replay matches the host and native event order, reaching SEEYA at 12,700.
  Version-2 host snapshots preserve generation/death clocks and derived frames
  in 12,420–12,432 bytes. Thirty tests, twelve deterministic bundles and all
  seven baseline ROMs pass (N3 5/5, host 63/125), as do fire and attachment
  regressions. Actual birth/finish PNGs were inspected; audio has no clipping
  or starvation. The opening recording regenerates byte-identically from the
  prior source revision. Real version-2 Pak/reboot and final AV/profile remain
  unproven; diagnostic full-run hitches remain explicit.
- **Feathers and constructor correction:** [finite F2 bursts](evidence/N4/feather-factories/RESULT.md)
  now run through PREDEATH in ares. The committed proof matches 5,001 gameplay
  rows and 19,878 particle records exactly: 39 births, 39 expirations, peak 22,
  zero rejections. Native constructors correct the earlier vector inference:
  the gem starts with zero velocity, and OBJSTR's fourth vector is spin.
  Cached penetration forces reproduce its initial rise. First-body-part child
  frames match both native eagle emitter positions exactly. The full route
  still matches all 25,885 rows and native event order at 12,700 points.
  Version-3 host snapshots preserve orientation/contact caches and emitter
  clocks/RNG at eight checkpoints, including both bursts; active feathers are
  transient on load. Thirty-one tests and thirteen deterministic bundles pass.
  Native initial flight/contact checks pass with later contact differences
  explicit. Skipping empty-pool scans reduces full-run diagnostic logic from
  17.898 to 10.376 ms; local spikes remain. Guard/gem, fire and attachment
  regressions pass, and all seven baseline ROM hashes are unchanged. Actual
  final-version Pak/reboot and integrated AV remain pending.
- **Factory sound timing and respawn caches:** [native countdown audit and
  portable replay](evidence/N4/factory-sounds/RESULT.md) pass. All 22 native
  period/chance recipes match; 31,286 observed countdown changes and 34 wraps
  show fixed periods. The complete ares route retains all 25,885 rows and
  native event order. All 32 portable attempts and three audible products
  match an independent schedule check. Guard reuse closes two old voices,
  resets two object caches and one animation cursor; distant loops retry on
  approach. The gem's new identity resets its pickup cache. The full run plays
  941 cues with zero clipping, starvation or rejected requests. Logic averages
  10.397 ms with local spikes retained. Thirty-two tests and the isolated
  jump waveform regression pass. Thirteen repeatable bundles and all seven
  baseline ROMs pass (N3 5/5, host 63/125); the short walk's 41.282-ms outlier
  remains explicit. Original global RNG/PCM identity is not claimed.
- **Per-part death depth:** [native callbacks and actual draw matrices](evidence/N4/body-depth/RESULT.md)
  pass. Model-derived initial thresholds and the native pulse scale geometry
  about each joint without changing attachments or physical frames. Native
  scale error is at most 0.00000012; all nine initial thresholds match. The
  complete 25,885-row ares run preserves native order and 12,700 points; 162
  sampled draw matrices match exactly and all six death images plus finish
  are present. Thirteen host checkpoints restore joints/draw matrices exactly.
  Thirty-two tests, feather/fire/attachment regressions and seven baseline
  ROMs pass. Local performance spikes and final-version Pak/AV gates remain.
- **Native animation curves and transitions:** [original local-joint audit](evidence/N4/native-animation/RESULT.md)
  catches and corrects the earlier shortest-arc assumption for authored KIP
  controls. All 69,435 sampled native joints, including 0.3-second clip blends,
  agree within 0.0000012 across 35 clips. The complete ares route preserves
  25,885 exact rows, native order and 12,700 points; all 162 sampled draw
  matrices match exactly. Fifteen host checkpoints preserve source clip/frame
  and blend elapsed through version-4 saves. Thirty-three tests and all seven
  baseline ROMs pass (N3 5/5, host 63/125); the short walk retains a 45.995-ms
  outlier. Actual
  final-version Pak/reboot and integrated AV remain pending; original AI role
  choices and strike contacts remain approximate.
- **Directional strikes and recovery:** [native strengths/phases and real combat records](evidence/N4/strike-response/RESULT.md)
  replace flat 0.8 damage. All 45 native pending-strength updates agree within
  0.00000006; 42 health applications establish immediate walking and authored
  frame-10/20-fps eagle damage. The complete ares route preserves 26,421 exact
  rows/native order at 12,700, two hats and eight treasures. All 76 combat
  records match; twelve SV05 host checkpoints restore joints/draw matrices
  exactly. Thirty-five tests, fourteen deterministic bundles, guard/gem,
  feather/fire/attachment and seven baseline ROMs pass (N3 5/5, host 63/125).
  The short walk retains a 45.958-ms outlier. Contact/impulse proxies and AI
  choices remain approximate; actual final SV05 Pak/AV gates remain open.
- **Room/direct-neighbour residency:** [bounded payloads and production timing](evidence/N4/room-residency/RESULT.md)
  pass on engine `7e228b4`: 26,421 exact rows, all 76 combat records/162 draw
  matrices and twenty pixel-identical images. All 13,218 submitted frames
  complete at **30.1540 fps**, with a conservative recorder-inclusive
  **5,634,048-byte** footprint and four actual AI/PNG windows. Raw geometry,
  curves and sprites follow the current/direct-neighbour set; temporary reads
  are pruned after the frame. Ordered collision lists preserve the primitive
  and contact order. Forty-three tests, fourteen bundles and seven baseline
  ROMs pass (N3 5/5, host 63/125); guard/gem, feathers, fire and attachments
  pass. Twelve 13,462-byte SV05 host checkpoints restore all frames exactly.
  The 69.671-ms draw spike, 12.8043-s sampled backlog and 37.728-ms legacy
  short-walk average remain explicit. Use `n4_av_pipeline` for the production
  proof; serialized failed methods remain recorded separately.
- **Undefined DEATH-role retention:** [eagle correction](evidence/N4/undefined-death/RESULT.md)
  passes on `3e40560`: native remaining-lifetime clock within 0.000001 frame,
  complete exact replay/combat, 390 actual draw matrices and twelve death views.
  Forty-four tests and fifteen SV05 host restores pass. The final fidelity
  review retains explicit AI navigation/role and Max contact/recoil approximations.
- **Final SV05 Pak/controls:** [actual media and fresh-process continuation](evidence/N4/final-pak-controls/RESULT.md)
  pass: 13,468-byte earned checkpoint, 26,421 exact writer states and 2,421
  exact reboot states; read-only Pak remains identical. Final-asset pad/menu,
  missing/full/corrupt-save/unrelated-note fixtures pass; physical input separate.
- **Secondary checks:** [final results](evidence/N4/secondary-final/RESULT.md)
  retain ParaLLEl CPU/backend failures, Mupen's no retained frame, and no
  established official macOS simple64 build. Compatibility is not passed.
- **Final integrated AV/baseline:** [completion audit](evidence/N4/completion/RESULT.md)
  passes all N4 gates in ares. Secondary compatibility remains failed/unavailable,
  with physical input/hardware separate. The next gameplay milestone is N5,
  requiring Chris's new go-ahead.
- **Set up on MacBook Air M2 (Mac14,2), 2026-11-17:** both handoff checksums,
  extraction, native doctor/build and Temple controls/restart/timing/shutdown
  passed. The pinned N64 toolchain and ares baseline matched the first Mac.
  [PR #17](https://github.com/chrissotraidis/montezumasreturn/pull/17) records
  setup; [PR #18](https://github.com/chrissotraidis/montezumasreturn/pull/18)
  closes the nested-pickup score gap. Continue from [N64_RESUME](N64_RESUME.md).

The [iPad feedback update](evidence/M13/ipad-feedback/RESULT.md) makes the
right stick and touch Look stick keep the view where you leave it, lets the
controller's left stick drive the original menu cursor, stops taps between
menu items from choosing one, shows KEYS only at the name prompt, hands the
screen between touch and controller, replaces the compact readout with the
original HUD panels, adds a ✓ Saved notice, and draws enlarged pixels with a
sharp-pixel filter. 800 × 600 is now the default on Mac and iPad.

The [detail and menu update](evidence/M13/detail-and-menus/RESULT.md) offers
the original renderer's 640×480 (now the default) and 800×600 modes beside
320×200, extends Balanced framing to them, and adds the app icon, a native
Mac three-dot menu and Game menu, and a Mac app that asks for the ISO and
mounts it itself. `padmint.json` builds the iPhone and iPad IPA or the Mac
app from the player's disc.

The [mobile display refinement](evidence/M10/balanced-mobile-view/RESULT.md)
makes Balanced the default in 320×200 gameplay, with less cropping on
wide phones and a compact readout of the original game state. Full Width
and Original Frame are available from the ellipsis. Start beneath it
opens the original Pause menu.
The [iPad touch layout](evidence/M10/ipad-thumb-layout/RESULT.md) puts Look
under the right thumb and keeps the middle of the scene clear.

The [GalaxyPad input update](evidence/M10/galaxypad-controls/RESULT.md)
adds the GalaxyPad face cluster, D-pad, flat sticks, and three-dot menu
to iPhone and iPad, with Xbox-style shoulder shortcuts and WASD and mouse
controls across the Apple hosts. The yellow stick looks in Montezuma.
The final checks covered both orientations on a compact iPhone Simulator
and closing and reopening the name keypad on a fresh iPad Simulator.
Existing evidence below records the earlier layouts and test builds.

The U.S. V1.29W port runs the original engine with no runtime translator.
It checks the supplied ISO, plays the two opening movies, renders the
original menus and Temple gameplay, and supports original input and audio.
A real-time controls run verified turning, movement, jumping, restart to the
Temple spawn, and guest shutdown. All nine main levels and nine bonus levels
render in independent startup probes. All six retail recordings run through
their recorded ticks; all 39 Smacker clips decode. A clean checkout rebuilt
the native app from the pinned disc.

- Launch: `scripts/run_native.py`. Build: `scripts/build_native.sh`.
- Controls regression: `scripts/verify_temple.py build/native/temple-check`.
- The [current clean Mac check](evidence/M6/current-clean-mac/RESULT.md)
  rebuilt the shared translation and verified original Temple controls,
  restart, shutdown, and byte-identical save creation and reload.
- Evidence: [Temple controls](evidence/M6/native-temple/RESULT.md) and
  [live timing](evidence/M6/live-timing/RESULT.md). The
  [earned campaign chain](evidence/M7/campaign-chain/RESULT.md) includes
  all nine original finishes, exact save handoffs through the original
  map, and all 1,530 frames of the original finale. The nine runs contain
  313,548 original gameplay ticks through their finish triggers.
- iOS: `scripts/build_ios.sh --simulator` builds the same
  [ahead-of-time core](PORT_ARCHITECTURE.md) for the simulator SDK. The
  [iPhone simulator run](evidence/M8/ios-simulator/RESULT.md) imported the
  original ISO through Files, played the opening movies, entered Temple
  from the original map, and verified movement, look, jump, and pause by touch.
  Touch naming created the original `MAX` profile. The
  [retail level-entry checks](evidence/M11/ios-simulator-levels/RESULT.md)
  passed all nine main and nine bonus stages in the normal iPhone and iPad
  simulator apps.
  Background and resume passed during live Temple play on both the
  iPhone and [iPad simulator](evidence/M8/ios-simulator/IPAD_TEMPLE.md).
  [System interruptions](evidence/M10/ios-system-overlay/RESULT.md) now hold
  the original guest clock through Control Center and an overlapping Home
  Screen interruption, then return control to the same game process. The
  window renderer stops taking frames while inactive and resumes without
  the previous drawable fault on iPhone Simulator.
  The [iPad landscape controls](evidence/M9/ipad-landscape-hud/RESULT.md)
  clear the original HUD and pause menu on 11-inch and 13-inch simulators.
  [iPhone orientation](evidence/M10/ios-orientation/RESULT.md) passed
  portrait, landscape, and return to portrait with working touch in one run.
  The [landscape buttons](evidence/M10/ios-landscape-hud/RESULT.md) now leave
  the original score, treasure count, and meters visible during play and pause.
  The [compact iPhone test](evidence/M10/ios-compact-phone/RESULT.md) verified
  live movement, jump, and pause in both orientations on iPhone SE Simulator.
  The [two-finger test](evidence/M10/ios-running-jump/RESULT.md) verified a
  running jump and independent finger releases on iPhone and iPad Simulator.
  The [Temple slab crossing](evidence/M10/ios-rocking-slab/RESULT.md) verified
  that touch can board and dismount an original moving platform on iPhone
  Simulator, with Max carried by the slab while the controls were released.
  The [Temple bonus check](evidence/M11/ios-temple-bonus/RESULT.md) reached the
  original countdown results from a disposable unlocked save on iPhone and
  iPad Simulator. It verified both touch choices on the original restart
  prompt on iPhone and returning to the map in landscape on iPad.
  The [Dragonfly swim check](evidence/M10/ios-dragonfly-touch/RESULT.md)
  verified touch aiming, propulsion, and a full air refill in the original
  pool. The three-dot menu's Control Guide explains the swim inputs.
  The [Gog combat check](evidence/M10/ios-gog-touch/RESULT.md) used touch
  to open his gate, line up a jump kick, and damage the original boss.
  The [Nightpad-style menu and controls](evidence/M10/nightpad-menu/RESULT.md)
  add a native three-dot menu, grouped settings, and refreshed touch
  controls. The Simulator checks cover native Files import on iPhone
  and the menu's pause, visibility setting, and running jump on iPad.
  [Edit Layout](evidence/M10/ios-layout-editor/RESULT.md) now holds the original
  game until Done. A moved and saved Jump button worked in live Temple after
  a Home Screen round trip.
  The [temple launcher and disc flow](evidence/M10/temple-launcher/RESULT.md)
  show verification and repair and preserve the installed disc and saves
  when a replacement is rejected. The [current launcher](evidence/M11/current-clean-repro/RESULT.md)
  offers one-tap import for a named ISO already in the app’s Files folder.
  The [touch-only first-player flow](evidence/M10/ios-auto-name-entry/RESULT.md)
  opens the keypad at the original name prompt, creates the original save,
  and restores the movement controls for the map and Temple.
  The [themed keypad check](evidence/M10/ios-themed-keypad/RESULT.md)
  covers the larger amber keys in both iPhone orientations and a full
  touch-only first start on iPad.
  The [campaign menu touch check](evidence/M10/ios-campaign-menu-touch/RESULT.md)
  verifies both original Back arrows, direct level selection, and the return
  of the gameplay controls in Temple.
  The [original main and pause menus](evidence/M10/ios-original-menu-touch/RESULT.md)
  accept direct taps in the original Options, Controls, and player screens.
  Resume returns to the same Temple session with Move working on iPhone
  and [iPad Simulator](evidence/M11/ipad-current-app/RESULT.md).
  The [large-text launcher check](evidence/M10/launcher-large-text/RESULT.md)
  verifies primary actions and the three-dot menu on a compact iPhone.
  The detected ISO, import button and Browse also fit at maximum text size.
  The [lower landscape layout](evidence/M10/ios-landscape-lower-hud/RESULT.md)
  also clears the life icons and full pause menu on iPhone SE and 17 Pro.
- The [iPhone](evidence/M11/ios-simulator-campaign/RESULT.md) and
  [iPad Simulator campaigns](evidence/M11/ipad-simulator-campaign/RESULT.md)
  finished all nine original stages and the entire finale. The private
  verifier matched all 313,548 macOS gameplay ticks and all nine save files.
  Both archived runs passed the stricter verifier. The fresh translation
  reruns also finished all nine stages and the finale on both Simulators.
- The iOS host now stages live retail save writes before replacing them.
  [Simulator save checks](evidence/M9/ios-save-durability/RESULT.md) preserved
  the previous save through a forced process kill and matched the original
  Temple-to-Cat Caves save handoff.
- The iOS host now frees idle rendering storage on a
  [UIKit memory warning](evidence/M9/ios-memory-warning/RESULT.md). On the
  iPhone Simulator, the same Temple process continued rendering and accepted
  touch movement after the warning.
- The [controller test](evidence/M9/ios-controller/RESULT.md) verified
  stick movement, turning, jumping, and release on disconnect in the
  installed iPhone and iPad Simulator app using SDL's virtual controller.
  On the current iPhone build, Always Show also let touch Move work with
  the controller still connected.
- The [live audio test](evidence/M9/ios-live-audio/RESULT.md) matched the
  Temple intro soundtrack to the original disc on both simulators. The
  game also played music and effects during Temple with no audio underruns.
- The [sustained replay test](evidence/M11/ios-sustained-replay/RESULT.md)
  ran the original five-minute Aztec Circus recording in both normal apps.
  All 9,486 game ticks matched, with no audio underruns or presenter faults.
- The [crash test](evidence/M9/ios-crash-diagnostics/RESULT.md) kept the guest
  register dump and produced native Apple reports for an abort and a
  memory fault. Both resolved to source lines with the archived build symbols.
- The [disc isolation test](evidence/M9/ios-disc-isolation/RESULT.md) confirmed
  the original game writes to its private profile even with mods disabled.
  The iPad Simulator's 154 imported files were unchanged after Temple ran.
- The [disc repair test](evidence/M11/ios-disc-repair/RESULT.md) restored a
  missing Aztec Circus archive through the iPad launcher and entered the
  original level. All 154 files matched and the saves were unchanged.
- The [save transfer test](evidence/M11/ios-save-transfer/RESULT.md) exported
  a retail save through Files, restored it after reinstall, and resumed
  the original Temple Boss Start with the saved score, treasure, and time.
- The [clean mobile rebuild](evidence/M11/ios-clean-install/RESULT.md) recreated
  both ARM64 packages from the supplied ISO, then imported it through Files
  and entered Temple from the original map on a fresh iPhone Simulator.
  The [current clean rebuild](evidence/M11/current-clean-repro/RESULT.md)
  found and fixed stale translated code in incremental builds, then verified
  a first launch and original Temple movement from the freshly generated app.
- The [runtime symbol map check](evidence/M11/guest-symbol-map/RESULT.md)
  verifies that private builds include the metadata generated with the game.
  iOS uses it to initialize diagnostics and limits executable extensions to
  plugins compiled into the app.
- `scripts/build_ios.sh --unsigned-device` builds the physical-device
  SDK target. The [Xcode device build](evidence/M8/xcode-device-build/RESULT.md)
  also builds the Release project used for signed installs, with signing off.
  The [device capture workflow](evidence/M8/device-probe/RESULT.md) records
  the installed executable's UUID and verifies renderer completions during
  the same live Temple and Move intervals. The capture passed on Simulator
  and rejects Simulator results when checking physical-device evidence.
  The Mac reports no devices in `xcrun devicectl list devices` and no valid
  code-signing identities in `security find-identity -v -p codesigning`.
  Resume with a connected device and Apple Development signing. Run
  `RECOMP_IOS_TEAM="$TEAM_ID" ./scripts/build_ios.sh --device`, then use the
  [device instructions](../port/ios/README.md) to install and capture Temple.
- The [local provenance audit](evidence/M12/local-provenance/RESULT.md)
  checks tracked history against the audited disc and verifies bundled
  mobile support files. The [release review](LEGAL_AND_RELEASE.md) records
  the build dependencies and the remaining publication questions.

## N64 branch history merged on December 2, 2026

These notes were written on codex/n64-temple-slide before it merged into main. Newer results above take precedence.

The stock M64Plus FZ 3.0.335 Android app now plays the campaign from the separate emulator-only FZ cartridge. On virtual Android 15 it reached the title, started Temple, moved Max by touch, saved to the Controller Pak, exited, and reloaded the same note at the same position. It needs a copy of FZ's Software-Renderer profile with the cached interpreter and threading off. The delivered RetroArch ROM still fails in FZ. Physical phone, Kishi and console tests are pending. [FZ acceptance and causes](evidence/N64_DEMO/android-mupen/RESULT.md#stock-m64plus-fz-new-game-temple-control-save-exit-and-reload)

The uninterrupted perfect-Temple replay in ares cleared all nine stages, played all 1,530 ending pictures and returned to the final map. All 1,763 scheduled checkpoints matched across 437,467 controller inputs. The corrected ending subsequently drained its audio queue in a continuous virtual Android run. [Android ending and audio results](evidence/N5/ending/RESULT.md#uninterrupted-virtual-android-new-game-through-the-ordered-ending) [Complete replay](evidence/N5/live-campaign-chain/RESULT.md#perfect-temple-through-the-ending-and-final-map)

The directional velocity field now preserves full health on the normal Temple opening in the portable host. All 69 sampled field responses matched the native Mac. The corrected host completed Temple with 84/84 treasures and Cat Caves with 74/88. The Android standalone cartridge saved and restored full health in the cave. The assembled Android cartridge reached the cave and reopened an older campaign save. The updated desktop perfect-Temple and full-campaign replays are queued. [Android slide and save checks](evidence/N64_DEMO/android-mupen/RESULT.md#playing-the-corrected-slide-and-restoring-the-previous-android-campaign) [Temple slide and campaign checks](evidence/N64_DEMO/temple-interface/RESULT.md#directional-field-on-the-temple-slide)

The ares hard-landing campaign replay cleared all nine regular stages from New Game, played the ending and returned to the ninth map slot. [Campaign results](evidence/N5/live-campaign-chain/RESULT.md#uninterrupted-hard-landing-route-through-the-ending)

The Android Temple cartridge now animates the foot that settles after each diagonal and restores its exact frame on a cold Pak load. Four rendered resting-foot outlines overlapped the original by 80.69–93.22%. The assembled ROM entered the cave with stereo sound. [Resting foot pictures and save results](evidence/N64_DEMO/temple-interface/RESULT.md#resting-feet-in-the-android-cartridge)

The Android Temple cartridge now animates all four stick diagonals and cold-restores a moving diagonal save. The four sampled boot outlines overlapped the native Mac by 83.74–88.53%. Forward-right timing diverges at the cave slope. [Diagonal comparisons](evidence/N64_DEMO/temple-interface/RESULT.md#diagonal-walking-in-the-temple-cave)

The private Android sidestep trial now restores moving C-button strafes from a cold Controller Pak load. A rebuild from the audited source archive reproduced the complete transfer ZIP on the development Mac. [Movement and save checks](evidence/N64_DEMO/temple-interface/RESULT.md#strafing-in-the-temple-opening) · [Rebuild evidence](LEGAL_AND_RELEASE.md#rebuilding-the-sidestep-trial-from-source)

The experimental Android campaign walking trial measured 23.78 fps in the sampled downward cave view. The rebuilt cartridge cold-loaded the previous stride save at its exact stage time and leg frame. The source ZIP reproduced both cartridges and the Android package on the development Mac. [Render pacing](evidence/N64_DEMO/temple-interface/RESULT.md#temple-walking-and-stationary-render-pacing-on-android) · [Source rebuild](LEGAL_AND_RELEASE.md#reproducing-the-android-temple-and-campaign-render-trial)

