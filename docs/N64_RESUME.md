# N64 resume plan

Use the private `230a198` download for the Android playtest. Both interactive ROMs entered New Game and cold-loaded their saves on virtual Android with RetroArch ParaLLEl-N64. The standalone replay cleared Temple with 84/84 treasures. Stock M64Plus FZ still stops during startup. Physical Android, Kishi and N64 checks are pending. [Package and checks](LEGAL_AND_RELEASE.md#android-playtest-package-from-230a198) · [FZ startup investigation](evidence/N64_DEMO/android-mupen/RESULT.md#android-results-for-the-two-vertical-interrupt-controls)

The clean rebuild at `e397509` reproduced both ROMs and the private Android ZIP. All 27 save identities and 232,878 states following 21 earlier saves matched. Its Android cold-load checks are queued. Later source changes address static friction work in Temple and point lighting at the Cat entrance. [Clean build hashes](LEGAL_AND_RELEASE.md#clean-rebuild-after-the-monkey-madness-lighting-update) · [Temple pacing](N64_PROFILING.md#consecutive-slow-windows-through-the-temple-boss) · [Cat Caves lighting](evidence/N5/room-palette-transfer/RESULT.md#cat-caves-shaft-lighting-on-the-cartridge)

For the ending audio change, a focused Halls replay played all 1,530 pictures and restored the earned results and map on both ares and virtual Android. The revised full New Game ares replay cleared Temple, Cat Caves, Lair and Dragonfly and entered Monkey Madness. Use the existing emulator queue to finish the full campaign and compare the Android run. [Revised campaign replay](evidence/N5/live-campaign-chain/RESULT.md#dragonfly-clear-and-the-first-monkey-madness-picture-on-the-revised-replay) · [Ending checks](evidence/N5/ending/RESULT.md#retiring-the-last-soundtrack-buffer-on-desktop-and-virtual-android)

The current renderer shares camera-facing axes across pearls and particles. The host reproduced all 2,847,210 sampled transforms, and both playable ROMs rebuilt with identical game data. The sixteen-view Temple cartridge comparison is queued. [Renderer and build checks](N64_PROFILING.md#camera-facing-sprites-in-temple-and-the-campaign)

The authored-plane host trial finished Temple twice with 84/84 treasures in 65,336 ordinary inputs. The native Mac independently verified the revised entrance button approach. The interactive and fixed-input trial cartridges are assembled. The interactive cartridge booted on virtual Android 15 and cold-loaded both a cave save and two mid-slide saves. Its slide positions matched the host after loading. Cartridge pacing and the new full-route replay remain open. [Android slide saves](N64_SAVES.md#android-cartridge-restores-on-the-temple-slide) [Cartridge checks](evidence/N64_DEMO/temple-interface/RESULT.md#assembling-the-authored-plane-temple-cartridges) [Route and results](evidence/N64_DEMO/temple-interface/RESULT.md#perfect-temple-with-the-authored-plane-host-trial)

The uninterrupted perfect-Temple replay in ares cleared all nine stages, played all 1,530 ending pictures and returned to the final map. All 1,763 scheduled checkpoints matched across 437,467 controller inputs. The corrected ending subsequently drained its audio queue in a continuous virtual Android run. [Android ending and audio results](evidence/N5/ending/RESULT.md#uninterrupted-virtual-android-new-game-through-the-ordered-ending) [Complete replay](evidence/N5/live-campaign-chain/RESULT.md#perfect-temple-through-the-ending-and-final-map)

The directional velocity field now preserves full health on the normal Temple opening in the portable host. All 69 sampled field responses matched the native Mac. The corrected host completed Temple with 84/84 treasures and Cat Caves with 74/88. The Android standalone cartridge saved and restored full health in the cave. The assembled Android cartridge reached the cave and reopened an older campaign save. The updated desktop perfect-Temple and full-campaign replays are queued. [Android slide and save checks](evidence/N64_DEMO/android-mupen/RESULT.md#playing-the-corrected-slide-and-restoring-the-previous-android-campaign) [Temple slide and campaign checks](evidence/N64_DEMO/temple-interface/RESULT.md#directional-field-on-the-temple-slide)

The ares hard-landing campaign replay cleared all nine regular stages from New Game, played the ending and returned to the ninth map slot. [Campaign results](evidence/N5/live-campaign-chain/RESULT.md#uninterrupted-hard-landing-route-through-the-ending) The Android compatibility ROM also cold-loaded earlier standalone and campaign saves. [Android upgrade checks](evidence/N64_DEMO/android-mupen/RESULT.md#cold-upgrading-standalone-temple-and-campaign-stage-saves)

The experimental standalone and assembled cartridges now show Max’s boots when looking down at rest, before and after a jump. Held stomps now respond to release, landing and the original duration limit. The forward and backward walk cycles now match the native cave trace. Seven forward and backward walking outlines overlapped the Mac reference by 86.46–90.84%. [Frame comparisons](evidence/N64_DEMO/temple-interface/RESULT.md#phase-matched-walking-outlines-in-both-directions) Stationary turning now uses the original directional shuffles and restores mid-turn after a cold Android save load. [Turn checks](evidence/N64_DEMO/temple-interface/RESULT.md#turning-in-place-in-the-temple-opening) C-left and C-right drive the sidestep animation through acceleration, reversal and coasting. [Sidestep and cold-load checks](evidence/N64_DEMO/temple-interface/RESULT.md#strafing-in-the-temple-opening) Four ordinary diagonal inputs now keep the walking clip through release. [Diagonal frame and Pak comparisons](evidence/N64_DEMO/temple-interface/RESULT.md#diagonal-walking-in-the-temple-cave) Both resting feet now animate through ordinary releases and survive a cold Pak load. Four rendered outlines overlapped the Mac by 80.69–93.22%. [Resting foot and save checks](evidence/N64_DEMO/temple-interface/RESULT.md#resting-feet-in-the-android-cartridge) Reusing stationary player poses brought the walking sample to 23.75 fps on virtual Android. Slope timing, late-stomp ground contact and the 30 fps cave target remain open. [Cave measurements](evidence/N64_DEMO/temple-interface/RESULT.md#temple-cave-pacing-while-looking-at-maxs-boots) [Walk and reverse checks](evidence/N64_DEMO/temple-interface/RESULT.md#walking-forward-and-backward-while-looking-down) [Stomp timing at two simulation rates](evidence/N64_DEMO/temple-interface/RESULT.md#holding-and-releasing-the-airborne-stomp) [Mac and Android silhouette measurements](evidence/N64_DEMO/temple-interface/RESULT.md#standing-boots-before-takeoff-and-after-landing)

The assembled player now drains queued ending audio before restoring the Halls results. The linked movie and stereo track match the New Game replay cartridges. Both the earned-save test and the continuous Android replay reached the final map. [Android ending and audio results](evidence/N5/ending/RESULT.md#uninterrupted-virtual-android-new-game-through-the-ordered-ending) [Ending checks](evidence/N5/ending/RESULT.md#playing-the-soundtrack-through-the-final-black-picture)

The interactive hard-landing campaign builds from a fresh private label with `bash scripts/n64/campaign_assets.sh LABEL boss-starts standard`. Use `rdp-compat` in the last argument for the alternate renderer and the Mac RetroArch campaign launcher. Each build writes `n5_campaign_play.z64` and its word-reversed `Campaign-Entry.n64` under `build/n64/campaign-assets/LABEL/`. The human player controls New Game, all normal and bonus stages, the earned boss entrances, and the ending. [Build checks and compatibility status](evidence/N5/live-campaign-chain/RESULT.md#interactive-hard-landing-campaign-cartridges)

The revised hard-landing cartridge cleared Lair from the earned Cat save on ares. All 48,960 inputs matched the host through the Lair exit, and the run entered Dragonfly. [Route, image and sound checks](evidence/N5/live-campaign-chain/RESULT.md#hard-landing-lair-from-an-earned-cat-save)

Ares completed the standalone Temple cartridge with 84/84 treasures. All 165 sampled states and 83 pickup inputs matched the host. The results screen showed 65,450 points, and Play Again restarted Temple. Gopher64 also earned the assembled BOUNCE round, collected 20/20, saved in Cat Caves and reopened BOUNCE from a cold Pak load. [Perfect Temple route and results](evidence/N5/earned-bonus-map/RESULT.md#all-84-temple-treasures-from-new-game)

The original Mac and Gopher64 each collected all 15 treasures beyond Gog and finished Temple with 22/84, 20,700 stage points and two hats. Gopher64 matched 56 host samples and restarted through Play Again. [Temple treasure chamber](evidence/N5/earned-bonus-map/RESULT.md#temple-treasure-chamber-after-gog)

Temple’s earned Boss Start now restores the original 3/7 enemies on a cold Pak load. The alternate Dragonfly encounter also matched all nine original enemy births and defeats. [Enemy counts and production saves](evidence/N5/alternate-exits/RESULT.md#enemy-counters-at-an-earned-checkpoint-and-after-cold-load)

Gopher64 earned the Dragonfly bonus from an uninterrupted New Game and collected all 107 treasures in ANGLES. All 729 sampled states matched independent host traces across the five levels. [Earned bonus run](evidence/N5/earned-bonus-map/RESULT.md#dragonfly-bonus-earned-from-new-game)

Gopher64 and ares have cleared all nine bonuses with perfect collections from their ordinary entrances. Bonus 8 finished with 48/48, 30,000 points, one hat and 1.770 seconds left. [Perfect bonus results](evidence/N5/bonus-stages/RESULT.md#perfect-collections-in-all-nine-bonuses)

The current standalone Temple review is `build/n64/review/temple-beams-20261129/Temple-N64-Review.zip`. Gopher64 and ares averaged 31.264 and 31.174 fps. The slow boss interval measured 26.591 and 25.341 fps. Both passed rendering, audio, navigation and the 4 MiB notice. Physical playtesting remains pending. [Temple review and measurements](evidence/N5/temple-palette-scale/RESULT.md#shared-directional-beams-on-temple)

The original Mac game and assembled cartridge both opened the cleared Cat Caves boss room from the map with one hat and an empty checkpoint. Gopher64 restored the new boss note after a cold boot and retained the older Rat and Halls notes. [Cleared Cat map and cold save](evidence/N5/alternate-exits/RESULT.md#cleared-cat-caves-from-the-original-and-cartridge-maps)

The optional 27-layout campaign now opens the earned Temple Boss Start from the map. Gopher64 and ares restored the PLACEX note after a cold boot. In the production ROM, separate notes recovered the regular checkpoint and boss entrance before the first stage clear. [Temple Boss Start and Pak checks](evidence/N5/alternate-exits/RESULT.md#earned-temple-boss-start-on-the-cartridge)

Ares and Gopher64 both completed the nine default stages from one uninterrupted New Game. The 369,027 inputs matched the independent host at all 1,490 samples, and all 18 entry and exit framebuffers matched between emulators. Both played the full ending and returned to the ninth map slot. [Independent ares campaign](evidence/N5/live-campaign-chain/RESULT.md#independent-new-game-through-the-ending-in-ares)

Normal Dragonfly now has a perfect cartridge clear from WENTER. Gopher64 matched all 59,094 states, earned 60/60 treasures and defeated the nine boss enemies for a 54,500-point WATEND finish. [Perfect Dragonfly route](evidence/N5/dragonfly-water/RESULT.md#perfect-normal-dragonfly-exit)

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

The assembled ending now plays from earned Halls through results and the ninth map slot with zero ares cache-coherence warnings. Two production builds matched and the new cartridge passed a cold Pak restore. [Ending evidence](evidence/N5/ending/RESULT.md#coherent-ending-playback-from-the-earned-halls-exit)

Eight of the nine timed bonuses now have perfect Gopher64 collections. TRAP collected 58/58 for 33,500 points on Gopher64 and the native Mac reference using the same controller. Bonus 8 has an eleven-pearl cartridge route. [Bonus evidence](evidence/N5/bonus-stages/RESULT.md#both-trapezes-and-the-trap-finish)

The standalone Temple review in `build/n64/review/temple-prewarmed-20261129/` completes the full reference route at 31.03 fps in ares and 31.18 fps in Gopher64. The boss-room low remains below 30. Its ordinary controller route, frontend captures, stereo checks and cold Pak restore passed. [Temple timing and review](evidence/N5/temple-palette-scale/RESULT.md#reusing-validated-room-vertices)

Bonus 8 now places all 48 collectibles on their moving drums and applies the authored ice and lethal lava. An earlier ordinary cartridge route collected eleven pearls. The native reference and cartridge also both lost the initial hat after sliding into the lava. [Roller and lava evidence](evidence/N5/bonus-stages/RESULT.md#bonus-8-roller-contacts-and-lava)

Ares and Gopher64 both completed four consecutive normal stages from New Game and entered playable Monkey Madness. A separate earned Monkey Pak run continued through the four remaining stages, all 1,530 ending pictures and the ninth map location. Its 645 sampled gameplay states matched. [Campaign evidence](evidence/N5/live-campaign-chain/RESULT.md#independent-four-stage-run-and-earned-monkey-to-ending-run) · [Standalone Temple compatibility](evidence/N64_DEMO/parallel-temple/RESULT.md)

Standalone Temple now has a separate ParaLLEl-N64 compatibility build. It completes the reference route at 30.45 fps overall, renders the cave with depth testing and cold-loads an earned save in the production cartridge. [Build and measurements](evidence/N64_DEMO/parallel-temple/RESULT.md)

The earned normal Halls exit now plays the complete ending in the assembled 8 MiB emulator cartridge. Fifty ordinary inputs from the key-return save triggered all 1,530 pictures and the stereo finish, followed by the 36,500-point results and the ninth map location. All nine default stages and nine bonuses passed the linked asset audit. Physical playtests remain pending. [Earned ending](evidence/N5/ending/RESULT.md#earned-wstart-exit-movie-and-return-to-the-campaign-map) · [Stage transfers](evidence/N5/rat-halls-transfer/RESULT.md)

Normal Halls completed on the 8 MiB cartridge with 31,500 points. All 26,900 states matched the host through the boss, key and WSTART exit. All nine default stages now have individual cartridge exits. Halls averaged 31.23 fps. The opening descent was silent and the later gameplay clips were audible. [Halls cartridge evidence](evidence/N5/halls-throw-timing/RESULT.md#normal-halls-cartridge-exit)

Dragonfly now opens the fifth stage from the earned map. The cartridge matched 3,729 ordinary inputs through WATEND, entered INAPE and retained separate Monkey and Dragonfly saves. The full four-cache-slot Dragonfly run also matched all 46,730 states and fit in 8 MiB with clean audio. It averaged 28.15 fps. [Fifth-stage evidence](evidence/N5/dragonfly-monkey-transfer/RESULT.md)

One new-game cartridge boot now completes Temple, Cat Caves and Lair through their ordinary results and maps, then reaches playable Dragonfly. It consumed 118,208 controller inputs and matched all 477 sampled host states. [Three-stage cartridge run](evidence/N5/live-campaign-chain/RESULT.md)

The assembled ROM also played the entire normal Lair from the earned Cat map. All 47,863 ordinary fixed-clock inputs matched the host through UNDONE, followed by the results, map and movement in WENTER. [Continuous Lair evidence](evidence/N5/live-lair/RESULT.md)

The assembled cartridge accepts an earned Lair clear, opens Dragonfly from the map and saves and restores playable WENTER. A flushed 32 KiB Controller Pak retained the original 14,243-byte Lair note alongside the new 13,608-byte Dragonfly note. [Lair-to-Dragonfly cartridge evidence](evidence/N5/lair-dragonfly-transfer/RESULT.md)

The normal playable campaign cartridge now carries the full finale. A playback diagnostic using the identical DragonFS presented all 1,530 frames with synchronized stereo sound. [Finale cartridge evidence](evidence/N5/ending/RESULT.md#finale-in-the-normal-playable-cartridge)

The current private standalone Temple bundle is in `build/n64/review/temple-fenced-20261128/`. Its full reference replay averaged 30.70 fps, with a 22.61 fps low over a thousand inputs. Its full live run reached SEEYA and Play Again with clean stereo output. All 49 frontend captures matched the previous review, and a separate Gopher64 process cold-restored the exact production cartridge’s Pak note. The Temple controller now accepts movement and a new attack while the menu button is still held. The cartridge regression reproduces the old input loss and covers the corrected return from Pause, one Pak save and two exact restores. The assembled Cat-to-Lair handoff retains its earned exit and matches the host through the first turn and pause. [Controller evidence](evidence/N64_DEMO/resume-controls/RESULT.md)

**Earlier in-game HUD cartridge.** The private bundle is in `build/n64/review/temple-in-game-20261128/`. During gameplay the HUD shows hats, health, score and treasure. A recent hit leaves a short trail on the meter, and pickup feedback keeps the new treasure total visible. The cartridge completed Temple at 30.39 fps. Four actual gameplay captures are beside the ZIP in `gameplay.png`. [In-game HUD evidence](evidence/N64_DEMO/temple-interface/RESULT.md#in-game-health-lives-and-collection)

Normal Aztec Circus supplies the eighth verified default campaign exit. It finished with 18,500 points and 39,639 matching host states at 31.10 fps overall. The alternate also cleared. [Circus results](evidence/N5/circus-finish/RESULT.md#verified-full-cartridge-runs)

Normal Dragonfly supplied the seventh exit. The cartridge reached WATEND with 32,500 points and matched 46,730 host states. Normal Dragonfly averaged 28.26 fps and clipped two samples. The alternate reached WATENDX at 31.28 fps with clean audio. [Dragonfly cartridge results](evidence/N5/dragonfly-water/RESULT.md#completed-cartridge-routes)

**The first assembled campaign handoff passes in ares.** A full controller recording earned the Temple clear and selected Cat Caves from the map. The 8 MiB cartridge accepted normal Cat movement, pause and resume. The shared filesystem now contains eight default stages and nine bonuses across 300 rooms. Halls, later campaign transfers and the ending remain open. [Temple to Cat Caves](evidence/N5/temple-cat-transfer/RESULT.md) · [Cartridge contents](evidence/N5/campaign-assets/RESULT.md)


**Bonus-stage cartridge checks.** All nine archives convert and reach a normal-start terminal outcome in ares. Bonuses 1, 2 and 5 also earn perfect collection. The integrated Temple frontend retains all 42 reviewed frames and both Pak restores. [Detailed checks](evidence/N5/bonus-stages/RESULT.md)

**Temple rapid-pickup candidate.** The private playable bundle is in `build/n64/review/temple-burst-20261128/`. The revised HUD shows the five-pickup run in DRUM, then restores the level total. The full Temple route passed at 30.56 fps. All 48 menu captures, the Pak save and both restores matched the stick-navigation build. [Cartridge evidence and hashes](evidence/N64_DEMO/temple-interface/RESULT.md)

**Earlier on 28 November.** Rat Race supplied the fifth verified normal exit. Rat Race reaches the boss, earns its 5,000-point award and exits through RATEND with 26,833 matching host/cartridge states. Its 29.79 fps average misses the 30 fps target. Lair previously reached its normal exit with 19,200 points at 28.96 fps. [Rat Race cartridge evidence](evidence/N5/rat-race-lift/RESULT.md) · [Lair evidence](evidence/N5/lair-mine-timing/RESULT.md)

**Temple HUD and menu upload cost reduced.** All 42 frontend views and Pak checks pass. The HUD background takes 274 µs through RDP completion in the scoped test, down from 949.5 µs. [Timing and ROM evidence](evidence/N64_DEMO/hud-uploads/RESULT.md).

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


For current N5 execution, follow [the Sol 6.1 continuation loop](N64_SOL61_LOOP.md).
Chris has authorized N5. Historical N4 stop instructions below describe the
completed earlier run.

For a compact transfer to another coding agent, read [N64_HANDOFF](N64_HANDOFF.md).

**Start here. N0–N4 are complete in ares.** Chris authorized N5, and the
[initial `t2` viewer](#n5-initial-t2-viewer) passes in ares. The
[completion audit](evidence/N4/completion/RESULT.md), [STATUS](STATUS.md) and
[TEST_MATRIX](TEST_MATRIX.md) record the Temple proofs and known limits.
The setup and reproduction commands below let another
Mac rebuild and verify the completed N4 milestone.

Resumed on 2026-11-17 on the M2 MacBook Air after the private handoff setup.
`check.sh mac-m2-setup` passed all ROMs, N3 routes 5/5 and host segments
63/125, matching the first Mac. Native Temple controls, restart, timing and
shutdown passed too. N0–N4 now pass and are merged under the milestone policy. The accepted decisions still hold: run scope N0–N4, Expansion Pak
required, ares primary, simple64 and RetroArch ParaLLEl checked at N2 and N4,
movies deferred, milestone PRs merged to `main` when checks pass. No
publishing, no PadMint changes and no messages to anyone.

## Setting up a fresh Mac

Git holds all the code and documents. Game data, the toolchain and the
native reference traces are ignored on purpose and have to be put back:

1. **Clone** `https://github.com/chrissotraidis/montezumasreturn` into
   `~/GitHub/montezumasreturn` and work from `main`.
2. **Disc and traces.** Chris brings `montezuma-n64-handoff.zip` (private:
   the disc image, the native reference traces and their checksums). Put it,
   unopened, at `ref/montezuma-n64-handoff.zip` and run
   `bash scripts/n64/restore_handoff.sh`. It checks the checksums, moves the
   ISO to `ref/Montezuma's Return! (USA).iso` and unpacks the traces into
   `build/n64/ref/`. If the zip isn't there, ask Chris for it; the traces can
   be remade (see "Native references" below), but the ISO cannot.
3. **Extraction:** `python3 scripts/inventory_inputs.py --extract local/retail-us`.
4. **Native Mac build**, the reference the N64 engine is measured against
   (about 15 GB and a long first build): install the README's
   prerequisites, then run `./scripts/doctor.sh` and `./scripts/build_native.sh`.
5. **N64 toolchain**, pinned in `third_party/deps.lock.json`: clone libdragon
   (`preview` branch, pinned revision) to `ref/libdragon` and Tiny3D (pinned
   revision) to `ref/tiny3d`. Build the toolchain with
   `N64_INST=$PWD/local/n64/sdk BUILD_PATH=build/n64/toolchain-build ref/libdragon/tools/build-toolchain.sh`,
   then `make -C ref/libdragon install tools-install` with the same
   `N64_INST`. Install ares with `brew install --cask ares-emulator` and
   Pillow with `python3 -m pip install Pillow`. `bash scripts/n64/doctor.sh`
   lists anything still missing, with the command that fixes it. RetroArch
   (`retroarch-metal` cask) with the ParaLLEl and Mupen64Plus-Next cores is
   only needed for the secondary emulator checks.
6. **Verify:** `bash scripts/n64/check.sh` (about 3.5 minutes) should print
   only `ok` and `info` lines, including `n3_replay routes {"passed":5,"segments":5}`
   and the host whole recording at 63 of 125 segments, as on the first Mac.

On the M2 MacBook Air setup, the shell's `python3` was Apple's 3.8 even
though Homebrew Python 3.13 was installed. Use a private environment for
the N64 scripts (and Pillow), and explicitly select Xcode's macOS SDK:

```sh
python3.13 -m venv local/n64/venv
local/n64/venv/bin/python -m pip install Pillow
export PATH="$PWD/local/n64/venv/bin:$PATH"
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
```

Without `SDKROOT`, the host simulator's linker selected the newer Command
Line Tools SDK and rejected its `arm64e.x1` entries. Setting `SDKROOT`
made the simulator build and reproduce the 26,384-tick, 10,200-point route.
Use that SDK setting for the toolchain build too. If a toolchain download
stalls connecting over IPv6, a private `local/n64/wgetrc` containing
`inet4_only = on` and `timeout = 30`, passed as
`WGETRC="$PWD/local/n64/wgetrc"`, uses the working IPv4 connection.

The first Mac also holds decompiler output in `local/n64/decomp` and Ghidra
projects in `local/`. They were study aids, are not needed to continue, and
must never be copied into `n64/` or committed. `scripts/n64/decompile.sh`
remakes them if a behavior needs studying.

## Where it stopped

**N4 completed 18 November 2026.**
Final engine `3e40560` (merged via `eb64f4d`), final runner `f93c081`.
`final-n4-av` completes all 13,218 submitted frames at **30.2960 fps**, with
**5,650,432-byte** recorder-inclusive footprint, four actual AI/PNG windows,
26,421 exact portable states and native room/score/kill/life order. SEEYA
finishes at 12,700 points/eight treasures/two hats/one death. Current/direct
neighbour payloads and frame-boundary pruning pass. Native animation/response
and actual draw-matrix checks are linked in the
[completion audit](evidence/N4/completion/RESULT.md).

Actual final SV05 Pak/reboot and controls pass: 13,468-byte earned checkpoint,
exact full writer route/2,421-row fresh-process continuation, unchanged read-only
Pak; final-asset menu/missing/full/corrupt-generation/unrelated-note fixtures
pass. Forty-four tests, fourteen deterministic bundles and seven final
baseline ROMs pass (N3 5/5, resumed host 63/125). Fifteen 13,462-byte host
restores include eagle death poses. The final feather regression retains
39 births/expirations and 19,878 records within 0.000001.

Keep the limits explicit: native AI navigation/orbit/role and Max contact/recoil
remain approximate; pixels/trajectories are not claimed identical. The final
69.658-ms draw spike, 14.552059-second sampled backlog and 37.731-ms legacy
short-walk average remain recorded. Secondary checks reached ParaLLEl CPU/
backend failures and no Mupen retained frame; no runnable official macOS
simple64 build was established. These are checked failures/unavailability,
not compatibility passes or proof of a locked desktop. Physical input/N64
remain unverified. Failed timing methods remain in
[residency evidence](evidence/N4/room-residency/RESULT.md).

### N5 initial `t2` viewer

The native Spikes 'n' Skulls opening reached the upper WORKS button at tick
3,038 with 1,500 points and three lives. The capture is in
`build/n64/ref/t2-native-opening-20261118-1`.

The full native reference is the `campaign.csv` trace in
`build/native/spikes-opening-56`, corroborated by the earned campaign trace in
`build/native/spikes-earned-01`. Both record the T2DOWN exit at tick 39,328
with 16,500 points, 20 treasures and one life. A fresh feedback-route run
in `build/n64/ref/t2-native-full-20261118-1` stopped in ESCAPE when its
high-shelf check failed. Use the earlier completed trace for the finish.

The existing `n1_room` viewer
loaded the static `t2` conversion and rendered four camera poses from that
trace. The private ROM and ares log and captures are in
`build/n64/runs/t2-viewer-native-20261118-1`.

With the private Python environment active, the viewer converter takes an
explicit level record and a fresh output directory.

```sh
python3 n64/tools/mr64conv.py --viewer-only --level T2.LEV \
  local/retail-us/DATA/t2.wpr build/n64/assets/t2-viewer-fresh
```

The viewer export reports eight missing texture references, twelve unsupported
CONVOY paths and one unsupported FUNNEL force zone. Full gameplay conversion
initially stopped at the death-only factory restriction; the newer slice below
resolves it. The viewer checks cover static rendering. Movies and PadMint remain
deferred and separately authorized.

The [level-selection slice](evidence/N5/level-selection/RESULT.md) now infers
`T2.LEV` from `t2.wpr`; explicit `--level` still selects alternates, and
`assets.sh t2` forwards `T2.LEV`. The new-export viewer run is
`build/n64/runs/t2-selection-20261118-1`, with eight pixel-identical images.
See [N5 coverage](N64_N5_COVERAGE.md) for all 28 records.

### N5 bounded T2 factories

[Factory evidence](evidence/N5/factory-pools/RESULT.md) records successful full
T2/T2X conversion and a direct T2X controller route through the authored exit.
Final run: `build/n64/level-runs/t2x-factory-pool-final-20261118-3`. It produces
fourteen products with zero rejection, matches 3,223 portable states/18,541
lifecycle rows, restores six host snapshots and retains 22 frames. Native
constructor position/velocity error is at most 0.000004; later AI/contact
trajectories and score differ. This does not prove normal T2 campaign progress.

Reproduce with the private Python/SDK environment and a fresh label:

```sh
MR64_ENTITY_NAMES=SKB0,SKB1,SKB2,SKCOUNT,SKDEND,SKFELLA0 \
MR64_SNAPSHOT_TICKS=429,700,1900,2100,2400,3000 \
bash scripts/n64/level_factory.sh <fresh-label> t2 T2X.LEV fixtures.spikes_n64_boss
```

### N5 normal-start swimming

[Swimming evidence](evidence/N5/swimming/RESULT.md) records both WORKS buttons,
a 16-unit pool rise, 2,371 matching portable player/swimming states, 11,855
target rows, six host restores and eight frames. Final private run:
`build/n64/level-runs/t2-water-final-20261118-3`. Reproduce with
`bash scripts/n64/swimming.sh <fresh-label>`. Native water interval differs by
0.320365 seconds; fluid/contact fidelity remains open. Optional swimming saves
preserve dry SV05 bytes; T2's 16,736–16,742-byte snapshots exceed the retained
14,336-byte two-copy Pak limit. T2 Pak integration remains open.

Current work is on `codex/n64-t2-water`. Next investigate the WORKS-to-BENDER
descent at `build/n64/diagnostics/t2-after-water-20261118-1`, tick 3,044 near
(26.490, 3.322, 3.752). It passes the opening then stops issuing strokes near a vertical target;
`build/n64/diagnostics/t2-water-contacts-20261118-1` shows no collision. A private
controller correction enters BENDER, then stops in the dogleg at tick 3,420:
`build/n64/diagnostics/t2-after-water-route-20261118-1/host-3.log`. Investigate
controller robustness and BENDER's WATER_ZONE class next: it is distinct from
NORMAL_WATER_ZONE, and the portable trace alternates dry/submerged at the
WORKS boundary.
Continue normal T2 progression, CONVOY simple_conveyor paths and FUNNEL radial
acceleration, while resolving remaining actions/textures. Keep native fidelity,
portable parity and budget/AV proofs separate.

### N5 submerged BENDER passage

[Passage evidence](evidence/N5/submerged-passages/RESULT.md) supersedes the
BENDER blocker above. WATER_ZONE now keeps passage interiors submerged, and
a robust vertical-stroke fixture reaches BEACH from the normal T2 start in
both host and ares. Final ROM run:
`build/n64/level-runs/t2-submerged-beach-20261118-2`; native reference:
`build/n64/ref/t2-native-submerged-beach-20261118-2`. All 3,704 portable states,
428 submerged BENDER rows, six restores and eleven captures pass.

Current branch: `codex/n64-t2-submerged`. Reproduce with
`MR64_SNAPSHOT_TICKS=1200,1450,1700,3000,3300,3650 bash scripts/n64/swimming.sh <fresh-label> fixtures.spikes_n64_beach BEACH`.
Next inspect `build/n64/diagnostics/t2-after-submerged-20261118-1`, tick 4,057:
the longer `fixtures.spikes_n64_complete` route times out entering BEACH shallows.
Native ends the component in surface mode 3 at Y=9.564926; portable ends dry
at Y=11.238924, then struggles to regain the surface. Fluid/surface fidelity,
T2 Pak capacity and complete T2 remain open.

### N5 normal-water surface forces and dry BEACH

[Surface-force evidence](evidence/N5/surface-buoyancy/RESULT.md) supersedes the
neutral-surface approximation and shallows blocker. SW02 extracts normal-water
bands, drag and restoring force; SW01 remains readable. Surface jumps retain
downward velocity and carry their timer into the air. Authored player activators
and underwater/surface/buoyancy toggles are represented.

Current branch: `codex/n64-t2-surface`. Final private ROM run:
`build/n64/level-runs/t2-surface-ball-20261118-2`. Normal start to BALL through
the dry BEACH and platform passes 5,207 portable states/swimming rows, six host
restores and fourteen captures. Reproduce with
`MR64_SNAPSHOT_TICKS=1450,3000,3500,4300,4800,5200 bash scripts/n64/swimming.sh <fresh-label> fixtures.spikes_n64_ball BALL`.
`bash scripts/n64/native_swimming.sh <fresh-label> spikes_n64_ball` provides the
required guard/anonymous-platform telemetry profile for a native comparison.

Coast/pulse/early-held windows from their native initial states pass within
0.001 units; later held-jump underwater re-entry remains different. The next
normal-route failure is tick 5,716 in
`build/n64/diagnostics/t2-after-surface-final-20261118-1`: missed BOPPER bounce 1.
The source room has eight unsupported `bumper` objects. Study their activation
and impulse rules next, then proceed toward CONVOY/FUNNEL and the rest of T2.
T2 Pak capacity and all full-game/other-level/bonus gates remain open.

### N5 triangular bumpers

[Bumper evidence](evidence/N5/bumpers/RESULT.md) covers normal start to LILINK:
6,123 exact portable states, four BOPPER pad launches, eight matching bounce
cues, six host restores, an actual ROM reset/load/rewrite and 21 inspected
captures. Four bounded native windows have maximum error 0.000079597 units.
Reproduce with `bash scripts/n64/bumpers.sh <fresh-label>`; native comparison
uses `bash scripts/n64/native_swimming.sh <fresh-label> spikes_n64_boppers`.

Current branch: `codex/n64-t2-bumpers`, based on merged surface slice. Final run:
`build/n64/level-runs/t2-bumpers-final-20261119-2`. The next longer host failure
is in `build/n64/diagnostics/t2-after-bumpers-20261119-1`, tick 7,381: SKEY is
not collected in ENDOR near (92.86, 12.72, 28.34), after the hammers/crusher.
The event audit confirms collection at tick 7,351: rotating-body feedback is
stale. Fix it and implement missing inventory-conditioned locks next. Moving BOOJUMP gameplay and all 22 bumper texture
animation triggers remain unverified/unimplemented respectively. T2 Pak
capacity, full T2 and all remaining campaign/full-game gates stay open.

### N5 inventory-conditioned maze lock

[Inventory evidence](evidence/N5/inventory/RESULT.md) supersedes the SKEY
feedback blocker. Optional IV01 stock/conditions and SV05 inventory flags now
pass normal-start SKEY collection, return BOPPER/BEACH and the MZENTER lock:
10,404 exact portable states, 72,828 inventory rows, six host restores, an
actual earned-key ROM restore, door-target telemetry and 19 inspected captures.
Native feedback passes the same score/treasure/life/lock outcome; movement,
damage and timing differences remain explicit. Icons/BODY_FADEAWAY remain open.

Current branch: `codex/n64-t2-inventory`, based on merged bumper slice. Reproduce
with `bash scripts/n64/inventory.sh <fresh-label>` and native with
`bash scripts/n64/native_inventory.sh <different-fresh-label>`. Final private
run: `build/n64/level-runs/t2-inventory-final-20261119-2`.

Next inspect `build/n64/diagnostics/t2-after-inventory-20261119-1`: the longer
host route takes SKALLEY/DUH/DIVER and stops at tick 10,399 in CROSS near
(86.19, -6.97, 41.01), trying to surface through WELL. Diagnose the water state,
input edge handling and shaft contacts against native before changing physics.
T2 Pak capacity and all full-game/other-level/bonus gates remain open.

### N5 static collision directives and WELL ascent

[WELL evidence](evidence/N5/well-passage/RESULT.md) supersedes the CROSS ascent
blocker. The static parser now retains authored collision directives; the N64
converter omits marked ordinary contacts while keeping their render geometry
and the existing special drum launch contacts. First broad filtering broke
Temple's drum adapter; the corrected Temple/Pak checks pass (26,321 portable
states/2,321 fresh-process continuation rows). Prior asset IDs differ.

Current branch: `codex/n64-t2-well`, based on merged inventory slice. Reproduce
`bash scripts/n64/well.sh <fresh-label>`. Final private component is
`build/n64/level-runs/t2-well-return-final-20261119-2`: 10,919 exact states, HDKEY1 at
tick 10,382, 22 inspected frames. The native WELL key run also passes; portable
collects one extra 500-point treasure, so no score/trajectory parity is claimed.

Next: `build/n64/diagnostics/t2-after-well-20261119-1` stalls on passive reentry
at the WELL surface, tick 10,699. The ignored `t2-well-return-jump-20261119-1`
experiment jumps from the shelf, returns through CROSS/DIVER/DUH, then stops
at tick 11,975 in BOOJUMP, `fell below the first rotating pad` near
(73.77, -7.40, 45.38), 7,500 points. It is a host experiment only. The shelf-jump return now passes in native and ROM components. Investigate
actual BOOJUMP moving-pad behavior next.
The four-sample native return diagnostic's 0.0162935 error under a 0.05 gate
does not establish fluid parity. T2.TSM surface mapping is another open audit.
Full T2, Pak capacity and all remaining full-game gates stay open.

### N5 mixed model faces and rotating-pad contacts

[Model-face evidence](evidence/N5/mixed-model-faces/RESULT.md) restores the
26 solid SPIFLIP faces; its two nonsolid decorative faces remain rendered.
Normal start through WELL return/BOOJUMP to HDKEE passes 12,151 exact states,
3,288 path poses, six host restores, an actual airborne pad-approach restore
and 37 inspected captures. Native passes the pad route; its score is 500 lower.

Current branch: `codex/n64-t2-boojump`, based on merged WELL slice. Reproduce
`bash scripts/n64/boojump.sh <fresh-label>`. Final private run:
`build/n64/level-runs/t2-boojump-final-20261119-1`. T1/T2X each retain all
fourteen binary bundles/save IDs, so their existing regression proofs remain
separate; 63 current tests pass. T2's save ID changes with its model contacts.

Next inspect `build/n64/diagnostics/t2-after-boojump-profile-20261119-1`:
HDBAR telemetry resolves the earlier switch-wait diagnostic; the route passes
reverse pads and returns to northern HDKEE. SKG_GUARD first falls below -10
at tick 12,197 near (73.7462, -10.3380, 35.7893); by combat timeout tick 18,525
it is below -62,000 with twelve health. Study native guard navigation/support
before changing physics. The portable BOOJUMP bumper counters remain zero;
this contact slice does not prove moving-bumper activation. All full-game gates
remain open.

### N5 grounded walker support and guarded hidden key

[Guard evidence](evidence/N5/walker-support/RESULT.md) supersedes the guard
blocker above. Grounded walkers probe support before steering; no position
clamp or new save/asset format is used. Native AI and strike contacts remain
approximate. `bash scripts/n64/guard.sh <fresh-label>` reproduces normal T2
entry through the HDKEE fight, HDKEY1 stock 0→1→2 and return through the bars.

Current branch: `codex/n64-t2-guard-support`, based on merged model-face slice
`fb9da2c`. Final run: `build/n64/level-runs/t2-guard-final-20261119-2`:
16,322 exact player states and matching guard rows, 114,254 exact inventory counts, six host
restores, actual 17,598-byte damaged-guard reset/load/rewrite and 38 inspected
captures. It ends in FUNNEL with 10,500 points/eleven treasures/three lives,
no deaths and 0.1 health. Native guard paths/damage differ. Temple regression
`t2-guard-temple-20261119-2` passes 26,321 states/native event order/regeneration;
64 tests pass. The support query's vertical grid extent has a regression test.

Next: the longer host `t2-guard-support-20261119-12` stalls at the FUNNEL return
near (79.505, 0.129, 22.733), tick 16,494. Native launches near X=76.19 and
reaches ELBOW. `build/n64/inventory/t2-funnel-all-objects-20261119-1.json`
finds two bumper definitions inside OBJATTRIBS wrappers; the converter misses
their type/shape/response. Inspect script object normalization and validate
those through the normal FUNNEL return next. The axis-radial field warning is
separate. Moving-bumper activation and all full-game/Pak/performance gates
remain open. Keep the retained failed trials and their documented causes.

### N5 wrapped object attributes and authored return/drum bumpers

[Wrapped-bumper evidence](evidence/N5/wrapped-bumpers/RESULT.md) supersedes
the FUNNEL return blocker above. OBJATTRIBS normalization restores its two
bumpers and Temple's twelve authored drums. New drum skins stay rendered but
nonsolid; legacy TRI_DRUM handling remains only for earlier assets. T1/T2 save
IDs change to 73e7bfc3/af09ac61. T2X retains all fourteen bundles/save ID.

Current branch: `codex/n64-t2-wrapped-bumpers`, based on guard merge `e57ba36`.
Reproduce `bash scripts/n64/funnel.sh <fresh-label>`. Private proof:
`build/n64/level-runs/t2-wrapped-final-20261119-2`, 16,557 exact player states,
115,899 inventory counts, 87,621 bumper rows/nine matching cues, an actual
17,662-byte airborne FUNNEL impact reset/load/rewrite and 57 inspected frames.
It ends in MCEAST with 11,000 points/twelve treasures/three lives. Native also
reaches MCEAST but with different timing, score and damage.

Current-asset Temple/Pak regression `t2-wrapped-pak-20261119-2` passes 26,529
writer states/native event order/regeneration and 2,529 exact fresh-process
continuation states from a 13,852-byte checkpoint. Baseline
`t2-wrapped-baseline-20261119-2` and controls/media
`t2-wrapped-controls-20261119-2` pass; 66 tests pass. The full current-asset
performance captures `t1-wrapped-av-20261119-1` through `-6` fail the 30 fps
gate; the slice evidence retains their metrics. Heading, path-transform,
visibility and damage-volume trials are removed. The retained body change
skips redundant copies once the current/previous transforms are known equal,
preserving reactivation and animation motion. Its private N64 comparison
reduces body-update time by 31% with both frames bit-identical; 66 tests and
complete T1/T2 host traces pass. Full follow-up `t1-wrapped-av-20261119-7` passes at 30.3627056 fps,
5,629,952-byte footprint and all 13,270 submitted/completed frames. Four AV
windows were inspected; final-kernel T2 airborne restore and Temple Pak/reboot
checks both pass in the runs listed above.

Next: `build/n64/diagnostics/t2-wrapped-profile-20261119-1` reaches MZRIGHT,
then damage loses a hat at tick 18,220 and regenerates Max in BEACH with score,
treasures and keys retained. The fixture continues its old maze waypoints and
fails at tick 18,314. Investigate the hazard approach and normal checkpoint
recovery; `build/n64/inventory/t2-maze-recovery-failure-20261119-1.json` records
the transition. This is not evidence of falling through geometry. FUNNEL's
radial field, texture animation, moving-bumper activation, full T2 and all
remaining N5 gates stay open.

Private follow-up `build/n64/diagnostics/t2-maze-timing-20261119-1` waits on
MZRIGHT skull bounce phases and preserves 0.08 health through the maze, then
reaches both hidden-key locks, the brass ring, existing BEACH recovery and
WATKEY. It next fails the TANK wheel swim approach after 25,545 fixture ticks.
Implement a reproducible portable timing hook and actual maze/ring ROM/save
proof first; this later probe is host-only. See
`build/n64/inventory/t2-maze-timing-20261119-1.json`.

### N5 timed maze and brass-ring locks

[Evidence](evidence/N5/maze-ring/RESULT.md) supersedes the preceding private
maze-timing lead. Current branch: `codex/n64-t2-maze-timing`, based on wrapped-
bumper merge `1593ba8` (PR #52). Reproduce
`bash scripts/n64/ring.sh <fresh-label>`. Private actual-ROM proof:
`build/n64/level-runs/t2-ring-final-20261119-2`.

The component passes 19,278 exact player/swimming states, 134,946 exact inventory
counts and 6,156 target rows within 0.000051. HDKEY1 stock 2→1 at tick 18,807
triggers an actual 17,668-byte snapshot/reset/load/rewrite inside that lock;
stock 1→0 at 18,986 and RING 0→1 at 19,197 follow without double consumption.
Six host restores include states between and after the lock activations.
All 61 captures were inspected, including an ordinary final turn toward a
raised keyhole. Ending: MAZER, 11,000 points/twelve treasures/three lives/
zero deaths/health 0.0808. Native lock/ring outcomes match; score, paths,
timing and damage differ. The snapshot still exceeds the Pak limit.

All seventeen T2 binary bundles/save ID match PR #52. Core physics, conversion
and save format are unchanged; the accepted Temple AV/Pak/baseline/control
proofs are reused explicitly. All 66 tests pass. The first ring run retains
its passing state/save proof but late wall-facing captures; the second adds
ordinary controller look-back input for usable final visual evidence.

Historical next step: `build/n64/diagnostics/t2-maze-public-full-20261119-1` reproduces the
private full timing probe byte-for-byte through ordinary BEACH recovery,
WATKEY and a TANK wheel-dive failure after 25,545 fixture ticks (final trace row
25,546), score 13,500/two lives/one death. Those later outcomes remain host-only.
Compare native TANK rows 26,438–26,450 with portable 25,277–25,291: native pitch
changes under Ctrl+Up while reported locomotion remains surface mode 3;
portable surface rows keep pitch zero. Audit the volume/control bands and
native command transition before changing fluid behavior. Keep all remaining
N5 requirements in the coverage ledger open. That blocker is superseded below.

### N5 swimming orientation, drowning and water-wheel passage

Current branch: `codex/n64-t2-surface-dive`, based on maze merge `1293a02`.
See [the final slice evidence](evidence/N5/swim-orientation/RESULT.md).

```sh
export PATH="$PWD/local/n64/venv/bin:$PATH"
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
bash scripts/n64/water_wheel.sh <fresh-label>
```

Final private component: `build/n64/level-runs/t2-water-wheel-final-20261119-2`.
It passes 25,913 player/angular/vitals states, 181,391 inventory counts and
155,478 target poses within their recorded tolerances, with both pad landings,
the earned WATKEY, actual TANK air recovery and wheel clearance. Two actual
17,666-byte in-ROM restores cover camera/body divergence and depleted air;
all 91 captures and audio pass. These are snapshots; T2 Pak capacity is open.
T2's final SW03 asset/save ID is `a5d6f6b7`; T1/T2X bundles stay unchanged.

Native observations distinguish camera globals from physical body pitch.
SW03 uses separate angular control, the observed entry angle, room-filtered
water, one oxygen charge per tick, immediate surface refill and gradual
drowning damage. Three bounded native windows pass with exact health, air
error below 0.000000001 and position error below 0.000075. The long contact/
surface-leveling failures remain retained and open in the evidence report.
Extending the same GASP waypoint also stalls below the roof in native; the
verified route's refill is at TANK. Do not restore instant-death exhaustion.

Final-kernel Temple AV `t1-surface-dive-av-20261119-2` passes all 26,529 states,
native order and **30.3650486 completed fps / 5,638,144-byte footprint**; all
four AV windows were inspected. The earned 13,852-byte Pak checkpoint from
`t1-surface-dive-pak-20261119-1` also loads/finishes with a fresh final-kernel
reader in `t1-surface-dive-pak-final-reader-20261119-1`, 2,529 exact states,
unchanged Pak bytes and four inspected captures. Save code/layout/T1 assets
are unchanged by the later SW03-only refinement. Baseline/menu/media proofs
are reused explicitly at that scope; all 66 tests pass.

The [earned body-appearance slice](evidence/N5/body-appearance/RESULT.md)
supersedes the dropped-action blocker. Reproduce with
`bash scripts/n64/appearance.sh <fresh-label>`; final private run is
`build/n64/level-runs/t2-body-appearance-final-20261119-1`. It passes 26,624
exact player states, 159,744 target rows, 186,368 inventory counts, two actual
17,672-byte activation snapshots, 45 inspected captures/audio and 68 tests.
Both zero-delay observed T2 profiles compile to ENABLE; other fades remain
unhandled. Only T2 events/save ID change (`672c3cfd`); fresh Temple/T2X bundles
match accepted hashes and their AV/Pak/media evidence is reused explicitly.

The [bound bull-ring rope slice](evidence/N5/bull-rope/RESULT.md) supersedes
that rope blocker. Reproduce with `bash scripts/n64/bull_rope.sh <fresh-label>`;
final private run `build/n64/level-runs/t2-bull-rope-final-20261119-3` passes
27,105 exact states/attachment velocities, both activation restores, an actual
17,666-byte attached ROM restore, release/door exit to SLIDE, all 66 verified
captures and audio. AC06 binds geometry/events/parent enable state; SV05 stays
unchanged. IDs now T2 `eac5ae5d`, T1 `ddb9f046`, T2X `6fd90909` unchanged.

Final Temple `t1-bull-rope-av-20261119-3` passes 26,529 exact states,
30.3648432 completed fps / 5,642,240-byte footprint and four inspected AV
captures. Current-asset earned Pak writer/reboot, final fresh 2,529-state
reader, controls/media, baseline and 71 tests pass. Exact reuse after the
horizontal-only analog/speed-limit refinements is recorded in the evidence.
Do not reuse the initial global-scan performance result: AV1 fails 21.3366 fps;
room/linked-room candidates restore the gate without changing trajectories.

The [CONVOY slice](evidence/N5/conveyors/RESULT.md) supersedes the missing-path
blocker. Branch `codex/n64-t2-conveyor`; reproduce with
`bash scripts/n64/conveyor.sh <fresh-label>`. Final private component
`build/n64/level-runs/t2-conveyor-final-20261119-3` passes 31,057 exact states,
14,820 platform poses, both earlier appearance/rope restores and an actual
17,666-byte moving ROM restore at tick 30,569, continuing through the last rail
and into SWITCHD. All 118 final images match the inspected preceding run;
audio counters and 74 tests pass. T2 ID is `78d03c25`; T1/T2X bundles and SV05
stay unchanged. Current Temple AV `t1-conveyor-av-20261119-1` passes 26,529
exact states, 30.3508619 completed fps / 5,646,336 bytes and four inspected
AV images. Fresh `t1-conveyor-pak-reader-20261119-1` passes 2,529 exact states
and four inspected images with an unchanged earned Pak. Baseline
`t1-conveyor-baseline-20261119-1` passes all seven ROMs/N3 5/5; prior media/
writer reuse scope and current audio counters are recorded in the evidence.

Fresh native `build/n64/ref/t2-native-conveyor-exit-20261119-1` boards/rides/
exits into SWITCHD through ordinary input. Reproduce
`bash scripts/n64/native_conveyor.sh <fresh-native-label>`; compare via
`n64/tools/check_conveyor_reference.py <native> <assets> <fresh-output>`.
Production C matches 13,776 poses within 0.000023 units / 0.000007639 matrix
error. The equal-radius capsule uses ten float32 additions per tick and the
authored BODY_ROTATION; unsupported profiles fail explicitly. Inactive path
clocks pause. Inactive descendants now recompose when a messaged parent moves,
fixing a late earned restore without changing the ordinary player trajectory.

The [normal T2 completion slice](evidence/N5/t2-completion/RESULT.md) now
passes the full fixture and source-authored T2DOWN exit in ares. Branch
`codex/n64-t2-completion`; reproduce:

```sh
bash scripts/n64/t2.sh <fresh-component-label>
bash scripts/n64/t2_av.sh <component-label> <fresh-av-label>
bash scripts/n64/t2_controls.sh <component-label> <fresh-controls-label>
bash scripts/n64/native_t2.sh <fresh-native-label>
```

Final component `build/n64/level-runs/t2-complete-cadence-20261119-2` passes
34,052 exact states, 18,924 lifecycle rows/all fourteen products, all earlier
earned states and a 17,666-byte mixed living/dead skull ROM restore at tick
31,888. All 162 capture contents match inspected images. The normal exit ends
with 18,500 points, 22 treasures, one life/two deaths and 0.0227 health.

Full `t2-complete-av-20261119-3` under the same level-runs directory completes
24,002 submitted frames at 30.5443354 fps / 5,531,648 bytes. The renderer now
accumulates dt toward the established 32 ms draw period, preserving 16 ms live
cadence while supporting T2's many 24/32 ms logic updates. Physics/input are
unchanged. The deliberately stopped old every-other-tick AV and initial linker
failure remain retained. The public workflow's fresh cadence run passes all
checkers after correcting printed-health precision/repeated-observation handling.

Current Temple `t1-t2-cadence-av-20261119-1` completes all 13,483 frames at
30.5160289 fps / 5,666,816 bytes, with 26,529 exact states. Both levels' four AV
windows are inspected. 79 tests and current controller/Pak/media checks pass.
Final T2 live menus/restart and the private interactive `t2-play.z64` are under
`build/n64/level-runs/t2-complete-controls-final-20261119-2`. The latest paused
wording fix does not run in AV replays; its exact reuse scope and baseline/
earned-Pak scope are recorded in the evidence.

Native `build/n64/ref/t2-native-complete-20261119-2` cleanly observes the
original exit at row 34,686, 17,500 points/21 treasures/one life and about 0.9065
health. `--accept-level-exit t2` explicitly reports a terminal trace after the
original engine stops requesting gameplay packets; it does not invent a STOP.
All campaign fields except wall elapsed_ms match the preceding native trace.
Combat/trajectory/collected-factory-reward and timing differences stay explicit.

The [compact earned-Pak slice](evidence/N5/sparse-pak/RESULT.md) now passes.
SV05 feature bit 8 omits positive-zero unused path clocks only for dense states
above the preserved 14,336-byte cap. T2 uses 11,706 bytes; small old dense
saves keep their bytes and old dense records remain readable. Reproduce:

```sh
bash scripts/n64/t2_pak.sh <full-component-label> <fresh-pak-label>
bash scripts/n64/t2_pak_av.sh <full-component-label> <fresh-av-label>
```

Final runs: `t2-sparse-pak-20261119-1` and `t2-sparse-pak-av-20261119-1`
under `build/n64/level-runs/`. The writer saves two generations while attached
to ENDOR rope 0 at input 26,847 and preserves 34,052 exact states. Newest and
corrupt-newest fallback fresh processes each preserve 7,205 exact states and
their Pak images; a 512-byte unrelated note survives every mode. All 38 PNGs
are verified. Save-inclusive AV completes all 24,002 frames at 30.4281368 fps /
5,634,048 bytes, with four inspected windows and clean audio. Synchronous
save pause (~2.82 seconds), local hitches and late combat backlog are explicit.
80 tests, a fresh current-code 2,529-state old Temple reader and four current
controller/media ROMs pass; all 23 Temple/UI images match inspected contents.
This is earned production-Pak-API proof; live T2 menu-earned saving retains
its separate pending status. Assets/IDs stay `78d03c25` / `ddb9f046` / `6fd90909`.

Continue FUNNEL axis-radial force next. Private authored-force inventory is
`build/n64/inventory/force-zones-campaign-20261119-1.json` (all RAT resources,
not verified level participation): 58 objects; three axis-radial acceleration
fields, two constant profiles and one falloff profile. The FUNNEL field is
still explicitly unsupported. Preserve native motion/fidelity differences.
Do not mutate an active run's source or staging.
Other authored requirements, all remaining campaign/alternate/bonus records,
assembled cartridge/progression/ending, secondary emulator/hardware and the
full N5 completion audit remain open.

The slice history below preserves prior measurements; the final completion
audit supersedes earlier pending-final-integration notes.

Previous slice: [directional strikes and authored recovery](evidence/N4/strike-response/RESULT.md),
source `72511cc`. The native audit matches 39 walking/six eagle pending
strengths within 0.00000006 and all 42 health applications: walking damage is
immediate when vulnerable; eagles take pending damage at authored HIT mode 1
(frame 10 at 20 fps). Three native Waterway recovery hits are discarded.
MR64CB01 loads controller coefficients, hurt flags, finite recovery and mode
cues separately from unchanged AC05/PT01 records. The full ares run preserves
26,421 exact rows, native room/score/kill/life order and SEEYA/12,700 with two
hats and eight treasures. All 76 combat records and 162 sampled draw matrices
match; six death images and completion are present. Twelve SV05 host checkpoints
restore pending hits and all joint/draw frames exactly (13,462 bytes).
Thirty-five tests, fourteen deterministic bundles and all seven baseline ROMs
pass (N3 5/5, host 63/125); guard/gem, feather/fire and attachment regressions
pass. The short walk retains a 45.958-ms outlier. Final SV05 Pak/reboot and
integrated AV/performance remain open. Diagnostic logic averages 10.679 ms
with 69.068-ms spikes. Strike contact/impulse proxies and AI role/navigation
choices remain approximate; the evidence distinguishes those limits.

The [native KIP curves and clip transitions](evidence/N4/native-animation/RESULT.md)
previously corrected quaternion control signs and added 0.3-second clip
blending. All 69,435 sampled native joints including transitions match
within 0.0000012 across 35 clips. The source clip/frame and elapsed blend
persist alongside the new pending-hit fields in SV05.

The preceding [per-part death depth](evidence/N4/body-depth/RESULT.md) matches
all nine native initial thresholds and the part pulse, retaining unscaled
physical frames and attachments. Source `c3d4d53` and `01d5642` records its
native/ROM matrix and capture proofs.

The previous [factory sounds and lineage caches](evidence/N4/factory-sounds/RESULT.md)
match all 22 native recipes, 32 portable attempts and three audible products.
Original global RNG/PCM identity is not claimed. Guard replacement closes old
voices, clears object/animation caches, and distant loops retry on approach.

The preceding [feather slice](evidence/N4/feather-factories/RESULT.md) passes:
39 births/expirations, peak 22 and exact portable state/particle replay. It
corrects OBJSTR vector two to launch and vector four to spin; the gem starts
at zero velocity and rises through contact response. Default actor children
use the first model part, including body offset. Later contact/AI differences
remain explicit. `MR64SV03` persists orientation/contact caches and particle
emitter clocks/RNG; eight host checkpoints preserve the full route/frames.
Active two-second particles and all sound clocks/voices are transient on load.
Actual final-version Pak/reboot and integrated AV/profile/restart remain open.

Use `n4_depth_temple` to reproduce the complete combat, draw-matrix and image
audit. Further gameplay work is N5 and requires the new go-ahead above.

The complete route uses a verified key/dt opening through tick 10,000,
then feedback controls. `temple.sh`, `pak.sh` and `factory.sh` prepare its
private cache automatically. `factory_opening.sh` can regenerate it from
isolated source at `b64749e` and the disc/native traces; regeneration matches
SHA-256 `463c6ff88f22acfe65ac4cb47e385c6e75d21f8de40302ad6302e021c8907947`.
No historical private replay is required on a fresh Mac. Native AI navigation
and strike damage/phase remain approximate; see the evidence.

Latest slices: [full Temple replay in ROM](evidence/N4/rom-actors/RESULT.md)
and [KIP playback](evidence/N4/kip-playback/RESULT.md), followed by
[contact damage, hats and regeneration](evidence/N4/damage-respawn/RESULT.md)
and [HUD, controller loop and restart](evidence/N4/hud-liveplay/RESULT.md),
then [room music and loop captures](evidence/N4/room-music/RESULT.md) and
[nested animation programs](evidence/N4/animation-programs/RESULT.md), then
[script-bound effects](evidence/N4/sound-effects/RESULT.md) and
[Controller Pak progress](evidence/N4/controller-pak/RESULT.md) and
[profiling/paired audiovisual windows](evidence/N4/profiling-av/RESULT.md), then
[named room objects and the native census](evidence/N4/named-objects/RESULT.md), then
[initial torchbearer controllers](evidence/N4/torch-controllers/RESULT.md), then
[shared object/joint poses and body frames](evidence/N4/attachment-poses/RESULT.md), then
[moving flame damage and defense](evidence/N4/fire-damage/RESULT.md), then
[gameplay factory lifecycles](evidence/N4/factory-lifecycle/RESULT.md).
The ROM reaches SEEYA state 4 with the native 12,700 points. All 25,458
state rows matched in the first integration proof; the current 26,421 rows
include authored death/recovery delays and native 3 → 2 hat loss/regeneration. Room, score, life and kill
ordering matches the native run. Shared math and a centred, held-jump
eye-gate approach make open-loop controller replay work. The completed
step 5 below links the final fidelity and subsystem proofs.
The named golden DRUM pearl fixes the 83/84 discrepancy: the initial census
now matches native in every room (429 objects excluding PLAYER, seven
enemies and 84 treasures). The 99-pickup ROM preserves the complete route
and displays the corrected HUD total. The controller audit also finds nine
controllers despite seven IS_ENEMY objects: two scared torchbearers now run
and retreat in the passive probe without injury. Their 1,251-row probe and the full 25,785-row
replay pass exact host/ROM parity; native retreat paths differ. Sixteen-byte
IDs distinguish the second torchbearer. KIP's authored indices now bind the
variant weapon part, with zero unmatched tracks and 5,340 sampler poses.
The shared pose graph now follows actor roots and BODY_SUBOBJECT_BODY_PART
joints; BODY_ROTATION/OFFSET are loaded separately from the physical anchor.
Both initial native torch flame matrices/positions agree within 0.0000034
units, all 21 sampled host/ROM attachment matrices agree, and the full
25,785-row run remains exact. Seven host snapshot checkpoints restore every
derived body transform. Moving fire now applies its authored oriented-box
rate at ten physics substeps; the 954-row contact proof agrees on 60 samples
and 0.0144 health lost. Native fire quanta agree within one substep and show
a separate 0.1 defensive attack, correcting the earlier blanket attack
restriction. Twenty-eight tests pass. Recursive child removal and gameplay factory
replacements, feathers and body-depth death rendering now pass. Before these corrections, the synchronized
`n4_av` proof measured a 30.7578 fps full-run average, retaining four real
PNG/AI windows without
transmitting them during play. `bash scripts/n64/temple.sh <fresh-label> n4_av`
reproduces it. Indexed pickup sound bindings reduce effects CPU cost by
1.7 ms/tick. The conservative recorder-inclusive memory bound is 6,559,744
bytes; RSP activity is sampled and RDP completion is a pipeline latency bound.
The 7.938-second sampled deadline backlog and local hitches remain explicit;
this is not an every-room sustained-frame-rate claim. Repeat the AV proof
with the final integrated assets during the completion audit. See N64_PROFILING.

Controller Pak saves pass: L/R in the pause menu save/load
versioned, checksummed progress through the real filesystem. The 11,017-byte
boss checkpoint survives a process reboot; all 1,785 remaining rows match.
`bash scripts/n64/pak.sh <fresh-label>` reproduces the complete save/reset/load
and persisted reboot proof. Two owned notes preserve the previous valid
generation; missing/full/corrupt-payload cases and another note's preservation
pass in private synthetic media fixtures. See N64_SAVES. Room music passes: ten
Temple tracks stream from WAV64 and all thirteen route requests match.
Automatic ULC loops saturated isolated samples; scheduled finite playback
on mixer events fixes that while keeping ~31 fps. Opus was slower than the
target. `bash scripts/n64/music.sh <fresh-label>` checks the opening PCM;
append `DANGER1.XMI 25.6 16` for the explicitly synthetic loop-seam fixture.
`MR64_VIDEO_SYNC=1` checks synchronized live pacing; the solo 25.6-second
probe advances with wall time. See N64_AUDIO and the evidence for byte
budgets, the whole-disc music size audit and failed experiments.
The interactive ROM
is `n4_play`; controls are in INPUTS. The synthetic `n4_controls` probe
checks the live pad mapping, pause, resume, restart and emulated pacing.
`bash scripts/n64/temple.sh <fresh-label> n4_restart` replays to the boss
checkpoint, resets the run, then verifies the entire route again. Physical
controller input is separate: UI-automated keys did not reach ares's
polled keyboard state. `n4_walk` has a 45.122 ms outlier in the latest fire-zone
baseline; review local performance in the final audit.
KIP poses now use nested controller definitions, zero-rate sleep/stand poses,
movement-based rates, timed defaults and finite repeats. The role adapter still approximates original AI role choices and random
choices. Native local-curve sampling and clip blending now pass; exact AI
selection timing remains separate.
Effects pass isolated PCM/pitched/MIDI captures, the full route's fifteen
pickup cue bindings, and exact gameplay/native event checks. Keep ULC and
VADPCM effects on separate channel classes: reuse asserted after Gog in the
first run. The fresh split and committed final runs pass. The full-disc PCM
audit is 12.85 MB of the revised 14 MB allocation. The later profiling
slice measures effects at 0.672 ms/tick after indexing
pickup bindings; initial audio priming and local frame spikes remain.
See N64_AUDIO and N64_PROFILING.

Historical host-only slice (superseded by the ROM proofs above): PR #14
(`codex/n64-n4-route`, merged as 897442e) carried the rest
of the Temple route in the host simulator. that version of `fixtures.temple_n64` finished
Temple and fell into SEEYA after 26,384 ticks with 10,200 points. The
native reference run (`build/n64/ref/temple-full-2`) reaches SEEYA at tick
26,097 with 12,700 points. At that point the ROM only walked Temple’s rooms;
enemies, pickups and ropes were still host-only. They are now integrated
and verified in the ROM as described above.

That PR added:

- per-instance room masks from `objects.bin` (ADDITIONAL_ACTIVE_ROOMS), so
  bodies run whenever any room in their mask is seen;
- walkers that run only in seen rooms, lurk after `NUM_BITES_HI` bites and
  close in at `min(walk, run)`;
- `actors.bin` format `MR64AC02` (80-byte actors, plus pickups and ropes);
- ropes: capture, climb at 3.33 units/s, inverted turn keys, jump release
  with a 3.8 units/s push, and a `locomotion` campaign column;
- drum skins (`NEWDRUM*` textures, `TRI_DRUM`) bouncing Max at 15 units/s,
  as measured natively;
- `GAME BOSS_SAVE` checkpoints, controller `WAKE_UP` messages (wakes Gog),
  skipping disabled force zones, and wall touch plates;
- the `temple_n64` route methods for the cavern skulls, Waterway floats, the
  high bridge hammer and the finish after Gog.

## Completed N4 steps and reproduction order

Work on a new `codex/n64-*` branch for each slice, and open and merge a PR
when `check.sh` passes.

1. Set up and verify as above (on this Mac, just run `check.sh`).
2. **Passed:** nested pickups, invisible parent frames and the SEEYA GAME
   ender. The host reaches state 4 at tick 26,169 with 12,700 points and
   matches all 28 room transitions, 14 score changes and four kills in
   order. See [the evidence](evidence/N4/nested-pickups/RESULT.md) and
   `n64/tools/check_campaign.py`. `check.sh nested-pickups` passed.
3. **Passed in the integration ROM `n4_temple`:** actors, portals,
   pickups, ropes and checkpoints are loaded and simulated, and live actor
   poses are drawn. `n4_walk` remains the shorter baseline regression.
4. **Passed:** open-loop replay works with shared math and
   `-ffp-contract=off`. Run `bash scripts/n64/temple.sh <fresh-label>`;
   it converts, generates and verifies the host controller replay, builds
   `n4_temple`, runs ares, extracts CSVs and verifies exact host/ROM state
   parity plus native event ordering. Outputs go in
   `build/n64/campaign/<fresh-label>/`. The first target-specific-math
   replay failed at tick 1,481; see the evidence rather than retrying it.
5. **Passed:** residency, undefined DEATH-role retention, final AV/baseline
   and completion audit above. Directional strike operators, finite
   recovery and delayed eagle damage now pass native response/phase audits
   and actual host/ROM combat records; contact and AI limits remain explicit.
   Per-part death rendering passes native callbacks and actual draw matrices; reproduce with
   `bash scripts/n64/temple.sh <fresh-label> n4_depth_temple`.
   Factory sounds/chance/cache reset pass through `n4_factory_sounds`;
   bounded feathers pass through `scripts/n64/particles.sh`.
   The three death-produced gameplay products already pass: use
   `bash scripts/n64/factory.sh guard <fresh-label>` and
   `bash scripts/n64/factory.sh gem <fresh-label>`. They validate lineage
   generations, recursive child removal and new physical pickup collection.
   The initial census is still 429 objects, seven enemies and 84 treasures;
   the dormant gem is excluded from it and the HUD total. The final AI review
   retains the explicit navigation/role and contact approximations.
   Actor/attachment poses now share portable code and follow the actor's
   current root and model joints. Authored body rotation/offset matches both
   native initial flames; default animated-actor factory children follow the
   first model part, including BODY_OFFSET. Damage zones apply their rates at
   each player
   substep through MR64EV03; fire inheritance strips the parent's visual
   scale. `bash scripts/n64/fire.sh <fresh-label>` reproduces actual contact.
   The native gem constructor starts at zero velocity. Floor penetration
   response supplies its rise; OBJSTR's fourth vector is angular velocity. The
   two initial non-enemy torch controllers and
   all weapon tracks now load; their nav paths remain approximate.
   `poses_step` freezes unseen driven frames, matching the existing actor/
   animation visibility rules, but finishes a changed root that crosses the
   last visible portal. `bodies_refresh` forces all derived frames after a
   load; actual final SV05 Pak/reboot and final AV pass.
   Full-run profiling and four paired audiovisual windows pass, with the
   explicit latency/measurement limits in N64_PROFILING. Review local hitches
   during the final performance audit. Final secondary checks are recorded in
   [their evidence](evidence/N4/secondary-final/RESULT.md): ParaLLEl CPU/backend
   failures, Mupen no retained frame and no established official macOS simple64
   build. They are not compatibility passes.
6. **Passed:** N4 evidence, TEST_MATRIX, STATUS, physics/actor notes and
   section 7 completion audit are current and merged under the milestone
   policy. Stop here. N5 needs a new go-ahead from Chris.

## Useful commands

Simulator run of the N64 route (from `scripts/`):

```sh
MR64_ENTITY_NAMES=SOUTHBRIDGE,NORTHBRIDGE python3 ../n64/tools/sim_feedback.py \
  fixtures.temple_n64 ../build/n64/fb-temple_n64.bin \
  --trace ../build/n64/fb-temple_n64.csv --entities /tmp/ents.csv \
  --dt-from ../build/n64/ref/temple-complete-1/campaign.csv
```

Re-converting Temple: `bash scripts/n64/assets.sh t1` replaces the previous
private converter output (guarded by its manifest) and restages DragonFS.
Use a fresh label for each proof run.

Run the `scripts/n64` scripts with `bash`; `env.sh` is bash-only.

## Native references

These come from the native Mac build and live in `build/n64/ref/`. The
handoff archive holds their traces and logs (without frame dumps). To remake
them:

- `t1-replay-1` (used by `check.sh`, `segments.py` and `assets.sh`):
  `scripts/verify_native_replays.py build/n64/ref/t1-replay-1 --case t1`.
- `temple-full-2`, the complete Temple run (SEEYA, 12,700 points, tick
  26,097) and the event-order reference for the final proof:
  `MONTE_ENTITY_ANONYMOUS_ROOM=JEFFER,EXIT,PLACE,TOJAG scripts/verify_native_feedback.py build/n64/ref/temple-full-2 --route scripts/fixtures/temple_complete.py --entity-ids 'PLAYER,EAGLEX*,WATGEO,GOG,JEFFRAT,SOUTHBRIDGE,NORTHBRIDGE,DRUMRAT' --clock-step 8 --seconds 400`.
- `temple-complete-1`, `vis-tc`, `slab-tc` and `drum-*` were made the same way
  with shorter routes; `drum-6` measured the 14.9 units/s drum bounce.

`--entity-ids` must include every ID the route fights or watches, or the
route fails.

The rules hold: game data, ROMs, traces and decompiler output stay in
`build/` and `local/`; engine code is written from observed behavior.
