<p align="center">
  <img src="port/apple/AppIcon/app-icon-1024.png" alt="Montezuma's Return! app icon: a glowing stone temple guardian" width="160">
</p>

<h1 align="center">Montezuma's Return!</h1>

<p align="center">
  <strong>The 1998 3D temple platformer, running natively on Apple Silicon Mac, iPhone, and iPad.</strong><br>
  The original game code, recompiled ahead of time for ARM64, with touch, Xbox controller,
  keyboard and mouse, and up to 800 × 600 detail from the game's own renderer.
</p>

<p align="center">
  <img alt="Native ARM64 game code" src="https://img.shields.io/badge/game%20code-native%20ARM64-FF9F0A">
  <img alt="macOS on Apple Silicon" src="https://img.shields.io/badge/macOS-Apple%20Silicon-0A84FF?logo=apple">
  <img alt="iOS and iPadOS 17 or newer" src="https://img.shields.io/badge/iOS%20%2F%20iPadOS-17%2B-0A84FF?logo=apple">
  <img alt="Ahead-of-time x86 recompilation" src="https://img.shields.io/badge/x86-ahead--of--time%20recompilation-5E5CE6">
  <img alt="Experimental preview" src="https://img.shields.io/badge/preview-experimental-FFD60A">
  <img alt="Game data not included" src="https://img.shields.io/badge/game%20data-not%20included-FF453A">
</p>

<p align="center">
  <img src="port/ios/art/temple-entrance.jpg" alt="Illustration of an ancient stepped temple with an amber doorway at dusk" width="800">
  <br>
  <sub>Original artwork from the iPhone and iPad launcher.</sub>
</p>

<p align="center">
  <a href="#get-montezumas-return">Get it</a> ·
  <a href="#controls-and-the-three-dot-menu">Controls</a> ·
  <a href="#resolution-and-display">Display</a> ·
  <a href="#n64-temple-demo-and-campaign-preview">N64 demo</a> ·
  <a href="docs/REVIEW_HANDOFF.md">Review handoff</a> ·
  <a href="docs/STATUS.md">Status</a> ·
  <a href="docs/PORT_ARCHITECTURE.md">How it works</a>
</p>

