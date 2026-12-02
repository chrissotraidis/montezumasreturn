# Verification matrix

Ares completed the standalone Temple cartridge with 84/84 treasures. All 165 sampled states and 83 pickup inputs matched the host. The results screen showed 65,450 points, and Play Again restarted Temple. Gopher64 also earned the assembled BOUNCE round, collected 20/20, saved in Cat Caves and reopened BOUNCE from a cold Pak load. [Perfect Temple route and results](evidence/N5/earned-bonus-map/RESULT.md#all-84-temple-treasures-from-new-game)

## Current N64 checks

| Scope | Verified | Open |
| --- | --- | --- |
| Android walking render trial | 601 frame fingerprints match the previous renderer. The campaign walk measured 23.78 fps. The extracted source reproduced the Android download byte for byte. [Pacing](evidence/N64_DEMO/temple-interface/RESULT.md#temple-walking-and-stationary-render-pacing-on-android) | 30 fps in the cave, M64Plus FZ startup and physical phone/Kishi play |
| Standalone Temple | Ordinary controls through Play Again, four gameplay captures and stereo windows, 49 menu images, fresh-process saves on Gopher64 and ares. Production Pak copies moved both ways between Gopher64 and RetroArch. [Temple review](evidence/N5/temple-palette-scale/RESULT.md#shared-directional-beams-on-temple) | Boss interval below 30 fps and physical controller, display, speaker and Pak checks |
| Main campaign | New Game through all nine stages, normal-entry Lair and all 1,530 ending pictures on two emulators. A separate ares run earned every Temple treasure and returned to the final map with all 1,763 checkpoints matched. [Perfect Temple through ending](evidence/N5/live-campaign-chain/RESULT.md#perfect-temple-through-the-ending-and-final-map) [Campaign run](evidence/N5/live-campaign-chain/RESULT.md#independent-new-game-through-the-ending-in-ares) | Full-route memory peaks, local timing and broader native fidelity |
| Bonuses | Nine perfect clears from round entrances on both emulators. Gopher64 earned the Dragonfly bonus and its 107 treasures in the same New Game. [Earned bonus](evidence/N5/earned-bonus-map/RESULT.md#dragonfly-bonus-earned-from-new-game) | Eight further uninterrupted stage-to-bonus unlocks |
| Alternate maps and saves | Nine direct alternate exits. Earned Temple and cleared Cat map entrances, original Temple counters, legacy and new cold saves. [Pak and map checks](evidence/N5/alternate-exits/RESULT.md#enemy-counters-at-an-earned-checkpoint-and-after-cold-load) | Remaining cartridge map entrances and physical media |
| Release preparation | Audited source archive rebuilt both byte orders of the 27-layout campaign and passed 228 tests. [Source receipt](LEGAL_AND_RELEASE.md#source-rebuild-of-the-27-layout-campaign) | General release approval and remaining N5 acceptance checks |

## Earlier verification runs

Ares and Gopher64 both completed the nine default stages from one uninterrupted New Game. The 369,027 inputs matched the independent host at all 1,490 samples, and all 18 entry and exit framebuffers matched between emulators. Both played the full ending and returned to the ninth map slot. [Independent ares campaign](evidence/N5/live-campaign-chain/RESULT.md#independent-new-game-through-the-ending-in-ares)

The full Halls ares replay passes all four AV windows against fresh original audio. DROPIN and the early WSTART fall are silent on both systems. The original landing and all three later cartridge windows are audible. [Halls audio](evidence/N5/halls-throw-timing/RESULT.md#original-halls-opening-audio)

Gopher64 collected 31/48 in Bonus 8 across both rotating drums. The clock expired with 15,500 points, one hat and zero deaths. The original Mac engine independently earned the first three pearls. [Roller crossing](evidence/N5/bonus-stages/RESULT.md#bonus-8-crossing-of-both-drums)

All nine X layouts have direct cartridge exit evidence. Gopher64 completed the six Temple, Cat, Lair, Monkey, Rat and Halls alternates with exact host traces and 24 framebuffer and stereo windows. CHRISTX averaged 26.11 fps. Ordinary campaign selection of these layouts remains unverified. [Alternate exits](evidence/N5/alternate-exits/RESULT.md)

Gopher64 v1.2.2 completed all nine default stages in one 8 MiB New Game session. All 1,490 sampled states matched across 369,027 ordinary inputs. The cartridge played all 1,530 ending pictures, restored the earned Halls results and returned to the ninth map slot. [Uninterrupted campaign](evidence/N5/live-campaign-chain/RESULT.md#new-game-through-the-ending-in-gopher64)

The native Cat Caves entrance is silent for the first two seconds and audible after landing. The normal ares prefix, full ares route and a fresh Gopher64 fall pass that audio and framebuffer check. [Cat opening audio](evidence/N5/light-contributions/RESULT.md#cat-caves-audio-before-and-after-landing)

The standalone Temple review in `build/n64/review/temple-prewarmed-20261129/` completes the full reference route at 31.03 fps in ares and 31.18 fps in Gopher64. The boss-room low remains below 30. Its ordinary controller route, frontend captures, stereo checks and cold Pak restore passed. [Temple timing and review](evidence/N5/temple-palette-scale/RESULT.md#reusing-validated-room-vertices)

Eight of the nine timed bonuses now have perfect Gopher64 collections. TRAP collected 58/58 for 33,500 points on Gopher64 and the native Mac reference using the same controller. Bonus 8 has an eleven-pearl cartridge route. [Bonus evidence](evidence/N5/bonus-stages/RESULT.md#both-trapezes-and-the-trap-finish)

The assembled ending now plays from earned Halls through results and the ninth map slot with zero ares cache-coherence warnings. Two production builds matched and the new cartridge passed a cold Pak restore. [Ending evidence](evidence/N5/ending/RESULT.md#coherent-ending-playback-from-the-earned-halls-exit)

Bonus 8 now places all 48 collectibles on their moving drums and applies the authored ice and lethal lava. An earlier ordinary cartridge route collected eleven pearls. The native reference and cartridge also both lost the initial hat after sliding into the lava. [Roller and lava evidence](evidence/N5/bonus-stages/RESULT.md#bonus-8-roller-contacts-and-lava)

Ares and Gopher64 both completed four consecutive normal stages from New Game and entered playable Monkey Madness. A separate earned Monkey Pak run continued through the four remaining stages, all 1,530 ending pictures and the ninth map location. Its 645 sampled gameplay states matched. [Campaign evidence](evidence/N5/live-campaign-chain/RESULT.md#independent-four-stage-run-and-earned-monkey-to-ending-run) · [Standalone Temple compatibility](evidence/N64_DEMO/parallel-temple/RESULT.md)

One new-game cartridge boot now completes Temple, Cat Caves and Lair through their ordinary results and maps, then reaches playable Dragonfly. It consumed 118,208 controller inputs and matched all 477 sampled host states. [Three-stage cartridge run](evidence/N5/live-campaign-chain/RESULT.md)

The assembled ROM also played the entire normal Lair from the earned Cat map. All 47,863 ordinary fixed-clock inputs matched the host through UNDONE, followed by the results, map and movement in WENTER. [Continuous Lair evidence](evidence/N5/live-lair/RESULT.md)

The assembled cartridge accepts an earned Lair clear, opens Dragonfly from the map and saves and restores playable WENTER. A flushed 32 KiB Controller Pak retained the original 14,243-byte Lair note alongside the new 13,608-byte Dragonfly note. [Lair-to-Dragonfly cartridge evidence](evidence/N5/lair-dragonfly-transfer/RESULT.md)

The normal playable campaign cartridge now carries the full finale. A playback diagnostic using the identical DragonFS presented all 1,530 frames with synchronized stereo sound. The normal Halls exit remains open. [Finale cartridge evidence](evidence/N5/ending/RESULT.md#finale-in-the-normal-playable-cartridge)

The Temple controller now accepts movement and a new attack while the menu button is still held. The cartridge regression reproduces the old input loss and covers the corrected return from Pause, one Pak save and two exact restores. The assembled Cat-to-Lair handoff retains its earned exit and matches the host through the first turn and pause. [Controller evidence](evidence/N64_DEMO/resume-controls/RESULT.md)

**Current Temple cartridge.** The private bundle is in `build/n64/review/temple-in-game-20261128/`. During gameplay the HUD shows hats, health, score and treasure. A recent hit leaves a short trail on the meter, and pickup feedback keeps the new treasure total visible. The cartridge completed Temple at 30.39 fps. Four actual gameplay captures are beside the ZIP in `gameplay.png`. [In-game HUD evidence](evidence/N64_DEMO/temple-interface/RESULT.md#in-game-health-lives-and-collection)

Normal Aztec Circus supplies the eighth verified default campaign exit. It finished with 18,500 points and 39,639 matching host states at 31.10 fps overall. The alternate also cleared. Halls remains the last default exit to verify on cartridge. [Circus results](evidence/N5/circus-finish/RESULT.md#verified-full-cartridge-runs)

Normal Dragonfly supplied the seventh exit. The cartridge reached WATEND with 32,500 points and matched 46,730 host states. Normal Dragonfly averaged 28.26 fps and clipped two samples. The alternate reached WATENDX at 31.28 fps with clean audio. [Dragonfly cartridge results](evidence/N5/dragonfly-water/RESULT.md#completed-cartridge-routes)

**First assembled transfer.** The cartridge matched all 55 sampled Temple states from 27,246 ordinary controller inputs, opened the earned map, and accepted turning, walking, pause and resume in Cat Caves. The independent host matched four Cat control transitions and the final resumed state. Seventeen stage asset sets passed the MIPS filesystem check. Physical console testing remains pending. [Transfer evidence](evidence/N5/temple-cat-transfer/RESULT.md)

**Bonus-stage cartridge checks.** All nine archives convert and reach a normal-start terminal outcome in ares. Bonuses 1 and 5 also earn perfect collection. The integrated Temple frontend retains all 42 reviewed frames and both Pak restores. [Detailed checks](evidence/N5/bonus-stages/RESULT.md)

**Temple rapid-pickup candidate.** The private playable bundle is in `build/n64/review/temple-burst-20261128/`. The revised HUD shows the five-pickup run in DRUM, then restores the level total. The full Temple route passed at 30.56 fps. All 48 menu captures, the Pak save and both restores matched the stick-navigation build. [Cartridge evidence and hashes](evidence/N64_DEMO/temple-interface/RESULT.md)

**Earlier on 28 November.** Rat Race supplied the fifth verified normal exit. Rat Race reaches the boss, earns its 5,000-point award and exits through RATEND with 26,833 matching host/cartridge states. Its 29.79 fps average misses the 30 fps target. Lair previously reached its normal exit with 19,200 points at 28.96 fps. [Rat Race cartridge evidence](evidence/N5/rat-race-lift/RESULT.md) · [Lair evidence](evidence/N5/lair-mine-timing/RESULT.md)

**Temple HUD and menu upload cost reduced.** All 42 frontend views and Pak checks pass. The HUD background takes 274 µs through RDP completion in the scoped test, down from 949.5 µs. [Timing and ROM evidence](evidence/N64_DEMO/hud-uploads/RESULT.md).

**27 November — standalone Temple cartridge.** Both ROM byte orders build. The little-endian image boots directly in ares and plays through the opening in stock Gopher64, including a Controller Pak save and fresh-process load. Physical console and wider emulator checks remain open. [Cartridge evidence](evidence/N64_DEMO/cartridge/RESULT.md).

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

**Texture prewarm/command reuse passes its scoped gates.** All 107 host
tests, seven baselines, expanded GPU command comparison, controls/media,
full Temple AV and both route replays pass. All 775 route captures and 61
same-state render pairs match exactly; the latter expose no background.
Current/legacy/camera-format Pak continuations pass. Production Temple:
31.258221 completed fps / 6,395,904 bytes, worst draw 44.850 ms. T2 component
and semantic mixed-boss host restore pass; full T2 AV/Pak passes at 30.748455 fps / 6,227,968 bytes. Fresh-process
newest/fallback readers each match 7,080 states and preserve unrelated media.
Candidate 15 now packages this source. See [scoped evidence](evidence/N5/temple-floor-and-hitch/RESULT.md).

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

| Capability | macOS ARM64 | iPadOS | iOS |
| --- | --- | --- | --- |
| AOT retail initialization and original input | PASS — original CD check, DirectInput/DirectDraw, game menus | NOT RUN | NOT RUN |
| Retail archives and original simulation | PASS — all nine main stages and all nine bonus stages start and render | NOT RUN | NOT RUN |
| Original renderer and camera | PASS — windowed framebuffer, HUD, movement and camera changes | NOT RUN | NOT RUN |
| Movement, jump, collision, interaction and restart | PASS — full routes through all nine original stage layouts, including swimming, ropes, moving decks, switches, timed gates, boss combat and checkpoint respawn | NOT RUN | NOT RUN |
| Gameplay clock | PASS — native live stage time matches wall time; retail recording timing retained | NOT RUN | NOT RUN |
| Effects, music and cinematics | PASS — original sequenced music, PCM effects, opening films and the complete earned finale; all 39 retail Smacker files decoded in the adapter probe | NOT RUN | NOT RUN |
| Clean shutdown | PASS — original game handled close and exited through ExitProcess | NOT RUN | NOT RUN |
| Player profiles | PASS — original menus create and reload a save byte-identical to the Windows reference | NOT RUN | NOT RUN |
| Campaign progression and complete playthrough | PASS — nine original finishes from a fresh profile with exact save handoffs and 1,530 finale frames | NOT RUN | NOT RUN |
| Clean checkout rebuild | PASS — `98c482b` rebuilt the ARM64 app and passed Temple controls and save reload with the pinned input | NOT RUN | NOT RUN |

macOS runs on Apple Silicon, macOS 27.2 (26B123), on the U.S. V1.29W
input identified in [INPUTS](INPUTS.md). See [native evidence](evidence/native-aot/RESULT.md),
[Temple controls](evidence/M6/native-temple/RESULT.md) and the
[coverage smoke](evidence/M7/retail-level-smoke/RESULT.md).
See [live timing](evidence/M6/live-timing/RESULT.md) for the original physics
time clamp and its verification on the native host, and the
[earned campaign chain](evidence/M7/campaign-chain/RESULT.md) for the
original finishes and exact save handoffs. The separate
[progression diagnostic](evidence/M7/native-progression/RESULT.md)
exercises the original finale after an injected finish action.
The [reference run](GAME_BEHAVIOR.md) and asset preview are separate evidence.

The mobile columns above track **physical devices**. The
[Balanced view and Start checks](evidence/M10/balanced-mobile-view/RESULT.md)
cover the current mobile display and menu on Simulator. The
[iPhone simulator run](evidence/M8/ios-simulator/RESULT.md) separately passed
the Files import, opening playback, original Temple entry, and touch
movement, turning, jumping, and pause. The
[retail level-entry checks](evidence/M11/ios-simulator-levels/RESULT.md)
passed all nine main and nine bonus stages in both simulator apps. Live gameplay
survived backgrounding and resumed with working touch on both iPhone and
[iPad simulator](evidence/M8/ios-simulator/IPAD_TEMPLE.md). The iPhone
Simulator also passed the touch-only
[moving slab crossing](evidence/M10/ios-rocking-slab/RESULT.md) and
[air kick against Gog](evidence/M10/ios-gog-touch/RESULT.md). The original
[Temple bonus](evidence/M11/ios-temple-bonus/RESULT.md) timed out and accepted
both restart choices from a test save with the bonus already unlocked. The private
campaign verifier passed all nine original stages and the 1,530-frame
finale on both [iPhone](evidence/M11/ios-simulator-campaign/RESULT.md) and
[iPad Simulator](evidence/M11/ipad-simulator-campaign/RESULT.md), with
identical gameplay state and saves to macOS. A
[clean mobile rebuild](evidence/M11/ios-clean-install/RESULT.md) reproduced
both packages and ran the first-launch flow on a fresh iPhone Simulator.
The app has yet to run on physical hardware.

## N64 ROM

Temple source isolation passes on 20 November: [independent evidence](evidence/N5/temple-source/RESULT.md).
All 84 host tests; seven baseline ROMs; clipping/model/HUD regressions;
early/steady 31.217288 / 31.264653 fps; current controls/media; full 26,529-state
replay, 31.258235 completed fps and 5,789,696-byte footprint pass. The synthetic
N64 FPU sphere/triangle differential has 262,144 cases and zero mismatches.
The 44.826-ms transition hitch, owner feedback and full-game N5 remain open.


Evidence for [the N64 goal loop](N64_GOAL_LOOP.md). Emulator results only;
no real hardware.

| Capability | ares | simple64 | RetroArch ParaLLEl |
| --- | --- | --- | --- |
| Toolchain, boot and harness (N0) | PASS — [Tiny3D test ROM](evidence/N0/toolchain-triangle/RESULT.md) | NO MAC BUILD | PARTIAL — boots, banded image ([N2](evidence/N2/temple-walk/RESULT.md#secondary-emulators)) |
| Temple converted and drawn (N1) | PASS — [34 rooms from the disc](evidence/N1/temple-convert/RESULT.md) | NO MAC BUILD | PARTIAL — boots, banded image |
| Temple room drawing precision (N5 polish component) | PASS — [104 tests; 201 consecutive old/new views close four DRIGHT openings; 26,529/21,922 matching main/secret states; 529/246 inspected images; old/current Pak readers; 31.258333 fps / 6,273,024 bytes](evidence/N5/room-precision/RESULT.md); TREASURE, local hitches and owner acceptance remain open | NOT RUN | NOT RUN |
| Spikes 'n' Skulls static viewer (`t2`, N5) | PASS — [47 rooms loaded and eight retained frames from four native camera poses](N64_RESUME.md#n5-initial-t2-viewer) | NOT RUN | NOT RUN |
| N5 source/record coverage | INVENTORIED — [18 archives/28 records; parser gaps and runtime requirements explicit](N64_N5_COVERAGE.md) | NOT RUN | NOT RUN |
| Archive-based level selection (N5) | PASS — [fresh T2 export/ROM and eight pixel-identical viewer captures](evidence/N5/level-selection/RESULT.md) | NOT RUN | NOT RUN |
| T2 bounded gameplay factories (N5 component) | PASS — [T2/T2X conversion, fourteen T2X products, controller-driven alternate exit, 3,223 portable states/18,541 lifecycle rows and six host restores](evidence/N5/factory-pools/RESULT.md); native motion/score differences and normal T2 progression remain open | NOT RUN | NOT RUN |
| T2 normal-start swimming opening (N5 component) | PASS — [both WORKS buttons, 2,371 portable swimming rows, 11,855 target rows, six host restores and eight captures](evidence/N5/swimming/RESULT.md); onward traversal is checked below; fluid fidelity and T2 Pak capacity remain open | NOT RUN | NOT RUN |
| T2 BENDER submerged passage (N5 component) | PASS — [normal start to BEACH, 3,704 portable states, 428 submerged BENDER rows, six host restores and eleven captures](evidence/N5/submerged-passages/RESULT.md); native surface/air differences and BEACH shallows remain open | NOT RUN | NOT RUN |
| T2 normal-water buoyancy and dry BEACH/platform (N5 component) | PASS — [three bounded native windows within 0.001 units; normal start to BALL, 5,207 portable states, six restores and fourteen captures](evidence/N5/surface-buoyancy/RESULT.md); later underwater re-entry and BOPPER bumpers remain open | NOT RUN | NOT RUN |
| T2 triangular bumpers (N5 component) | PASS — [normal start to LILINK, 6,123 exact portable states, four pads/eight cues, actual ROM restore, 21 inspected captures; four native windows within 0.000080 units](evidence/N5/bumpers/RESULT.md); moving BOOJUMP, texture animation and complete T2 remain open | NOT RUN | NOT RUN |
| T2 inventory-conditioned lock (N5 component) | PASS — [normal start through SKEY/return to MZENTER; 10,404 exact portable states, 72,828 inventory rows, actual earned-key restore and door opening, 19 inspected captures](evidence/N5/inventory/RESULT.md); inventory UI and complete T2 remain open; observed appearances verified below | NOT RUN | NOT RUN |
| T2 authored nonsolid faces/WELL ascent (N5 component) | PASS — [normal start through WELL/HDKEY1 and return to dry DUH, 10,919 exact portable states, 76,433 inventory rows, 22 inspected captures; native key collection passes with score/timing differences](evidence/N5/well-passage/RESULT.md); passive-return fidelity and BOOJUMP remain open | NOT RUN | NOT RUN |
| T2 mixed model faces/rotating-pad contacts (N5 component) | PASS — [normal start to HDKEE, 12,151 exact portable states, 3,288 path poses, actual airborne restore, 37 inspected captures; native pad route passes with score/timing differences](evidence/N5/mixed-model-faces/RESULT.md); moving bumper activation remains open; guard support is verified below | NOT RUN | NOT RUN |
| T2 grounded walker support/HDKEE combat (N5 component) | PASS — [normal start through guard defeat, second hidden key and bar return; 16,322 exact player states and matching guard rows, 114,254 inventory counts, mid-fight ROM restore, 38 inspected captures; Temple 26,321-state regression passes](evidence/N5/walker-support/RESULT.md); native AI/damage differences, FUNNEL return and full N5 remain open | NOT RUN | NOT RUN |
| Wrapped object/Temple drum/FUNNEL return bumpers (N5 component) | PASS — [normal start to MCEAST, 16,557 exact player states, 87,621 bumper rows/nine cues, airborne restore and 57 inspected captures; Temple 26,529-state writer/2,529-state Pak reboot, current-asset controls/media pass](evidence/N5/wrapped-bumpers/RESULT.md); full T2 and N5 remain open | NOT RUN | NOT RUN |
| Timed skull maze / two hidden-key locks / brass ring (N5 component) | PASS — [19,278 exact player states, 134,946 inventory counts, first-consumed-key ROM restore, both locks/ring, 61 inspected captures/audio](evidence/N5/maze-ring/RESULT.md); later recovery/TANK/full T2 remain open | NOT RUN | NOT RUN |
| T2 swimming orientation / air / earned water wheel (N5 component) | PASS — [three bounded native windows, 25,913 matching player/angular/vitals states, 181,391 inventory counts, camera/body and depleted-air ROM restores, TANK recovery/wheel opening, 91 inspected captures/audio; final Temple 30.365 fps/5.38 MiB and fresh Pak continuation](evidence/N5/swim-orientation/RESULT.md); further rope fidelity, other fades, T2 Pak capacity, full fluid fidelity and full T2/N5 remain open | NOT RUN | NOT RUN |
| T2 earned body appearances (N5 component) | PASS — [both observed zero-delay profiles, 26,624 exact player states, 159,744 target rows, 186,368 inventory counts, both activation ROM restores, 45 inspected captures/audio and 68 tests; unchanged Temple/T2X exports](evidence/N5/body-appearance/RESULT.md); further rope fidelity, other fades, T2 Pak capacity and full N5 remain open | NOT RUN | NOT RUN |
| T2 bound bull-ring rope (N5 component) | PASS — [two bounded native C windows; normal start/capture/attached restore/release/SLIDE; 27,105 exact states, 162,630 target rows, 189,735 inventory counts, 66 verified captures/audio; final Temple 30.3648 fps/5,642,240 bytes, Pak continuation, scoped controls/media/baseline and 71 tests](evidence/N5/bull-rope/RESULT.md); CONVOY, further rope fidelity, T2 Pak capacity and full N5 remain open | NOT RUN | NOT RUN |
| T2 CONVOY platforms (N5 component) | PASS — [13,776 native/C poses; normal boarding/ride/moving restore/SWITCHD; 31,057 exact states, 14,820 platform rows, 118 verified captures/audio, 74 tests; Temple 30.3509 fps/5,646,336 bytes, fresh Pak reader and all seven baseline ROMs/N3 5/5](evidence/N5/conveyors/RESULT.md); full T2/full N5 remain open | NOT RUN | NOT RUN |
| Normal T2 authored exit (N5 component) | PASS — [34,052 exact states, 18,924 lifecycle rows/all fourteen products, mixed boss restore, 162 verified captures; full T2 30.5443 fps/5,531,648 bytes, Temple 30.5160 fps/5,666,816 bytes, 79 tests and live menus; fidelity/reuse scope explicit](evidence/N5/t2-completion/RESULT.md); T2 Pak verified below; full N5 remains open | NOT RUN | NOT RUN |
| Earned compact T2 Controller Pak (N5 component) | PASS — [11,706-byte two-generation writer/reset/load, 34,052 exact states; newest/corrupt-newest fallback each 7,205 exact states, unrelated note and reader images preserved; save-inclusive 30.4281 fps/5,634,048 bytes, old Temple reader/media controls and 80 tests](evidence/N5/sparse-pak/RESULT.md); live T2 menu-earned save/full N5 remain open | NOT RUN | NOT RUN |
| Walk connected rooms at 30 fps (N2) | PASS — [11 rooms, worst frame 22.3 ms](evidence/N2/temple-walk/RESULT.md) | NO MAC BUILD | NOT RUN |
| Max matches the original (N3) | PASS — [5 routes; 63 of 125 segments on the resumed M2 baseline](evidence/N3/max-segments/RESULT.md) | NO MAC BUILD | NOT RUN |
| Temple controller route (N4 subset) | PASS — [12,700 points, native event order, host/ROM state parity](evidence/N4/rom-actors/RESULT.md) | NOT RUN | NOT RUN |
| Contact damage, hat loss and regeneration (N4 subset) | PASS — [native spawn/state checks and preserved enemy damage](evidence/N4/damage-respawn/RESULT.md) | NOT RUN | NOT RUN |
| HUD, pause/resume and restart (N4 subset) | PASS — [synthetic pad/menu probe and exact full replay after boss-checkpoint restart](evidence/N4/hud-liveplay/RESULT.md); physical input separate | NOT RUN | NOT RUN |
| Room music, codec loops and synchronized pacing (N4 subset) | PASS — [AI-buffer captures, full route and native RAT cue order](evidence/N4/room-music/RESULT.md) | NOT RUN | NOT RUN |
| Nested animation programs (N4 subset) | PASS — [data-driven selected roles/rates, synthetic timelines and full gameplay parity](evidence/N4/animation-programs/RESULT.md); exact native AI phase unproven | NOT RUN | NOT RUN |
| Script-bound sound effects (N4 subset) | PASS — [isolated AI captures, fifteen portable pickup bindings and exact full-route state parity](evidence/N4/sound-effects/RESULT.md); timing spikes remain | NOT RUN | NOT RUN |
| Controller Pak progress (N4 subset) | PASS — [final SV05 checkpoint, 2,421 exact reboot rows, menu/failure cases and preservation of other notes](evidence/N4/final-pak-controls/RESULT.md) | NOT RUN | NOT RUN |
| Full-run profiling and paired audiovisual windows (N4 subset) | PASS — [30.7578 fps average, conservative memory bound, sampled RSP/pipeline completion and actual AI/PNG windows](evidence/N4/profiling-av/RESULT.md); local latency/measurement limits explicit | NOT RUN | NOT RUN |
| Initial named objects and treasure census (N4 subset) | PASS — [all 34 native room counts, 429 objects/84 treasures/seven enemies, corrected HUD and unchanged full route](evidence/N4/named-objects/RESULT.md) | NOT RUN | NOT RUN |
| Initial non-enemy controllers and variant weapon tracks (N4 subset) | PASS — [nine native/converted controllers, exact retreat replay and unchanged complete route](evidence/N4/torch-controllers/RESULT.md); navigation/fire/factory limits explicit | NOT RUN | NOT RUN |
| Shared actor/joint/body frames (N4 subset) | PASS — [native initial flame frames, 21 host/ROM matrices, snapshot-derived transforms and complete replay](evidence/N4/attachment-poses/RESULT.md); damage and lifecycle separate | NOT RUN | NOT RUN |
| Moving flame damage and scared defense (N4 subset) | PASS — [native oriented/substep rate audit, 954 exact contact rows and unchanged complete replay](evidence/N4/fire-damage/RESULT.md); lifecycle separate | NOT RUN | NOT RUN |
| Gameplay death factories and lifetimes (N4 subset) | PASS — [guard/gem births, 25,885 exact complete rows, native order and version-2 host snapshots](evidence/N4/factory-lifecycle/RESULT.md); native rendering/sound cache limits explicit | NOT RUN | NOT RUN |
| Finite physical feather factories (N4 subset) | PASS — [both PREDEATH bursts, 5,001 exact gameplay rows/19,878 particle records, bounded pool and native constructor/initial response audit](evidence/N4/feather-factories/RESULT.md); later contact differences explicit | NOT RUN | NOT RUN |
| Ambient factory chance and lineage sound caches (N4 subset) | PASS — [22 native recipes, fixed-period audit, all 32 portable attempts/three cues, guard/gem cache resets and exact complete replay](evidence/N4/factory-sounds/RESULT.md); native RNG/PCM limits explicit | NOT RUN | NOT RUN |
| Per-part death depth (N4 subset) | PASS — [nine native defaults, callback curve/tween audit, 162 actual matrices, six death images and complete replay](evidence/N4/body-depth/RESULT.md); AI/lighting differences explicit | NOT RUN | NOT RUN |
| Native KIP curves and clip blends (N4 subset) | PASS — [69,435 native joint samples across 35 clips, complete replay, exact draw matrices and SV04 host restores](evidence/N4/native-animation/RESULT.md); original AI choices remain approximate | NOT RUN | NOT RUN |
| Directional strikes and recovery cues (N4 subset) | PASS — [45 native strengths, 42 application phases, 76 exact actual combat records, SV05 host restores and 26,421-row finish](evidence/N4/strike-response/RESULT.md); contact/AI proxies explicit | NOT RUN | NOT RUN |
| Room/direct-neighbour residency (N4 subset) | PASS — [bounded payloads, 26,421 exact rows, 162 draw matrices, 30.1540 completed fps and 5,634,048-byte recorder-inclusive footprint](evidence/N4/room-residency/RESULT.md); local spikes/backlog and legacy short-walk regression explicit | NOT RUN | NOT RUN |
| Undefined DEATH role (N4 subset) | PASS — [native clock response, 390 actual draw matrices, twelve death captures and full exact replay](evidence/N4/undefined-death/RESULT.md); AI/contact approximations explicit | NOT RUN | NOT RUN |
| Temple complete (N4) | PASS — [26,421 exact states/native event order, 30.2960 completed fps, 5,650,432-byte footprint, four AI/PNG windows, final SV05 Pak/reboot/controls and seven-ROM baseline](evidence/N4/completion/RESULT.md); known limits explicit | NOT RUN — [official macOS build unavailable](evidence/N4/secondary-final/RESULT.md#simple64-availability) | FAIL — [8 MiB CPU/backend exceptions; no retained image](evidence/N4/secondary-final/RESULT.md) |

Final Mupen64Plus-Next check also produced no retained frame in its bounded
launch. These recorded secondary failures do not establish compatibility;
ares is the primary N4 gate. Physical N64/controller checks remain NOT RUN.