Montezuma's Return! for Apple Silicon is an unofficial native port of the U.S.
English Windows retail release, version 1.29W. The game's x86 executable is
translated into ARM64 code on your Mac with
[Recomp Toolkit](https://github.com/wraitii/recomp-toolkit), so the original
code still runs the campaign, physics, enemies and saves. It is not an emulator:
a native host supplies the Windows, DirectDraw, input and audio services the game
expects, and the same core runs on all three Apple platforms.

This repository holds the port's source, patches, and build tools. It does
**not** contain the game, a disc image, extracted game files, translated game
code, saves, or app downloads. You build your own copy from your own disc.

## N64 Temple demo and campaign preview

**The full campaign is playable in an emulator.** One continuous New Game cleared all nine regular stages and returned to the map after the ending on virtual Android 15. Separate runs cleared all nine bonuses on desktop. The Android playtest uses RetroArch with the **ParaLLEl N64** core. M64Plus FZ still fails during startup. Physical phone, Kishi and N64 console checks remain open.

**Trying the private campaign on Android?** Use the private `Montezuma N64 - Temple and Campaign 230a198.zip` with RetroArch and the ParaLLEl-N64 core. Both ROMs entered Temple from New Game, saved, and resumed stereo audio after a fresh process reopened the Controller Pak on virtual Android 15. The ROMs in the ZIP matched the two tested files byte for byte. Stock M64Plus FZ still fails at startup. Private diagnostic builds got past the first cartridge read and then stopped during SDK startup, before the first video interrupt. [FZ startup investigation](https://github.com/chrissotraidis/montezumasreturn/blob/5664854/docs/evidence/N64_DEMO/android-mupen/RESULT.md) [Package checksums and Android cold-load results](https://github.com/chrissotraidis/montezumasreturn/blob/a57e57e/docs/LEGAL_AND_RELEASE.md#android-playtest-package-from-230a198)

1. Extract the private review ZIP. Copy `Full-Campaign-ParaLLEl.n64` to your phone.
2. In RetroArch, look up **Settings → Directory → Config**. Copy `Full-Campaign-ParaLLEl.opt` into the `ParaLLEl N64` subdirectory there. Keep both filenames as supplied and enable automatic loading of game-specific core options.
3. Load the campaign ROM with ParaLLEl-N64. The supplied options select Angrylion graphics, CXD4 RSP, expansion memory and a Controller Pak in port one. For the standalone demo, use the matching `Temple-Demo-ParaLLEl` pair.

If your phone is connected by USB with Android debugging enabled, the transfer helper can copy both ROMs and their profiles and verify the files on the device. [USB transfer instructions](https://github.com/chrissotraidis/montezumasreturn/blob/1b87f63/docs/N64_DEMO.md#transferring-both-builds-to-android)

Touch movement, jump, pause and save/load worked on virtual Android 15. A physical Android campaign playthrough and Razer Kishi mapping still need verification. [Android installation and per-game settings](https://github.com/chrissotraidis/montezumasreturn/blob/05871a2/docs/N64_DEMO.md#loading-the-parallel-settings-for-one-game)

**Play the current Temple cartridge.** The November 29 review includes the retail carved health meter, Temple menus and verified controller navigation. The full Temple route averaged 31.03 fps in ares and 31.18 fps in Gopher64, with slower intervals in the boss room. Open the standalone `.n64` in ares or Gopher64 with 8 MiB or copy the private review ZIP to your test machine. The handoff gives the current build location, checksum and controls. The swim trial reopened two earlier desktop RetroArch saves at their original positions. With current Temple physics, all 521 gameplay states per save matched the shaft-camera build. Against the older desktop movement, Max was 0.17 world units away after 425 neutral inputs. [Save verification](https://github.com/chrissotraidis/montezumasreturn/blob/21697ca/docs/N64_SAVES.md#earlier-desktop-temple-saves-on-the-swim-trial) · [Current review handoff](docs/REVIEW_HANDOFF.md)

The downloadable November 24 release contains the earlier interface. [Archived November 24 build](https://github.com/chrissotraidis/montezumasreturn/releases/tag/n64-temple-demo-20261124)

**Build it yourself:** `bash scripts/n64/demo.sh <fresh-label>` converts your own
supported retail inputs. Follow the [N64 demo guide](docs/N64_DEMO.md) for the
pinned SDK setup. The private review copy is separate from Git source history;
retail data, generated original translation and playable binaries stay out of Git. A fresh source archive reproduced the current standalone Temple and full-campaign ROMs byte for byte. The standard and ParaLLEl-compatible Temple builds also reproduced their respective cartridges when built simultaneously. [Temple build instructions and checksums](https://github.com/chrissotraidis/montezumasreturn/blob/5b3f746/docs/N64_DEMO.md#building-both-temple-renderers) · [Rebuild results and checksums](https://github.com/chrissotraidis/montezumasreturn/blob/68f8755/docs/LEGAL_AND_RELEASE.md#rebuilding-the-landing-camera-review-cartridges)

<details>
<summary>Campaign results, Mac comparisons and performance measurements</summary>

The repository also contains a portable N64 implementation. The Temple demo has
retail title artwork, controller-driven menus, a matching HUD, controls pages,
safe confirmations and Controller Pak save/load.

| Platform | Verified play |
| --- | --- |
| Desktop ares and Gopher64 | One New Game through all nine regular stages, the stereo ending and the return to the map. Separate controller replays earned and completed all nine bonus stages. |
| Virtual Android 15, ParaLLEl-N64 | Standalone Temple completed with 84/84 treasures. One uninterrupted New Game cleared all nine regular stages, presented all 1,530 ending pictures, restored the Halls results and returned to the map. A screenshot-free run recorded zero gameplay audio underruns or clipped samples. |
| Physical Android and N64 | Physical campaign playthroughs and Razer Kishi mapping remain open. A tester reported an immediate startup crash in M64Plus FZ. |

A fresh checkout at `a25d2a3` passed 256 tests and reproduced the private Android package, including both playable N64 ROMs, byte for byte. All 27 layouts kept their save identities. Using complete Pak notes from the earlier Android playtest, the host reproduced Max’s position, heading and stage clock when the stick engaged and released on the Temple slide in both cartridges. It also restored 21 earlier regular and bonus snapshots and matched all 232,878 subsequent gameplay states. [Clean build hashes](https://github.com/chrissotraidis/montezumasreturn/blob/c4a5f01/docs/LEGAL_AND_RELEASE.md#rebuilding-the-camera-facing-sprite-update) · [Android save comparison](https://github.com/chrissotraidis/montezumasreturn/blob/a25d2a3/docs/N64_SAVES.md#replaying-an-android-pak-save-with-its-slide-friction)

The earlier portal-depth update used 5.7% less host CPU time to select rooms in the opening cave. It selected the same rooms at all 435,519 sampled campaign positions and 4,881 camera samples from the native Mac reference. In repeated virtual Android runs, the opening cave median rose from 25.84 to 26.06 fps. All four cave windows remained below 30 fps. [Android timing results](https://github.com/chrissotraidis/montezumasreturn/blob/3573277/docs/N64_PROFILING.md#portal-depth-timing-on-virtual-android) [Clean build results and checksums](https://github.com/chrissotraidis/montezumasreturn/blob/351ce2e/docs/LEGAL_AND_RELEASE.md#rebuilding-the-portal-depth-update) · [Renderer measurements](https://github.com/chrissotraidis/montezumasreturn/blob/9e9d956/docs/N64_PROFILING.md#temple-portal-depth-rejection)

The Controller Pak read-error fix preserves the last committed save if a slot read fails. In the standalone Temple ROM on virtual Android, an earlier save reopened just before the exit. The scorecard showed 84/84 treasures and 65,450 points. Play Again restarted Temple at 0/84. All 32,768 Pak bytes were preserved. The latest development build also restored 21 earlier campaign and bonus saves in the host simulator, and its two interactive ROMs and Android ZIP reproduced byte for byte from a fresh checkout. [Android scorecard and Pak checks](https://github.com/chrissotraidis/montezumasreturn/blob/96ccae1/docs/N64_SAVES.md#cold-restore-through-the-standalone-temple-scorecard-on-android) · [Save comparisons](https://github.com/chrissotraidis/montezumasreturn/blob/96ccae1/docs/N64_SAVES.md#campaign-and-bonus-saves-after-the-lair-collision-change) · [Release checksums](https://github.com/chrissotraidis/montezumasreturn/blob/a9b6c8a/docs/LEGAL_AND_RELEASE.md#rebuilding-the-lair-collision-change)

The revised desktop ares replay cleared all nine stages from New Game in 435,510 inputs. All 1,755 checkpoints, 137,416 logged controller changes, 170 music requests and 373 pickup sounds matched the reference. Seventeen transition pictures matched virtual Android pixel for pixel. Desktop ares reached the last ending picture and soundtrack position 102.002 seconds, then stopped with one audio buffer queued. Virtual Android drained the soundtrack and returned to the map. The revised Halls test has now played all 1,530 pictures, restored the earned score and returned to the final map on desktop ares and virtual Android. Both results and map images matched pixel for pixel. The new desktop replay cleared Temple, Cat Caves and Lair, then entered Dragonfly through the earned map. Across those three stages, all 683 sampled states and 41,394 interior controller changes matched the reference. [Lair exit and Dragonfly entrance](https://github.com/chrissotraidis/montezumasreturn/blob/3f83d8c/docs/evidence/N5/live-campaign-chain/RESULT.md#revised-new-game-replay-through-lair-into-dragonfly) Max’s falling legs are visible at the Cat entrance, with 80.3% overlap between the colored trouser areas in the cartridge picture and the first visible native Mac frame. [Cat Caves entrance comparison](https://github.com/chrissotraidis/montezumasreturn/blob/d0272b4/docs/evidence/N5/live-campaign-chain/RESULT.md#revised-full-replay-from-new-game-into-cat-caves) [Ending checks](https://github.com/chrissotraidis/montezumasreturn/blob/5664854/docs/evidence/N5/ending/RESULT.md#retiring-the-last-soundtrack-buffer-on-desktop-and-virtual-android) [Campaign and ending verification](https://github.com/chrissotraidis/montezumasreturn/blob/a57e57e/docs/evidence/N5/live-campaign-chain/RESULT.md#revised-full-replay-through-halls-and-the-last-movie-frame)

The revised ending-audio replay has now cleared four stages from New Game and entered Monkey Madness. Dragonfly finished with all 60 treasures. Its exit picture matched the previous build pixel for pixel. At the Monkey entrance, the revised build shows Max’s boots over the shaft, closer to the original Mac picture. Dragonfly reached a 30.15 fps median overall and 20.51 fps in the WRITE room. [Campaign, image and pacing checks](https://github.com/chrissotraidis/montezumasreturn/blob/c4a5f01/docs/evidence/N5/live-campaign-chain/RESULT.md#dragonfly-clear-and-the-first-monkey-madness-picture-on-the-revised-replay)

The latest N64 development build reuses the camera direction when drawing pearls and particles. Across nine campaign routes and two native Mac recordings, all 2,847,210 sampled sprite transforms matched the previous calculation byte for byte. Both playable ROMs rebuilt with the same game data. A sixteen-view Temple screenshot comparison is queued. [Renderer checks and source](https://github.com/chrissotraidis/montezumasreturn/blob/a25b472/docs/N64_PROFILING.md#camera-facing-sprites-in-temple-and-the-campaign)

The production renderer now shows the staircase pearls in all sixteen Temple test views. Against the Mac original, the visible pearl shapes overlapped by 84.6% on the first flight and 77.5% on the second, measured across each flight. At the Circus entrance, the production Android renderer placed all four bright pearl centers within one pixel of the Mac. [Temple measurements](https://github.com/chrissotraidis/montezumasreturn/blob/230a198/docs/evidence/N64_DEMO/temple-interface/RESULT.md#native-visibility-of-the-temple-entrance-staircase-pearls) · [Circus measurements](https://github.com/chrissotraidis/montezumasreturn/blob/230a198/docs/evidence/N5/aztec-circus/RESULT.md#area-and-color-of-the-four-bright-pearl-centers)

At the Monkey entrance, the gold tile’s edges matched the native Mac picture within one pixel, but the cartridge drew it too dark. Two private test builds isolate the effect of adding vertices to that floor. Both reproduced all 45,118 host states through the exit. The rendered comparison is pending. [Monkey entrance measurements](https://github.com/chrissotraidis/montezumasreturn/blob/deb07d0/docs/evidence/N5/monkey-madness/RESULT.md#gold-floor-tile-at-the-normal-monkey-entrance)

The Monkey Madness entrance floor now has more lighting samples. Compared with the first fall frame on the original Mac, the Android test cartridge reduced average red-channel error on the shaft tile from 87 to 20 levels, and its three measured edges stayed within one pixel. The production converter reproduced the tested triangles and the previous end save. [Monkey Madness comparison](https://github.com/chrissotraidis/montezumasreturn/blob/e397509/docs/evidence/N5/monkey-madness/RESULT.md#lighting-at-the-monkey-madness-entrance) In Cat Caves, the same lighting technique reduced the shaft tile’s average red-channel error from 47 to 38 levels. The revised mesh reproduced the complete Cat route and an earlier midpoint save. [Cat Caves lighting and save results](https://github.com/chrissotraidis/montezumasreturn/blob/79a47be/docs/evidence/N5/room-palette-transfer/RESULT.md#cat-caves-shaft-lighting-on-the-cartridge)

In the standalone Temple fight in FLEX, the development build skipped 8,192 unused animation calculations over 1,024 steps. Gameplay states and pickup and sound events matched the previous build across all nine regular stages and nine bonus routes on the host simulator. Cartridge timing for this change is pending. [Temple performance measurements](https://github.com/chrissotraidis/montezumasreturn/blob/c0681ae/docs/N64_PROFILING.md#animation-work-in-the-temple-flex-fight) Across the complete Temple route, checking a force zone’s bounds before its event reduced player gate lookups from 125,903 to 4,263. The cave controls retained their earlier Mac comparison at both input rates. [Physics measurements](https://github.com/chrissotraidis/montezumasreturn/blob/1a9335f/docs/N64_PROFILING.md#contact-and-force-zone-checks-during-particle-motion) · [Native cave comparison](https://github.com/chrissotraidis/montezumasreturn/blob/8883256/docs/evidence/N64_DEMO/temple-interface/RESULT.md#temple-cave-controls-after-the-contact-and-force-zone-update)

The development build reuses collision results when a passive actor stays at the same position between physics substeps. On virtual Android this cut actor time by 23% in the measured Lair boss interval and raised its frame rate from 17.48 to 18.34 fps. All 177 states and four complete pictures matched. That room still misses the 30 fps target. [Lair cartridge measurements](https://github.com/chrissotraidis/montezumasreturn/blob/230a198/docs/evidence/N5/lair-mine-timing/RESULT.md#repeated-collision-queries-in-lavalords-room)

For the Temple staircase comparison, two automated native Mac runs followed the same route through all six pearl pickups. Hiding the pearls in a private comparison copy isolated their visible pixels. On five of six first-flight views, the converted upper pearl projected within 1.2 pixels per axis of the native image center for that pearl. Cartridge frame comparisons for both stair flights are queued. [Temple staircase measurements](https://github.com/chrissotraidis/montezumasreturn/blob/a24b885/docs/evidence/N64_DEMO/temple-interface/RESULT.md#native-visibility-of-the-temple-entrance-staircase-pearls)

At the Circus entrance, a test cartridge restored all four pearls missing from the previous Android capture. Their centers matched the Mac reference within one pixel per axis. The standalone and campaign builds now read the same camera-facing setting from placed objects. All 27 stage variants retain their previous save IDs. The rebuilt assets passed all nine regular and nine bonus routes on the portable host, and twelve earlier bonus saves reproduced every remaining gameplay state. Each regular stage also reopened a midpoint save from the previous assets and matched the reference through its exit. [Regular-stage save results](https://github.com/chrissotraidis/montezumasreturn/blob/a4e5534/docs/evidence/N5/aztec-circus/RESULT.md#reopening-regular-stage-saves-after-the-sprite-update) A fresh GitHub checkout reproduced both updated ROMs and the private Android ZIP byte for byte. The production image comparison is pending. [Clean-build checksums](https://github.com/chrissotraidis/montezumasreturn/blob/4ac0d39/docs/LEGAL_AND_RELEASE.md#rebuilding-the-placed-sprite-update) [Circus renderer and save compatibility](https://github.com/chrissotraidis/montezumasreturn/blob/f75343b/docs/evidence/N5/aztec-circus/RESULT.md#authored-sprite-mode-in-the-standalone-and-campaign-builds)

The standalone first-person bonus builder now includes Max’s model and textures. The previous GEMBOX test cartridge stopped on the first draw with a missing-model error. Both rebuilt ROMs passed the asset check, and the host collected all 30 gems. Cartridge gameplay verification of this fix is pending. [GEMBOX build and verification](https://github.com/chrissotraidis/montezumasreturn/blob/b9bbedb/docs/evidence/N5/bonus-stages/RESULT.md#first-person-player-assets-in-standalone-bonus-cartridges)

The ending color test now passes on virtual Android with ParaLLEl-RSP. Across all 1,530 movie pictures the sampled RGB error averaged 0.66 levels. Playback still took 105.945 seconds against a 101–103 second target. Both production ROMs also booted and reopened their saves with ParaLLEl-RSP. The uninterrupted nine-stage run used CXD4. [Android ending and save measurements](https://github.com/chrissotraidis/montezumasreturn/blob/fef9f19/docs/evidence/N5/ending/RESULT.md#ending-color-with-parallel-rsp-on-virtual-android)

**Campaign coverage.** On desktop ares and Gopher64, the assembled cartridge has completed all nine regular stages from New Game through the stereo ending and back to the map. Separate controller replays earned and completed all nine bonus stages with every treasure. The standalone Temple demo also reached an 84/84 scorecard and restarted through Play Again. Demanding rooms still fall below the 30 fps target. Physical N64 and Android playthroughs remain open. On virtual Android 15, a standalone Temple diagnostic also earned all 84 treasures, displayed 65,950 points and restarted through Play Again. All 131 sampled gameplay states matched the host. The median was 26.78 fps, with 176 of 249 measured windows below 30 fps. [Android Temple replay](https://github.com/chrissotraidis/montezumasreturn/blob/61eee90/docs/evidence/N64_DEMO/temple-interface/RESULT.md#full-authored-plane-temple-replay-on-virtual-android) The standalone and assembled cartridges can now be built with this Temple physics option from the public source branch. [Build commands](https://github.com/chrissotraidis/montezumasreturn/blob/b080c6f/docs/N64_DEMO.md#building-the-experimental-temple-slide-through-the-normal-entry-points) A separate ares run collected the three lower-cave coins in Cat Caves, finished with 74/88 treasures and entered Lair. Its first Lair picture matched the full-campaign replay pixel for pixel. The same run then cleared Lair with full health and entered Dragonfly. All 193 Lair checkpoints matched the host. [Lower Cat Caves to Lair](https://github.com/chrissotraidis/montezumasreturn/blob/37fcd09/docs/evidence/N5/live-campaign-chain/RESULT.md#lower-cat-caves-route-into-normal-lair-on-ares) [Full campaign replay](https://github.com/chrissotraidis/montezumasreturn/blob/8bbb3d2/docs/evidence/N5/live-campaign-chain/RESULT.md#perfect-temple-through-the-ending-and-final-map) · [Bonus results](docs/evidence/N5/bonus-stages/RESULT.md#perfect-collections-in-all-nine-bonuses)

On virtual Android 15, one New Game cleared all nine regular stages. It earned 84/84 treasures in Temple and 60/60 in Dragonfly. Across 435,768 controller inputs, all 1,756 sampled gameplay states, 169 room music requests and 416 pickup sounds matched the host. That run stopped when the movie skipped a picture. In a separate Android test, the corrected cartridge loaded an earned Halls save, accepted the last 50 inputs, presented all 1,530 pictures with stereo audio and returned to the ninth map slot. The corrected build subsequently completed the entire route from New Game. Its 435,510 controller inputs passed all 1,755 gameplay checkpoints. The screenshot-enabled run recorded 18 audio underruns. A second run with screenshots disabled completed the same route with zero underruns or clipped samples across 235,041,792 stereo frames. All 170 room music requests and 373 pickup sounds matched the host, and the ending drained its final eight audio buffers before returning to the results screen. [Full campaign audio measurements](https://github.com/chrissotraidis/montezumasreturn/blob/8d45317/docs/evidence/N5/ending/RESULT.md#uninterrupted-android-campaign-audio-through-the-final-map) Physical playtests and the movie timing target remain open. The separate ParaLLEl-RSP test met the movie color target. [Continuous Android campaign and audio results](https://github.com/chrissotraidis/montezumasreturn/blob/6a5f800/docs/evidence/N5/ending/RESULT.md#uninterrupted-virtual-android-new-game-through-the-ordered-ending) [Android ending verification](https://github.com/chrissotraidis/montezumasreturn/blob/166dadf/docs/evidence/N5/ending/RESULT.md#virtual-android-ending-from-the-earned-halls-save) On desktop ares, a route through the flooded Cat Caves pipe and Lair reached playable Dragonfly, matching all 477 checkpoints and all 46 room music requests across three stages. [Campaign audio and gameplay checks](https://github.com/chrissotraidis/montezumasreturn/blob/d310c7c/docs/N64_AUDIO.md#room-music-and-pickups-from-new-game-through-lair)

The development build now keeps Max looking down when he brushes a shaft wall at the entrance. In Lair, the native Mac game and portable simulation both began raising the view on update 88. In Cat Caves and Rat Race, both held the downward view through all 160 sampled updates. The corrected simulation cleared all nine regular stages and retained every bonus treasure on separate controller replays. Cartridge testing of this change is pending. [Camera comparison and save checks](https://github.com/chrissotraidis/montezumasreturn/blob/ad94519/docs/evidence/N5/live-lair/RESULT.md#holding-the-authored-entrance-view-until-max-lands)

The assembled Android run measured a median of 29.33 fps in Temple, 31.14 in Cat Caves and 27.78 in Lair. Temple’s first cave measured 21.73 fps across five windows. A new collision optimization reduced CPU time in a host benchmark by 10.3%. Its effect on the cartridge’s frame rate is under test. [Room pacing measurements](https://github.com/chrissotraidis/montezumasreturn/blob/ac09a80/docs/N64_PROFILING.md#timing-in-the-assembled-android-temple-cat-caves-and-lair) · [Verified Android package rebuild](https://github.com/chrissotraidis/montezumasreturn/blob/ac09a80/docs/LEGAL_AND_RELEASE.md#shaft-camera-playtest-package)

An experimental swimming fix matched the original Mac’s underwater turning and braking on 299 updates across three clock settings. All nine regular stages now have normal-entry host clears with the change. Dragonfly reached the exit with all 60 treasures, 54,500 points and 80% health. All nine bonus stages retained every treasure, and twelve bonus save restores matched uninterrupted play. The experimental Temple and campaign ROMs reproduced byte for byte from a fresh GitHub checkout. Cartridge playtests of the revised swimming are pending. [Swim controls and native comparisons](https://github.com/chrissotraidis/montezumasreturn/blob/bb32c95/docs/evidence/N5/dragonfly-water/RESULT.md#perfect-normal-dragonfly-clear-with-revised-underwater-turns)

**Temple opening visuals.** An experimental standalone cartridge now draws Max’s animated boots and trousers during the opening fall. Two Android ParaLLEl captures show different leg poses. The 541-tick Mac reference check covers 17,312 joint transforms through the descent, cave, side kick and strafing. The assembled opening-renderer build also displayed the standing punch and kick on virtual Android. [Assembled rendering check](https://github.com/chrissotraidis/montezumasreturn/blob/df974cb/docs/evidence/N64_DEMO/temple-interface/RESULT.md#first-person-visibility-and-temple-pacing) [Opening renderer and build command](https://github.com/chrissotraidis/montezumasreturn/blob/63b8c0e/docs/evidence/N64_DEMO/temple-interface/RESULT.md#isolating-the-boots-and-trousers)

The experimental Temple and full-campaign cartridges now select straight punches, hooks, front kicks, roundhouses and airborne side kicks from controller input. As on Mac, turning on the attack input selects the opposite hand or leg. The nine packaged opening and combat clips matched 26,961 native joint samples. The assembled cartridge passed a 2,735-file check including both ending streams. Android captures show the standing punch and front kick in both cartridges. The standalone Temple trial also displayed the left and right hooks, roundhouses and jumping side kick. [Native input and Android cartridge comparisons](https://github.com/chrissotraidis/montezumasreturn/blob/8d8d1ca/docs/evidence/N64_DEMO/temple-interface/RESULT.md#android-cartridge-captures-of-punches-and-kicks)

The latest lighting trial uses the current room lights on Max’s animated limbs. In the first cave, the median trouser color moved from RGB (101, 51, 37) to (36, 20, 13), closer to the native Mac sample (28, 14, 8). The forearm is still darker than the reference. Both cartridges reached the cave and displayed the strikes on Android. On Android, skipping off-screen limb meshes reduced the opening from 652 to 610 video callbacks. All 501 Temple frame fingerprints matched the version that drew every mesh. [Lighting samples and timing](https://github.com/chrissotraidis/montezumasreturn/blob/3aafb7c/docs/evidence/N64_DEMO/temple-interface/RESULT.md#cave-lighting-on-the-first-person-body)

On ares, the hard-landing diagnostic cartridge completed all nine regular stages from one New Game. All 1,765 sampled states across 437,769 recorded controller inputs matched the host. It played all 1,530 ending frames, restored the Halls results and returned to the ninth map slot. The mixer reported zero underruns. [Full campaign and ending checks](https://github.com/chrissotraidis/montezumasreturn/blob/756d39e/docs/evidence/N5/live-campaign-chain/RESULT.md#uninterrupted-hard-landing-route-through-the-ending) The first Lair frame also matched the independent run from an earned Cat save pixel for pixel. Across Temple, the standalone and assembled cartridges produced the same 1,998 sound events in the same order. [Campaign route and sound comparison](https://github.com/chrissotraidis/montezumasreturn/blob/cac39d3/docs/evidence/N5/live-campaign-chain/RESULT.md#from-new-game-through-cat-caves-into-lair-on-ares)

The experimental Temple and campaign cartridges now show Max’s knees rising and his boots extending during a jump. Looking down and kicking in midair selects the original two-foot stomp. On Android, the standalone cartridge also saved mid-jump and cold-loaded at the same stage time and animation frame. When Max stands still and looks down, his boots are visible before takeoff and after landing. Their silhouettes overlapped the Mac reference by 88% and 87% at those two moments on both cartridges. Tapping kick retracts the boots after extension. Holding it keeps them extended for up to about 0.6 seconds. The host matched six native hold durations at two simulation rates, and the Android Temple cartridge cold-loaded a save made during a held stomp. Max’s visible legs now cycle forward and backward with the stick. All 612 sampled walking joints matched the native Mac, and a cold Android load restored the exact stride frame. Reusing limb drawing commands raised the assembled Android walking interval from 22.99 to 23.78 fps. All seven sampled walking outlines (four forward and three backward) overlapped the Mac reference by 86.46–90.84%. The closest same-direction poses differed by at most 0.307 animation frames. The audited source ZIP reproduced the complete Android trial byte for byte. [Walking silhouettes](https://github.com/chrissotraidis/montezumasreturn/blob/a09fc99/docs/evidence/N64_DEMO/temple-interface/RESULT.md#phase-matched-walking-outlines-in-both-directions) · [Source rebuild](https://github.com/chrissotraidis/montezumasreturn/blob/d7541a0/docs/LEGAL_AND_RELEASE.md#reproducing-the-android-temple-and-campaign-render-trial) Turning in place now uses the original left and right shuffles. All 720 sampled leg joints matched the Mac reference. The Android standalone restored the direction and exact animation frame after a mid-turn cold load. [Stationary turns](https://github.com/chrissotraidis/montezumasreturn/blob/8e5b240/docs/evidence/N64_DEMO/temple-interface/RESULT.md#turning-in-place-in-the-temple-opening) C-left and C-right now animate Max’s feet through a sidestep, coast and reversal. Four sampled leg outlines overlapped the Mac reference by 84.5–92.1%. Both trial versions cold-loaded each other’s saved shuffle direction and frame. [Sidestep pictures and save checks](https://github.com/chrissotraidis/montezumasreturn/blob/f64ada9/docs/evidence/N64_DEMO/temple-interface/RESULT.md#comparing-rendered-sidesteps-with-the-mac) · [Sidestep trial source rebuild](https://github.com/chrissotraidis/montezumasreturn/blob/f64ada9/docs/LEGAL_AND_RELEASE.md#rebuilding-the-sidestep-trial-from-source)

All four stick diagonals now animate the walking legs. Four phase-matched Android boot outlines overlapped the Mac reference by 83.74–88.53%. The standalone cartridge restored a moving diagonal save in a fresh Android process. The assembled cartridge reached the cave with stereo audio. Releasing the stick now animates the resting foot. The boots also stay visible as the camera coasts after a stationary turn. All 22 sampled release frames showed the boots on Android. [Turn-release comparison](https://github.com/chrissotraidis/montezumasreturn/blob/a0d4683/docs/evidence/N64_DEMO/temple-interface/RESULT.md#keeping-the-boots-visible-after-a-stationary-turn) Four rendered boot outlines overlapped the Mac reference by 80.69–93.22%. A cold Android load restored the right foot at frame 4.800000191 and resumed with stereo sound. In a 500-frame Android test with matching camera and foot poses, the standalone Temple cartridge improved from 27.93 to 28.22 fps. Its interactive walking window reached 23.75 fps. The development build now keeps full health on the opening slide in the portable simulator. The corrected directional field matched all 69 sampled Mac physics responses. The host then completed Temple with all 84 treasures and Cat Caves with 74/88. The latest standalone ROM reached the cave at full health on virtual Android 15 and preserved that health across a cold load. The assembled ROM reopened an older campaign save in stock RetroArch and accepted touch movement, jump and pause. The authored room geometry reproduced all 280 face contacts and ten edge contacts on the opening slide. The experimental host reached the cave at full health at both 16 ms and 32 ms. The host then finished Temple twice with all 84 treasures in 65,336 ordinary controller inputs. The Mac independently verified the new entrance-button approach. The interactive and diagnostic Temple ROMs now include the experimental physics. On virtual Android 15, the interactive ROM reached the cave, saved, then cold-loaded at the same stage time and walking frame. Movement and stereo sound resumed. On the opening slide, two fresh Android runs loaded separate saves. Max’s position and stage clock matched the host at both sampled moments in each run. [Temple slide and Android save results](https://github.com/chrissotraidis/montezumasreturn/blob/37fcd09/docs/N64_SAVES.md#android-cartridge-restores-on-the-temple-slide) [Trial build checks](https://github.com/chrissotraidis/montezumasreturn/blob/bfe4bdb/docs/evidence/N64_DEMO/temple-interface/RESULT.md#assembling-the-authored-plane-temple-cartridges) [Full Temple trial](https://github.com/chrissotraidis/montezumasreturn/blob/a781449/docs/evidence/N64_DEMO/temple-interface/RESULT.md#perfect-temple-with-the-authored-plane-host-trial) At the original Mac positions the converted collision mesh agreed on all 790 contact checks. The Mac’s returned velocity also reproduced all 788 observed position advances exactly. [Native slide position comparison](https://github.com/chrissotraidis/montezumasreturn/blob/3b0835d/docs/evidence/N64_DEMO/temple-interface/RESULT.md#position-after-each-native-slide-contact) [Slide contact measurements](https://github.com/chrissotraidis/montezumasreturn/blob/5a0997b/docs/evidence/N64_DEMO/temple-interface/RESULT.md#contact-timing-at-the-original-player-position) [Android slide and touch verification](https://github.com/chrissotraidis/montezumasreturn/blob/138ed9a/docs/evidence/N64_DEMO/android-mupen/RESULT.md#playing-the-corrected-slide-and-restoring-the-previous-android-campaign) Late-stomp timing and the 30 fps cave target remain open. The authored-plane Android replay measured a median of 20.36 fps across five complete windows in the opening cave. The slowest measured 11.18 fps. The next revision raised that cave median to 21.78 fps and the minimum to 16.40 fps. It reached input 3,500 in 9% fewer video callbacks in two repeated Android runs. Both updated interactive ROMs saved and cold-loaded in the cave. [Android pacing and Pak checks](https://github.com/chrissotraidis/montezumasreturn/blob/fe58652/docs/evidence/N64_DEMO/temple-interface/RESULT.md#android-opening-with-cached-collision-geometry) [Room pacing measurements](https://github.com/chrissotraidis/montezumasreturn/blob/fbf22a8/docs/evidence/N64_DEMO/temple-interface/RESULT.md#timing-the-authored-plane-temple-replay-on-virtual-android) [Temple slide comparison](https://github.com/chrissotraidis/montezumasreturn/blob/ec16293/docs/evidence/N64_DEMO/temple-interface/RESULT.md#directional-field-on-the-temple-slide) [Cave pacing measurements](https://github.com/chrissotraidis/montezumasreturn/blob/ef3344b/docs/evidence/N64_DEMO/temple-interface/RESULT.md#temple-cave-pacing-while-looking-at-maxs-boots) [Resting foot pictures and saves](https://github.com/chrissotraidis/montezumasreturn/blob/51d6b3c/docs/evidence/N64_DEMO/temple-interface/RESULT.md#resting-feet-in-the-android-cartridge) [Diagonal walking and save results](https://github.com/chrissotraidis/montezumasreturn/blob/a13d86d/docs/evidence/N64_DEMO/temple-interface/RESULT.md#diagonal-walking-in-the-temple-cave) · [Reproducible Android package](https://github.com/chrissotraidis/montezumasreturn/blob/ef3344b/docs/LEGAL_AND_RELEASE.md#cave-pacing-playtest-rebuild) [Walking checks](https://github.com/chrissotraidis/montezumasreturn/blob/1e75c66/docs/evidence/N64_DEMO/temple-interface/RESULT.md#walking-forward-and-backward-while-looking-down) [Held-stomp comparisons](https://github.com/chrissotraidis/montezumasreturn/blob/08770ac/docs/evidence/N64_DEMO/temple-interface/RESULT.md#holding-and-releasing-the-airborne-stomp) [Standing comparison](https://github.com/chrissotraidis/montezumasreturn/blob/68be5aa/docs/evidence/N64_DEMO/temple-interface/RESULT.md#standing-boots-before-takeoff-and-after-landing) [Mac and Android jump comparisons](https://github.com/chrissotraidis/montezumasreturn/blob/8a42276/docs/evidence/N64_DEMO/temple-interface/RESULT.md#jumping-and-looking-down-in-temple) · [Midair save and restore](https://github.com/chrissotraidis/montezumasreturn/blob/8a42276/docs/N64_SAVES.md#pausing-and-cold-loading-in-the-middle-of-a-jump)

At the Dragonfly entrance, the ceiling-to-wall edge in the earlier Gopher64 perfect run matched the original Mac camera within 0.125 cartridge pixels vertically. The average ceiling and wall colors differed by at most 2.14 levels per channel out of 255. [Entrance comparison](https://github.com/chrissotraidis/montezumasreturn/blob/41f79bb/docs/evidence/N5/dragonfly-water/RESULT.md#entrance-view-against-the-native-mac-renderer)

On ares, the revised Dragonfly route collected all 60 treasures, beat all nine boss enemies and finished at 54,500 points. It matched all 60,935 host states and averaged 28.24 fps. [Dragonfly results](https://github.com/chrissotraidis/montezumasreturn/blob/dccfee6/docs/evidence/N5/dragonfly-water/RESULT.md#revised-normal-dragonfly-clear-on-ares)

The uninterrupted ares replay collected all 84 Temple treasures, cleared all nine stages, played the 1,530-picture ending, restored Halls results and returned to the final map. All 1,763 scheduled checkpoints matched the host across 437,467 controller inputs. The gameplay mixer submitted 239,094,784 stereo frames with zero clipping or underruns. The Rat Race boss room still dropped to 11.93 fps. [Full campaign replay evidence](https://github.com/chrissotraidis/montezumasreturn/blob/8bbb3d2/docs/evidence/N5/live-campaign-chain/RESULT.md#perfect-temple-through-the-ending-and-final-map) An earlier full run matched all 167 expected room music requests across the nine normal stages. [Audio comparison](https://github.com/chrissotraidis/montezumasreturn/blob/235f9b7/docs/N64_AUDIO.md#room-music-across-the-normal-campaign) All 416 pickup sounds in that run matched the collection tick, object, cue, sample, pitch and centered gain. The standalone Temple gameplay recording also contains all five sounds from a rapid pearl collection, in order and at the expected stereo level. [Temple waveform comparison](https://github.com/chrissotraidis/montezumasreturn/blob/df974cb/docs/N64_AUDIO.md#five-overlapping-temple-treasure-sounds-in-the-gameplay-mix) [Pickup audio comparison](https://github.com/chrissotraidis/montezumasreturn/blob/8357804/docs/N64_AUDIO.md#pickup-sounds-across-the-assembled-campaign) All nine bonus stages also requested the original track and volume in their perfect-result cartridge replays. The assembled build now checks music assets across all 27 layouts, including alternate boss starts. [Bonus music verification](https://github.com/chrissotraidis/montezumasreturn/blob/3395658/docs/N64_AUDIO.md#bonus-music-and-alternate-boss-starts)

The latest Temple collision change reproduced every gameplay row across 435,768 recorded inputs in the nine normal stages. In the host benchmark, it reduced CPU time for the opening’s captured edge queries by 19%. Its effect on Android frame rate is still under test. [Collision benchmark and campaign checks](https://github.com/chrissotraidis/montezumasreturn/blob/6ed5933/docs/evidence/N64_DEMO/temple-interface/RESULT.md#comparing-edge-distances-in-temple-collision-queries)

A fresh GitHub checkout and empty conversion caches reproduced the collision revision’s standalone and campaign ROMs byte for byte, including the ending. [Rebuild checks and ROM hashes](https://github.com/chrissotraidis/montezumasreturn/blob/f796d51/docs/LEGAL_AND_RELEASE.md#rebuilding-the-squared-distance-revision-from-github)

The latest Temple build accounts for air resistance and the floor’s remaining contact as Max jumps. Across 24 cave jumps from the ordinary entrance, the host matched the native Mac attack phase on 3,509 of 3,510 updates. Two host runs then completed Temple with all 84 treasures, and six saves from the previous revision restored across the change. The Android cartridge check is queued. [Jump, stomp and save results](https://github.com/chrissotraidis/montezumasreturn/blob/f64b51c/docs/evidence/N64_DEMO/temple-interface/RESULT.md#takeoff-speed-and-the-last-stomp-frame)

With first-person controls enabled, the host simulator collected every treasure in all nine bonus stages. Twelve cold loads reproduced every remaining gameplay state through the results screens, including saves immediately before and after a three-gem pickup in GEMBOX. [Bonus routes and save verification](https://github.com/chrissotraidis/montezumasreturn/blob/f2b2df5/docs/evidence/N5/bonus-stages/RESULT.md#bonus-clears-and-cold-loads-with-first-person-controls)

On the nine recorded perfect bonus routes, six averaged at least 30 fps in ares. WHIRL averaged 24.86 fps, ANGLES 26.88 and GEMBOX 23.98. TOP averaged 31.24 fps overall but dipped to 29.47 over its opening 1,000 inputs. All nine delivered stereo audio with zero reported mixer underruns. [Bonus pacing and audio measurements](https://github.com/chrissotraidis/montezumasreturn/blob/d40a526/docs/evidence/N5/bonus-stages/RESULT.md#perfect-route-audio-and-frame-pacing)

On the current renderer, moving particles can reuse the set of models and animations already needed by nearby objects. In the first 60,000 inputs of the perfect Dragonfly route, full object scans fell from 9,981 to 62 with the same selections. Ares measured 31.13 fps over Temple versus 31.18 before, with four identical sampled framebuffers. The latest development build also saves 15,104 bytes of graphics matrices in Temple and 32,512 in Dragonfly by skipping allocations for invisible objects. [Renderer measurements](https://github.com/chrissotraidis/montezumasreturn/blob/74fb985/docs/N64_PROFILING.md#model-residency-while-particles-are-active) A fresh GitHub checkout of the first-person lighting revision reproduced both interactive ROMs and the Android ZIP byte for byte from private retail inputs. [Clean rebuild evidence](https://github.com/chrissotraidis/montezumasreturn/blob/74432e3/docs/LEGAL_AND_RELEASE.md#rebuilding-the-first-person-lighting-revision)

The standalone Temple save reader restored a late walking pose and matched all 3,014 host states through the perfect exit. A second check with the newer save damaged recovered the previous generation and reached the same exit. [Temple save and animation results](https://github.com/chrissotraidis/montezumasreturn/blob/1fc47c7/docs/N64_SAVES.md#standalone-temple-walking-pose-at-the-late-place-save)

Across all 1,530 ending frames, the decoded cartridge picture differed from the resized retail video by an average of 4.59 RGB levels out of 255. The stereo track matched the reference duration sample for sample. [Ending comparison](https://github.com/chrissotraidis/montezumasreturn/blob/e4d5a12/docs/evidence/N5/ending/RESULT.md)

The current assembled player waits for queued ending audio to finish before returning to Halls. Its linked movie and stereo track match both campaign replay cartridges byte for byte. The revised transition is awaiting cartridge verification. [Ending audio and rendered-picture checks](https://github.com/chrissotraidis/montezumasreturn/blob/3a81362/docs/evidence/N5/ending/RESULT.md#playing-the-soundtrack-through-the-final-black-picture)

In the first Temple fall, the portable simulation matched Max’s position at every one of the 11 native Mac updates. Seven rendered Android frames also tracked the native boot highlight to within one pixel in both axes. [Native Temple opening checks](https://github.com/chrissotraidis/montezumasreturn/blob/5664854/docs/evidence/N64_DEMO/temple-interface/RESULT.md)

**Standalone Temple on virtual Android.** A recorded controller run from New Game collected all 84 treasures, scored 65,450 and restarted through Play Again. All 152 checkpoints matched, and the mixer delivered 39.9 million stereo frames with zero clipping or underruns. The median was 31.13 fps, with 93 of 257 windows below 30. The slowest stretch was the FLEX fight at 11.56 fps. Desktop ares and virtual Android also slowed most in FLEX on the assembled campaign. [Standalone scorecard, sound and timing](https://github.com/chrissotraidis/montezumasreturn/blob/d4b7b12/docs/evidence/N64_DEMO/temple-interface/RESULT.md#perfect-standalone-temple-on-virtual-android-with-the-lair-collision-build) [Campaign timing](https://github.com/chrissotraidis/montezumasreturn/blob/99d596e/docs/N64_PROFILING.md#temple-pacing-across-desktop-and-virtual-android)

**Campaign pacing.** In the assembled cartridge’s Gopher64 timing run, Temple averaged 30.51 fps, Cat 29.49, Lair 27.39, Dragonfly 29.18, Monkey 31.01, Circus 30.59, Spikes 30.58, Rat Race 26.25 and Halls 30.86. The run played all 1,530 ending pictures and returned to the map with zero audio underruns. Rat Race’s slowest measured 1,000-input interval averaged 15.60 fps in the boss room. A newer Temple build examined 31.7% fewer collision-cache entries in the boss room and produced the same 5,509 contacts. Its effect on frame rate is awaiting cartridge timing. A separate facing-direction optimization measured 25.47 fps before and 25.46 fps after in the Temple boss room. [Stage measurements](https://github.com/chrissotraidis/montezumasreturn/blob/829b467/docs/N64_PROFILING.md) On the perfect Temple route in ares, AC was the slowest room with repeated five-second measurements in both builds. It recorded median rates of 24.36 fps standalone and 25.76 fps in the assembled campaign. [Room measurements](https://github.com/chrissotraidis/montezumasreturn/blob/a3ee17a/docs/evidence/N5/temple-polish/RESULT.md#pacing-during-the-perfect-temple-route) The playable renderer now skips a light-list copy when every room light is unchanged. The focused AC timing comparison is pending. [Renderer checks](https://github.com/chrissotraidis/montezumasreturn/blob/abe669a/docs/evidence/N5/temple-polish/RESULT.md#measuring-the-playable-renderer-in-ac)

**Hard landings.** The development build reproduces the Mac game’s three-second dizzy recovery, including walking, turning and the camera’s pitch oscillation. The host simulator restored saves during recovery and completed all nine normal stages and nine perfect bonuses. On ares, the revised Lair cartridge opened the earned Cat save, matched all 48,960 inputs through Lavalord, and entered Dragonfly with all three hats. [Lair route, picture and audio checks](https://github.com/chrissotraidis/montezumasreturn/blob/71b578d/docs/evidence/N5/live-campaign-chain/RESULT.md#hard-landing-lair-from-an-earned-cat-save) The N64 camera eases out of the downward fall over roughly a quarter-second and reproduces the recovery roll while coasting and turning. Two cold boots on ares restored the moving view from separate Controller Pak notes and matched the first 20 displayed orientations after each load. [Mac comparisons and route results](https://github.com/chrissotraidis/montezumasreturn/blob/ef92c45/docs/N64_PHYSICS.md#n64-hard-landing-recovery)

**Android compatibility.** The RDP compatibility campaign reached New Game and rendered the playable Temple opening on an Android 15 arm64 virtual device using the ParaLLEl-N64 core, Angrylion graphics and CXD4 RSP. Both compatibility builds include a game-specific RetroArch options file. The Android transfer ZIP combines both cartridges, their matching options and a short touch-control guide. [Build the private Android ZIP](https://github.com/chrissotraidis/montezumasreturn/blob/74432e3/docs/N64_DEMO.md#transferring-both-builds-to-android) The Android core test drove an emulated controller for over 39 seconds of stage time. A second run entered the Temple cave and paused there. The Android title art, cave HUD and pause choices matched the corresponding desktop RetroArch regions within five average levels per RGB channel. In the unmodified RetroArch 1.22.2 Android app, the on-screen Start button opened the game menu, selected Start Temple, paused in the cave and resumed. The standalone Temple core also cold-loaded a new Android save and an earlier desktop save, with stereo audio after both loads. On the same virtual device, the standalone Mupen64Plus-AE app imported the standard ROM, then aborted during startup and returned to its gallery. On a separate FZ interpreter test, a private build got past the cartridge read and reached graphics initialization, where its signal processor timed out before the first frame. A private FZ core experiment got past two interrupt failures and loaded the opening room, but its five output frames were black. Stock FZ still fails at startup. [FZ startup measurements](https://github.com/chrissotraidis/montezumasreturn/blob/a13d86d/docs/evidence/N64_DEMO/android-mupen/RESULT.md#separating-the-fz-signal-processor-and-display-processor-failures) A virtual controller matching the original Android Razer Kishi was recognized on port one. With the bundled settings, the expected labels are A to jump, X to kick, L2 to punch and Function Right for Start. Testing with a physical Kishi and a complete playthrough on a physical Android device remain open. [Kishi controller results](https://github.com/chrissotraidis/montezumasreturn/blob/f9d2228/docs/evidence/N64_DEMO/android-mupen/RESULT.md#original-android-kishi-controller-profile) [Installing the per-game profile](https://github.com/chrissotraidis/montezumasreturn/blob/05871a2/docs/N64_DEMO.md#loading-the-parallel-settings-for-one-game) · [Android results and exact settings](https://github.com/chrissotraidis/montezumasreturn/blob/dccfee6/docs/evidence/N64_DEMO/android-mupen/RESULT.md#retroarch-app-touch-entry-on-android-15) · [Desktop ParaLLEl setup](docs/evidence/N64_DEMO/parallel-temple/RESULT.md)

On the Android 15 virtual device, the stock RetroArch app saved the full campaign using touch alone. The current campaign ROM reopened that earlier save at exactly 17.743933 seconds. Max walked forward, jumped and paused again using the touch overlay. In a separate Android core test, the campaign also loaded an earned ares Cat Caves save, retained it when saving again, and recovered it when the newer note in a test copy was damaged. [Android touch and save checks](https://github.com/chrissotraidis/montezumasreturn/blob/756d39e/docs/evidence/N64_DEMO/android-mupen/RESULT.md#cold-upgrading-standalone-temple-and-campaign-stage-saves)

**Older campaign saves.** On the current portable core, the earned Lair boss save replayed its original 1,092 inputs through the exit. The Dragonfly and Monkey Madness opening saves played through their bosses in 49,708 and 45,191 ordinary inputs. The historical Monkey boss save also matched its full 1,800-input recording. [Lair](https://github.com/chrissotraidis/montezumasreturn/blob/3fc624c/docs/evidence/N5/lair-dragonfly-transfer/RESULT.md#cold-upgrade-of-the-earned-lavalord-note) · [Dragonfly](https://github.com/chrissotraidis/montezumasreturn/blob/cb9d6fa/docs/evidence/N5/dragonfly-monkey-transfer/RESULT.md#playing-both-historical-dragonfly-saves-on-the-current-core) · [Monkey Madness](https://github.com/chrissotraidis/montezumasreturn/blob/b18c32f/docs/evidence/N5/monkey-circus-transfer/RESULT.md#historical-monkey-saves-on-the-current-portable-core)

The earned Circus opening save reached King George and the exit in 43,050 inputs. Opening saves for Spikes, Rat Race and Halls also reached their normal exits. On all three, correcting Max’s saved heading with the controller brought the route back into step with the fresh-start recording after 19 inputs. [Late-stage save results](https://github.com/chrissotraidis/montezumasreturn/blob/5c4155d/docs/evidence/N5/rat-halls-transfer/RESULT.md#opening-saves-for-spikes-rat-race-and-halls)

</details>

## Highlights

- The complete original campaign: all nine stages and the finale played through
  natively on Mac, and replayed tick for tick on iPhone and iPad Simulator.
- **Resolution** from the original software renderer: 320 × 200 as shipped,
  640 × 480, or 800 × 600 (the default on Mac and iPad). These are the game's own
  modes, drawn by its own renderer, and a sharp-pixel filter keeps the enlarged
  image crisp at any window size.
- A native **three-dot menu** on every platform for display, controls, audio and
  help. On Mac it opens from the corner of the game window and from the **Game**
  menu in the menu bar.
- Xbox-style controller support on Mac, iPhone, and iPad, with the same mapping
  everywhere and hot-plugging. The right stick holds the view where you leave it,
  and the left stick drives the cursor in the original menus.
- Keyboard and mouse on Mac, and on iPad or iPhone with a hardware keyboard and
  pointer: WASD movement and captured-mouse look.
- GalaxyPad-style touch controls on iPhone and iPad: two sticks, a D-pad, a face
  cluster, an editable layout, and the original menus answer direct taps.
- Files import on iPhone and iPad that checks all 154 disc files, repairs a damaged
  copy, and keeps your player profiles when the disc changes.
- A **Balanced** game view on phones and tablets that enlarges the 3D scene and
  keeps the original stone HUD panels for health, air, treasure, score, and lives.
- A brief **✓ Saved** notice whenever the game writes your save.

## Install status

| Target | Current status | Best path today |
|---|---|---|
| **N64 emulator** | **Temple verified in ares v148 and Gopher64 v1.2.2** | [Current cartridge and controls](docs/REVIEW_HANDOFF.md) or [build from your disc](docs/N64_DEMO.md). The assembled nine-stage preview completed an uninterrupted Gopher64 run. |
| **Apple Silicon Mac** | **Campaign verified** | [Build from source](#apple-silicon-mac). The full campaign finished natively from a fresh profile. |
| **iPhone and iPad** | **Runs on iPad Pro; Simulator campaign verified** | [Build and sign your own copy](#iphone-or-ipad). On an iPad Pro the app imported the ISO, created a player, and played Temple at 800 × 600 with the original HUD panels, a Look stick that holds the view, and the original Pause menu by touch. iPhone hardware, a physical controller on iPad, and long sessions are still to be tested. |
| **iPhone and iPad Simulator** | **Available for development** | [Simulator build](#iphone-or-ipad-simulator). Simulator results are not physical-device proof. |
| **PadMint** | **Recipe ready, not listed yet** | [`padmint.json`](padmint.json) builds the iPhone and iPad IPA or the Mac app from your disc. [Publishing steps](docs/PADMINT.md) cover joining the [PadMint](https://github.com/chrissotraidis/padmint) catalog. |
| **App Store / TestFlight** | **Not planned** | Every copy is a personal build from your own disc. |

## Get Montezuma's Return!

Every copy is a personal build. The build reads your disc to translate the game's
code for ARM64, so no download can contain a playable app.

You need:

- a Mac with Apple Silicon (M1 or newer);
- [Xcode](https://apps.apple.com/app/xcode/id497799835), opened once, with its
  iOS platform added if you want the iPhone and iPad app;
- Homebrew tools: `brew install cmake ninja bison sevenzip openjdk@17 python@3.13 rustup`,
  then `rustup-init`;
- your own U.S. retail V1.29W disc image (see below).

The first build downloads the pinned Recomp Toolkit and the Ghidra 11.1.2
analyzer it uses, then translates the game. Expect it to take a while and to
use about 15 GB of disk.

### Required disc

Use the English U.S. Windows retail release (WizardWorks, 1998), version 1.29W,
as a complete ISO:

| File | SHA-256 |
|---|---|
| `Montezuma's Return! (USA).iso` (255,111,168 bytes) | `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af` |
| `DATA/wmonte.exe` | `14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b` |

Other regions, the European release, demos, and the 3Dfx executable are not
supported yet. See [Inputs](docs/INPUTS.md) and the [region notes](docs/REGION_MATRIX.md).

## Build from source

Put the ISO at `ref/Montezuma's Return! (USA).iso`, then check the tools:

```sh
git clone https://github.com/chrissotraidis/montezumasreturn.git
cd montezumasreturn
./scripts/doctor.sh
```

### Apple Silicon Mac

```sh
./scripts/build_native.sh
open build/native/MontezumaReturn.app
```

The first time it opens, the app asks for your ISO and checks it. After that it
remembers the file and mounts it read-only as the game's CD each time you play.
You can move `MontezumaReturn.app` to Applications. To choose a different
image, use **••• → Help → Choose Another Disc…**. For development,
`./scripts/run_native.py` launches the same app with the repository's ISO and
keeps saves in `local/native-profile/`. At the campaign map, select the gold
**Temple** icon, then **Level Start**.

### iPhone or iPad

The same app supports iPhone and iPad. Connect the device, then build with your
own Apple development team:

```sh
rustup target add aarch64-apple-ios
RECOMP_IOS_TEAM=YOUR_TEAM_ID ./scripts/build_ios.sh --device
xcrun devicectl device install app --device YOUR_DEVICE_ID   build/mobile/device/ios/Release/MontezumaReturn.app
```

For an unsigned package to sign with another tool, use
`./scripts/build_ios.sh --unsigned-device --xcode`. The app does not contain the
ISO, the Windows executable, or the level files; it asks for your disc on first
launch. Its native executable does contain code translated from the game, so keep
your build private. The [mobile guide](port/ios/README.md) covers disc repair,
saves, and signing.

### iPhone or iPad Simulator

```sh
rustup target add aarch64-apple-ios-sim
./scripts/build_ios.sh --simulator
xcrun simctl install "$SIM_UDID" build/mobile/simulator/ios/MontezumaReturn.app
```

Boot one Simulator and set `SIM_UDID` from `xcrun simctl list devices booted`.

## First launch on iPhone and iPad

1. Open **Montezuma's Return!** and tap **Choose ISO in Files**. If exactly one
   ISO is already in the app's Files folder, its name appears with
   **Verify & Import ISO**.
2. When the launcher says **Disc verified**, tap **Start Game**.
3. Tap the original menus directly. The touch keypad opens at the name prompt
   when no hardware keyboard is connected.

The import copies the disc into the app's private storage and checks every file.
A failed or cancelled import keeps the previous disc. **Manage** on the launcher
exports and restores saves through Files.

## Controls and the three-dot menu

| Input | Move and look | Actions |
|---|---|---|
| **Keyboard and mouse** | **WASD** moves and strafes. Click the game to capture the mouse, then move it to look. The original arrow keys still work. | **J** jumps, **K** kicks, **L** punches. Left click punches, right click kicks, middle click jumps. **Esc** opens Pause and releases the pointer. |
| **Xbox-style controller** | Left stick moves and strafes. Right stick looks, and the view stays where you leave it. In menus, the left stick moves the cursor and the D-pad steps through items. | **A / RB** jumps, **B / RT** kicks, **X** punches, **Y** levels the view, **LT** glances down, **Menu** pauses. In menus, **A** chooses and **B** goes back. |
| **Touch (iPhone and iPad)** | Left stick moves and strafes. The yellow stick looks and holds the view. The D-pad sends the original arrow keys. | **A** jumps, **B** kicks, **X** punches, **Y** levels the view, **Z** glances down, and **Start** opens the original Pause menu. In menus, tap an item to choose it. |

Change keyboard bindings in the original **Controls** screen from Pause. With a
controller connected, the touch controls hide; touch the screen to bring them
back, and the next controller input hides them again. A hardware keyboard also
hides them. Choose **••• → Controls → Always Show** to keep them. In the original
menus you tap an item directly, so no on-screen button sits over them, and
**KEYS** appears only when the game asks for a player name. On iPad, Move and
Look sit near opposite lower corners.

The game saves by itself when you create a player, finish a level, reach a Boss
Start checkpoint, or change its Options, and **✓ Saved** appears each time.
Stopping in the middle of a level keeps your last save; the original game has no
manual save slot.

**On Mac**, the **•••** button sits in the bottom-right corner of the game window,
clear of the original HUD, and the same menu appears as **Game** in the menu bar.
Opening it during play pauses in the original Pause menu first. It holds:

- **Display:** Resolution, Smooth Scaling, and Full Screen.
- **Controls:** controller status and button and keyboard guides.
- **Help:** Choose Another Disc and About, then **Quit**.

**On iPhone and iPad**, **•••** holds the game while it is open. It holds:

- **Display:** Game View, Resolution, and Smooth Scaling.
- **Controls:** Edit Layout, Always Show, Auto-Hide, Touch Feedback, and the
  controller guide.
- **Audio:** master volume.
- **Help** and **Stop Game**.

**Start**, just below **•••**, opens the original Pause menu.

Before the game starts, the launcher's **•••** offers Start Game, Display (Game
View and Resolution), Audio, Game Data & Saves, and Help, in the same native style.

## Resolution and display

The original Windows autorun let players choose a resolution before the game
started, and the software renderer draws the whole game at that size. The port
offers the same three modes under **••• → Display → Resolution**, and on iPhone
and iPad from the launcher's **•••** too:

| Resolution | Size | Notes |
|---|---|---|
| Original | 320 × 200 | As shipped. The campaign verification ran here. |
| Sharp | 640 × 480 | Four times the pixels in the 3D view, menus, and HUD. Default on iPhone. |
| **Sharpest** | **800 × 600** | **Default on Mac and iPad.** The largest mode the game's own configuration accepts. |

The game reads the choice when it starts. Changing it during play offers to stop
the game so the new resolution applies on the next start. Saves are unaffected.

On iPhone and iPad, **Game View** changes immediately. **Balanced** enlarges the
3D view and lays the original HUD panels over it, **Original Frame** shows the
whole 1998 screen with its border, and on wide phones in landscape **Full Width**
crops closer to fill the screen. With Smooth Scaling off, the image uses sharp
pixels: each game pixel stays square, and only the seam between two pixels is
blended, so nothing shimmers at odd scales. Smooth Scaling blends everything for a
softer look.

## What works

| Area | Current result |
|---|---|
| Campaign | All nine original stages and the 1,530-frame finale, from a fresh profile on Mac |
| iPhone and iPad | The Simulator replays matched all 313,548 gameplay ticks and all nine saves from the Mac run |
| Rendering | Original software renderer at 320 × 200, 640 × 480, and 800 × 600; Smacker movies decoded natively |
| Controls | Keyboard, mouse, Xbox-style controller, and touch, with original menus answering taps and the pointer |
| Saves | Original V1.29 saves in a private profile, with staged writes and Files export and import |
| Audio | Original music and effects through the native mixer |
| Lifecycle | Background and resume, Control Center, memory warnings, rotation, and controller hot-plugging on iPhone and iPad |
| Physical devices | iPad Pro (12.9-inch, 6th generation): Files import, player creation, the campaign map, and live Temple with touch controls. iPhone hardware, long sessions, and physical controllers remain to be tested |

The [status page](docs/STATUS.md) and [test matrix](docs/TEST_MATRIX.md) record the
exact evidence for each result.

## How it works

Ghidra maps the original `wmonte.exe` once on your Mac. Recomp Toolkit then
translates every function into C that compiles for ARM64, with runtime translation
disabled. The host implements the Win32, DirectDraw, DirectInput, and audio calls
the game makes, presents the game's 8-bit frames through Metal, and keeps the
disc read-only while writes go to a private profile. Port-specific behavior, such
as input mapping, the mobile view, and the menus, lives in patches over a pinned
toolkit revision.

- [Architecture](docs/PORT_ARCHITECTURE.md) · [Original game behavior](docs/GAME_BEHAVIOR.md)
- [Decisions](docs/DECISIONS.md) · [Source and build boundaries](docs/LEGAL_AND_RELEASE.md)

## Frequently asked questions

<details>
<summary><strong>Is this emulation?</strong></summary>

No. The game's x86 code is translated ahead of time into native ARM64 code and
compiled with the host. There is no x86 interpreter, JIT, Wine, or Rosetta at run
time. The host supplies the Windows services the game calls.

</details>

<details>
<summary><strong>Is the game included?</strong></summary>

No. You need your own U.S. V1.29W disc image. The build translates the executable
on your Mac, and the iPhone and iPad app imports the rest of the disc on first
launch. Keep your built app private, because it contains translated game code.

</details>

<details>
<summary><strong>Is 640 × 480 an upscaler?</strong></summary>

No. It is one of the original game's own display modes. The software renderer
draws every pixel at that size, so walls, textures, and text gain real detail.
Smooth Scaling is a separate choice that only affects how the finished image is
stretched to your screen.

</details>

<details>
<summary><strong>Can I download a build?</strong></summary>

No. Every copy is built from your own disc. The repository's PadMint recipe
will let PadMint run the same build from its window once the game is listed.

</details>

<details>
<summary><strong>Does the Simulator result prove it works on my device?</strong></summary>

No. Simulator runs prove the game logic and the iOS host, not device performance
or a particular controller. Physical-device results are listed separately in the
[status page](docs/STATUS.md).

</details>

<details>
<summary>Build and verification commands</summary>

- Force a fresh translation with `./scripts/build_native.sh --regenerate`.
- Test live Mac movement, jump, restart, timing, and shutdown with
  `./scripts/verify_temple.py build/native/temple-check`.
- For offscreen capture, run
  `./scripts/run_native.py --binary build/native/recomp/recomp_headless`.
  Set `RECOMP_FRAMES`, `RECOMP_MAX_FRAMES`, and `RECOMP_MAX_SECONDS` as needed.
- Check unsigned and Simulator packages with `./scripts/verify_ios_packages.py`.
- To force touch controls on in the Simulator, launch with
  `SIMCTL_CHILD_RECOMP_KEYPAD=1 xcrun simctl launch "$SIM_UDID" local.montezumas-return.native`.
- To replay the campaign in the Simulator, build with
  `./scripts/build_ios.sh --campaign-test` and run
  `./scripts/verify_ios_campaign.py "$SIM_UDID" build/mobile/campaign-check`.
- Regenerate the app icons from `port/apple/AppIcon/app-icon-1024.png` with
  `python3 scripts/make_app_icons.py`.

</details>

## Project map

| Path | Purpose |
|---|---|
| [`port/`](port/) | Game configuration, control layouts, native adapters, and patches over Recomp Toolkit |
| [`port/apple/`](port/apple/) | App icon, the Resolution setting, and the Mac three-dot menu |
| [`port/ios/`](port/ios/) | iPhone and iPad launcher, disc import, menu, framing, and HUD |
| [`scripts/`](scripts/) | Doctor, build, launch, audit, and verification commands |
| [`docs/`](docs/) | Status, evidence, architecture, formats, and release boundaries |
| [`third_party/deps.lock.json`](third_party/deps.lock.json) | Pinned toolkit and analyzer revisions |

Game data, generated code, builds, and captures stay in the ignored `ref/`,
`local/`, and `build/` folders.

## Legal and acknowledgements

This port builds on:

- [Recomp Toolkit](https://github.com/wraitii/recomp-toolkit) by Lancelot de
  Ferrière and contributors (MIT), the translator and Windows host;
- [SDL 3](https://github.com/libsdl-org/SDL) (zlib) for windows, input, and
  controllers;
- [FFmpeg](https://ffmpeg.org) (LGPL 2.1 or later) for Smacker movies;
- [Ghidra](https://github.com/NationalSecurityAgency/ghidra) (Apache 2.0) for
  offline analysis, which never ships in the app.

The [release boundaries](docs/LEGAL_AND_RELEASE.md) list every bundled component
and its license.

Montezuma's Return! for Apple Silicon is an unofficial project and is not
affiliated with or endorsed by Utopia Technologies, WizardWorks, Take-Two
Interactive, or any rights holder. Montezuma's Return! and related names and
artwork belong to their respective owners.
