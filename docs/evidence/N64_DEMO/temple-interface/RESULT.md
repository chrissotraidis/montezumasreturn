# Temple interface playtest, November 28

Playable source a027c4f. Build with `bash scripts/n64/demo.sh <fresh-label>`. Use the resulting filesystem for the n4_frontend.z64 controller probe. The ignored temple-ui worktree build holds original-resolution captures in build/ui/final, the previous and revised screens in build/ui/comparison.png and the playable images in build/n64/demo/temple-interface-02.

1. **Title.** The previous stone panel covered the entire lower part of the illustration. The revised three-item menu occupies its lower right. A pointer and a highlight both identify the selection. The logo remains visible, and the menu identifies this cartridge as the Temple demo.
2. **Play.** Previously the game reserved 55 of 240 rows for text and borders, including internal room identifiers. Health and treasure now occupy the upper corners. Health has a continuous fill within five divisions. Air takes the treasure position during immersion and recovery. The segmented silhouette and fill length communicate depletion independently of the color change.
3. **Pause and return.** The first revision placed the statistics over the title artwork. At game resolution the cover and text competed, and the level disappeared. The second revision keeps the frozen room visible, uses the original Temple portrait and frame, and places Max’s hat beside the life count. Score, clock, checkpoint status and the controller menu are available here. The final pass restored fine health increments and identified the demo at title selection.
4. **Controls and Pak.** The controller and keyboard pages pair a binding with its action in adjacent columns. Lettered buttons and the pointer supplement color. Destructive choices still open on Go Back. Long Pak notices have a full-width line.

Nintendo’s Super Mario 64 manual illustrates separate power and collection indicators and describes course navigation on Pause. Its Ocarina of Time booklet ties actions to labeled controller icons. These informed the hierarchy and prompts. The art comes from Montezuma’s Return! [Mario manual](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/nintendo_8/Manual_Nintendo64_SuperMario64_EN.pdf) · [Zelda manual](https://db.hfsplay.fr/files/2019/10/16/Legend_of_Zelda_The_-_Ocarina_of_Time_USA_Rev_B_STMNKpC.pdf)

| Check | Result |
| --- | --- |
| Production .n64 / .z64 | 5,275,648 bytes each. SHA-256 070418e052457cfd2d11edcaa5cb127bad253b32ab74245bbfc7f16def291f36 / 14a4a8d2f17afb0506b4da97dd642fff740ead7a40e2fe3c473d82577e65a699. |
| Gopher64 v1.2.2 | Direct cold open of the production .n64 with 8 MiB. Keyboard Start opened the main menu, entered the opening, paused in the cave and resumed the same scene. |
| ares v148 frontend probe | All 10 screens, 42 captures, 344 frames. One Pak save and two exact stage/position restores. Completion and game-over screens used explicit fixtures. 122,880 mixer samples audited, zero mismatches, clips or underruns. |
| Host checks | 183 tests passed using the installed macOS 12.1 SDK. |
| HUD condition fixtures | Seven sequential draws to one retained framebuffer in ares. Full, 68% and 15% health, underwater with 100% and 18% air, then 75% during recovery. The final recovered frame matches the initial frame pixel for pixel. Raw captures in build/ui/conditions. |
| Physical evidence | N64, analog video, viewing distance, physical controller, flash cartridge and Pak power-cycle pending. Low-health and underwater feedback in a moving scene still need a route playtest. |

## Full-stage feedback pass

The first revised UI left little acknowledgment of treasure and none for reaching a checkpoint. The second pass adds a short brass highlight and sparkle on collection and a 2.5-second “Checkpoint” message in the same corner. The notice reports an earned respawn point. Pak persistence is still an explicit Save Game action. Starting or restoring a game clears old notices. Detailed progress stays in Pause, a pattern also documented in the Donkey Kong 64 booklet on pages 10–11. [Nintendo instruction booklet](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/nintendo_8/Manual_Nintendo64_DonkeyKong64_EN.pdf)

The full Temple replay uses the ordinary controller route, the production HUD and actual completed framebuffers. The low-health sample is in FALL, the first treasure is in WATERWAY, and the checkpoint is in PLACE. The Mac reference matches the order of 28 rooms, 14 score changes, four enemy deaths and the loss of a hat. The first low-health threshold occurs later in the native run. The portable host and cartridge match all 26,526 states with zero position error, finishing at SEEYA with 12,700 points, eight treasures and two hats.

The final build rendered 13,484 frames at 30.55 completed fps, peaked at 7,723,008 bytes and submitted 14,133,760 audio frames without underruns or clipping. Campaign order, regeneration, all 15 pickup cues, music order, memory residency and four paired AV windows passed. Opening and low-health pixels match the prior HUD. Every changed treasure/checkpoint pixel lies inside x=247–304, y=17–32. The comparison revealed a one-pixel overhang in the first checkpoint revision. The final on-cartridge `n4_hud_feedback.z64` test exercises ten retained framebuffer states, including notice expiry, air priority and restoring a save during an active notice.

Production source `5ae93bf` produced 5,275,648-byte images. The .n64 SHA-256 is `9d6869ba75007e1a8b907ffda1c2eca99dd26bbf98932a3d9d0f6676a533fe3a`. The .z64 SHA-256 is `8dc6b84a1836e9e491d056fca0949ba9dc80afdffe77fa2f00164881a9886f05`. All 200 packaged asset files match the first interface revision. Gopher64 v1.2.2 cold-opened the .n64, entered the cave, paused and resumed. Ares v148 retained all 42 previously reviewed frontend images, all ten screens, one Pak save and two exact loads. Physical N64, analog video and Pak power-cycle checks remain pending.

Open the local ZIP or its adjacent extracted folder in `build/n64/review/temple-feedback-20261128/` in the main checkout. Its ZIP SHA-256 is `dbce22f94a42bdabb8fd5b6f8311af12ab50fc7bfb67e5f873ef83687171b061`. The adjacent feedback.png compares the pickup and checkpoint before and after. The full-stage and retained-frame receipts are under `build/temple-ui-route/adaptive/aligned` and `build/temple-feedback-edges/checked` in the Lair worktree. To repeat the full-stage check, run `bash scripts/n64/temple.sh <fresh-label> n4_temple_hud`. To exercise retained frames, use the production filesystem to build `n4_hud_feedback.z64` and run it through `scripts/n64/run_ares.py`.

### Air in a moving scene

The Temple converter reports zero swimming zones and air stayed at 100% for its whole normal route. The shared HUD was therefore tested in the normal Spikes entrance and WORKS pool. Max defeated the opening guard, entered the water, pressed the submerged switch and rose with the pool. The cartridge showed AIR 89% and AIR 64% while submerged, then restored the treasure count on surfacing. Four completed framebuffer and PCM pairs passed, with exact host parity through all 1,819 states. A private comparison sheet is at `build/n64/review/temple-feedback-20261128/swimming.png` in the main checkout. This stage is a separate test cartridge.

To repeat, convert T2.LEV with scene lighting, stage its filesystem as t1, and copy the demo's menu directory into it for the font and sprites. Drive `fixtures.spikes_n64_combat_recovery` with the original Spikes tick intervals. The tested prefix contains 1,818 inputs from normal entry. Build `n5_swim_hud.z64` and use `av_log.py --swim-hud` on the ares log. Rebuilding Spikes also exposed a conversion regression on four maze skulls with a four-clock path. The conversion now preserves their previously playable three-clock motion and reports each omitted fourth rocking rotation. Full four-clock motion is still open. The final host suite passed 185 tests.

### Analog menu input

The previous menu treated stick values −37, −33 and −37 as two separate downward tilts. An ares replay starting from Resume selected Load Game on tick 617 while the intended selection was still Save Game. The new menu engages at magnitude 36 and releases at 24. The first tilt moves once, a held tilt repeats after 18 samples, and subsequent repeats come every six samples. Reversing direction moves immediately. The D-pad takes precedence over the analog stick. Both D-pad directions held together are neutral.

The cartridge probe checks all 34 samples from ticks 610 through 643. Holding the stick when entering Pause leaves Resume selected until it returns to center. The jitter sequence then lands on Save Game, repeats to Load Game and Controls, reverses to Load Game and accepts a D-pad step to Controls. All six selection captures and the unchanged stage clock were recorded. The preceding 42 menu images were byte-identical. The 362-frame frontend run retained all ten screens, one save and two exact restores. The mixer submitted 568,832 frames, with zero clips, underruns or audited mismatches. All 185 host tests passed. Gopher64 v1.2.2 cold-opened the production .n64 and accepted keyboard Start through title, play, pause and resume.

Production source `8bd531c`. Each byte order is 5,275,648 bytes. The .n64 SHA-256 is `5e4ae0d40580050d4ff0a5366b3e9ac3cecfdfdc6db930df10ea0f7caadc32de`. The .z64 SHA-256 is `059e26fbdf525871492854156ce2b17a06e4b357dde163cb77d5f5b80a482d5e`. The private bundle is in `build/n64/review/temple-stick-20261128/` and its ZIP SHA-256 is `073daa3c6f1c9a7742d02545945291fe5839e4093e3e700bc11770c65475c62e`. Baseline and corrected ares captures are in the Lair worktree's `build/stick`. Physical stick wear, spring return and analog display legibility remain hardware checks.

### Five rapid pickups in DRUM

During the normal Temple route, five treasures arrive in 1.039428 seconds. The original highlight stayed on through the whole group. The revised HUD shows the number gained in the current sequence beside the gem after the second pickup. It restores the level total 1.25 stage seconds after the last one. Single pickups keep the usual count. The counter occupies the existing treasure panel. Nintendo's Super Mario 64 manual shows collection counts separate from the health meter on the in-game display (printed pages 16–17). The grouping interval here comes from the Temple route. [Manual](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/nintendo_8/Manual_Nintendo64_SuperMario64_EN.pdf)

The full ares route showed +2 at 326.733093 seconds, +5 at 327.724548 seconds and 6/84 at the sample at 329.259705 seconds. All 26,526 states matched, with zero position error. The cartridge completed 13,484 frames at 30.561223 fps, used at most 7,723,008 bytes, and submitted 14,129,152 stereo frames without clipping or underruns. The stage ended at SEEYA with 12,700 points, eight treasures and two hats. The native event-order, regeneration, pickup cue, music and residency checks passed. Build n4_treasure_burst.z64 with the ordinary full Temple recording and run av_log.py with --treasure-burst. All four completed framebuffer and PCM windows passed. The separate retained-frame test covers batched pickups, expiry, a new group and a save restore during the notice.

All 48 frontend images matched the stick-navigation candidate in ares, with one Controller Pak save and two exact restores. Gopher64 v1.2.2 cold-booted the interactive .n64 through title, play, pause and resume. Physical hardware review is pending. The private bundle and treasure-run.png are in build/n64/review/temple-burst-20261128. Source 5c3763c produced .n64 SHA-256 35acb1229e11feb060194e8ca21786566fddd78a0422afff9698d78122dbe5ad and .z64 SHA-256 278df2c1e7d5dda2f59ae761584167c87ae0bbf69ddfd8b401f31611c8382176. The review ZIP SHA-256 is b4ec6dc5d5eff90104534b669b3188840130564c650b8d24ca4add6b7e2d2d0c.

### Reading the physical controls

At 320×240, the old gamepad help made players match paired buttons to paired actions by order. The keyboard page also showed the controller's B to go back, although the launcher binds that action to X. The new controller screen gives Kick and Punch their own labeled buttons, shows the four C directions as gold arrow buttons and separates the two Pause shortcuts. The keyboard screen now shows X for Back. Nintendo's Super Mario 64 booklet groups its operation guide by the physical control and depicts the C-button directions. The actions and bindings here are Montezuma's own. [Nintendo manual, operation guide and camera controls](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/nintendo_8/Manual_Nintendo64_SuperMario64_EN.pdf)

Source `00e3432` produced the private cartridge in `build/n64/review/temple-controls-20261128`. The ROMs are 5,275,648 bytes. Little-endian SHA-256 is `3c96584a494756346648bb8c6aa0e63cf3dd97190a9f9b70de81b73ef9de56c3`, big-endian SHA-256 is `46d875d7be1163fd5c1255e39978ef642d256daeaffaae6d2ba812166141ba0d` and ZIP SHA-256 is `96b3d246fd8db2c865dc9a5bb63333e4b5c5862a1e7acc9d26adf31e1154da89`.

Ares v148 exercised ten frontend screens in 362 frames, including one Pak save and two exact restores. Frames 244 and 252 show the revised controller and keyboard pages. The other 46 images match the previous rapid-pickup build exactly. The production filesystem also matches that build byte for byte. Its full-stage pacing and audio measurements are recorded above. Gopher64 v1.2.2 cold-opened this revision's production .n64 and accepted Start through title, play, pause and resume. Physical controller feel and analog display legibility remain pending.

### Keyboard preset and stock Gopher64

The help screen now says “ARES KEYBOARD PRESET”. The controller page labels the alternate help “Ares keys”. Gopher64 defaults differ from the bindings in the bundled ares launcher. On the actual production .n64 in Gopher64 v1.2.2, Return entered the main menu, two S presses selected Controls, Return opened the physical-controller guide, C changed to the ares preset page, and Left Control returned to the main menu. The same session entered Temple, paused and resumed. The nine window captures are in `build/legend/preset-gopher` in the Lair worktree. [Gopher64 default keyboard setup](https://github.com/gopher64/gopher64/wiki/Default-Keyboard-Setup)

The ares v148 frontend probe again covered ten screens, one Pak save and two exact restores. Of the 48 retained images, only frames 244 and 252 changed. An additional direct little-endian cold boot in ares reached the retail title on the preceding controls build. The macOS per-process software key events in that direct ares experiment did not advance the title. Actual stock-emulator navigation above was verified in Gopher64.

Final source `717cbac`. The private bundle is `build/n64/review/temple-controls-preset-20261128`. SHA-256 is `a13c34eb73942a6ee74ba5a7fa2d827898c041cf35c1c57c1a9157ceba469596` for the .n64, `b0239119dc479740b2fa9db6a48eefbf7d9ebbfc19c94896962594d8d8204162` for the .z64 and `4c0a7623c831c890ff38392507c0ef0fc416fd26470b081aa3f9f349310f7500` for the ZIP. Its gameplay filesystem matches the full-route rapid-pickup candidate.

### Temple pause, title and results

Source `d64c15b`. The previous pause capture placed a flat sidebar against a separate score box and omitted the collected/available treasure total. The revised screen groups the portrait, score, treasure and hats beside the six ordinary actions. Time and checkpoint status stay visible. The title menu and both result screens reuse the edges of the retail level portrait around its original stonework. The selection has a pointer and contrasting backing. All four corners retain their authored pixel size. Nintendo’s Donkey Kong 64 booklet describes using Pause to check collection progress (pp. 10–11). The portrait and frame are from Montezuma's own retail level selector. [Nintendo instruction booklet](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/nintendo_8/Manual_Nintendo64_DonkeyKong64_EN.pdf)

The existing native menu capture in `build/native/menu-probe/contact.png` shows the retail title followed by a stone background and an expanding gold frame. The N64 title keeps the illustration visible behind a compact frame and opens immediately on controller input. On Pause the frozen room remains visible around the tablet.

The ares v148 frontend probe exercised 362 frames and ten screens. One Pak save and two exact restores passed. Of 48 framebuffer captures, 31 changed and 17 matched the previous candidate exactly. Both end screens used fixtures. The mixer submitted 579,072 frames without clipping or underruns and all 122,880 audited samples matched. Gopher64 v1.2.2 directly cold-opened the production .n64, entered the cave with Start, paused and resumed. Production assets match the controls-preset build byte for byte. Physical display and Controller Pak power-cycle checks remain open.

The private review ZIP, extracted ROMs and 320×240 comparison sheet are in `build/n64/review/temple-tablet-20261128/` in the main checkout. The .n64 SHA-256 is `615bec212df56f11a6bc5ef9485b52f52deee80de19786d4d200dfe693ead5b8`. The .z64 SHA-256 is `b1992abcb9fb5f3d8e80ed02c3f867dd238175e7d197227ea1c561d41a1c7b7f`. The before/after sheet compares actual title and pause frames. Stock captures and the end-screen samples are under `build/review` in the private temple-pause worktree.

### Return selection

The first tablet still returned the cursor to Resume or Start Temple when backing out of Controls or a confirmation. Returning now restores the action the player came from, including after a failed in-play load. Opening a destructive confirmation still selects Go Back. Opening Pause from gameplay still selects Resume. In Gopher64 the ordinary production cartridge opened Controls from the title, switched guides, returned to Controls, wrapped down to Start Temple, then entered the cave, paused and resumed. In ares, all ten screens, the save and two loads passed. Capture 258 now selects Controls on returning to Pause. The other 47 retained captures match the first tablet. Audio counters recorded 578,560 frames with zero clips, underruns or audited mismatches.

Playable source `f623e9c`. The final private bundle and both comparison sheets are in `build/n64/review/temple-tablet-focus-20261128/`. SHA-256 is `2b9c20e66ea815440665db01bfc904867357cdbe5551f6d6e02fc3642675bbbe` for the .n64 and `bc95cc68402723601ce051a2353a282cc448c7ee4cb6521f5c31e73b6c530fd8` for the .z64.

### Full Temple route with the tablet artwork and Circus audio changes

The integrated engine built from `cf68c2d` with the effect mixer revision subsequently recorded in `271e895` completed the ordinary Temple controller recording in ares v148 with 8 MiB and SDL audio. A fresh host run reproduced the 26,525 controller updates byte for byte. All 26,526 cartridge states matched the fresh host and the previous host with zero position error. The cartridge reached SEEYA with 12,700 points, eight treasures and two hats. The native reference checks passed for the 28-room sequence, all 14 score changes, four kills, the loss of a hat and checkpoint regeneration.

All four paired framebuffer and PCM windows passed. Opening, low health, first treasure and checkpoint matched the previous aligned run pixel for pixel at 320×240. Opening PCM also matched byte for byte. Audio in the three later windows differed from the prior recording. Music order and all 15 pickup sound cues passed. The mixer submitted 14,049,280 stereo frames with zero underruns or clipped samples. All 30,720 audited samples matched the mixer output. All 13,512 residency checks passed.

The run completed 13,484 frames at 30.735 fps and peaked at 7,723,008 bytes. Eight of the 25 measured intervals between consecutive 1,000-input progress reports averaged below 30 fps. The slowest interval ran at 21.729 fps from ticks 24,000 through 25,000, covering the checkpoint and regeneration sequence. The ordinary menu and Controller Pak flows have their separate frontend results above.

The private campaign-links worktree holds the recording, framebuffer/PCM captures and gate reports under `build/temple-integration/candidate`. The test cartridge SHA-256 is `524ae9d34492f55448645123f02137c5195de6ff76b170164cbce6288280a1a7`. Reproduce against the reviewed Temple filesystem with `n4_temple_hud.z64`, the adaptive Temple recording and the checks in `scripts/n64/temple.sh`.

### Integrated playable cartridge

Build `271e895` includes the tablet, restored cursor, current campaign runtime and pitch support. Two clean production builds produced byte-identical ROMs and all 200 staged files. The 48 frontend images from the integrated ares probe match the focused UI build. Stock Gopher64 opened the raw .n64, navigated both controller guides, backed out to the selected item, entered Temple, paused and resumed. The review ZIP and comparison images are under `build/n64/review/temple-integrated-20261128/`. The .n64 SHA-256 is `9c2beb6213bbcfb75eb1b21af7ea8c25c70ed42613932577a5455423e8eb7a93`; the .z64 SHA-256 is `b6d5ee08f45fbb5ad56761a9d88318ff6b525d361108ffccb30e375f4f5146de`. The ZIP SHA-256 is `2f1d05475b2b020f2f4ebfae91a5406f33a5279c75c383ee4c27897f1d4de7f8`.

#### Where the frame rate drops

The progress log counts frame submissions every 1,000 controller updates. The table compares the eight sub-30 intervals between consecutive reports with the earlier aligned Temple replay, driven by identical inputs. The completion fence confirms every submitted frame presented by the end of each run. The progress logs do not timestamp individual presentations.

| Input interval | Integrated fps | Earlier fps | Rooms occupied in order |
| --- | ---: | ---: | --- |
| 4,000–5,000 | 26.94 | 26.76 | FLEX |
| 6,000–7,000 | 28.83 | 28.42 | FLEX, CURVE, ENTERT |
| 14,000–15,000 | 29.73 | 29.22 | BRIDGE, EXIT |
| 15,000–16,000 | 27.10 | 26.69 | EXIT for 62 updates, then JEFFER for 938 |
| 16,000–17,000 | 27.25 | 26.82 | JEFFER |
| 18,000–19,000 | 29.28 | 29.08 | EXIT for 971 updates, then DRUM for 29 |
| 24,000–25,000 | 21.73 | 21.20 | PLACE |
| 25,000–26,000 | 26.97 | 26.19 | PLACE for 967 updates, then TREASURE for 33 |

Startup to the first report was also below target at 27.32 fps (earlier 27.18). The final 525 updates averaged 42.38 fps as the replay recovered accumulated delay. The pacing clock uses an absolute deadline. The PLACE interval accumulated 7.07 seconds of delay: 23.06 emulated seconds for 15.99 stage seconds. The repeat confirms this stretch was also slow before the tablet and Circus mixer changes.

The checkpoint and its framebuffer capture occurred at state 23,899, **before** the slowest interval. Max was already in PLACE. During the interval he took damage, hit GOG and regenerated at state 24,818. No room residency change occurred. The next interval includes more combat, GOG reaching zero health at 25,275 and the 5,000-point award at 25,381. The native Mac reference has the same order, checkpoint → regeneration → boss award, at native ticks 22,022, 24,079 and 25,189. Those are separate native inputs and timings.

The longest campaign update was 0.178 ms at the respawn. The longest whole-route draw (41.778 ms) occurred in EXIT, the longest scene submission (35.663 ms) in NSHOOT and the longest asynchronous completion fence (23.211 ms) in BRIDGE. FLEX includes the maximum single particle update (23.194 ms). Only whole-route section totals and one maximum per section survive in the receipt, so it cannot identify which phase accumulated the seven seconds in PLACE.

The next probe should replay the same normal inputs and record snapshots every 60 updates from 23,000 to 26,000. Capture deltas for player body and collision sweeps, actors, particles, scene submission, audio pumping and sampled RSP/RDP activity. Record submitted and presented counts separately, along with intervals between actual completion callbacks, deadline lag and room residency changes. Mark the checkpoint, damage, regeneration and boss defeat in the same tick domain. Collect the same measurements across 4,000–5,000 and 15,000–17,000 for the two sustained single-room comparisons. Buffer the measurements during play and emit them after the final fence.

### Retail health meter and Expansion Pak review

The original game stores a 128×8 carved rail in HEALTHFR.BMP and a 112×3 red-to-green fill in HEALTH2.BMP. At 320×240, the previous N64 version drew two straight gold rules around flat green rectangles. The new conversion keeps the end caps, compresses the center and places the original gradient in five wells beside the heart. A second cartridge pass darkened the empty wells individually so all divisions remain visible at 15% and zero health. The two meter states share one RGBA16 texture upload (4,032 bytes). The private cartridge filesystem adds one 1,775-byte sprite. Its other 200 files match the previous reviewed build.

Source `65c0fcc` passed 192 host tests. Ares v148 rendered 23 retained HUD frames including full, 68%, 15%, 14%, zero and recovery. Returning to 14% and full restored each prior image exactly. Seven separate health and air fixtures restored the original frame on recovery. On the full ordinary Temple controller route, all 26,526 host and MIPS states matched with zero position error through SEEYA, 12,700 points, eight treasures and two hats. All four captured scenes changed only within x=18–91, y=18–31. The route presented 13,484 frames at 30.761 fps, with a peak allocation footprint of 7,727,104 bytes, 4,096 above the previous candidate. Campaign order, regeneration, music, pickups, memory residency and four AV windows passed. The mixer submitted 14,037,504 stereo frames with zero clipping, underruns or audited sample mismatches. This whole-stage average leaves the previously recorded slower local windows open.

Source `aed3523` combines the health HUD with the pre-allocation Expansion Pak screen. The rebuilt route probe had the same stripped executable and DragonFS as the completed run. The combined 8 MiB frontend probe passed ten screens, one Pak save and two exact restores. All 48 images matched the health candidate. Seven differ from the prior integrated release, only within the meter. Gopher64 v1.2.2 cold-opened the production little-endian ROM and entered, paused and resumed the cave. Ares also passed the 4 MiB startup check on this exact ROM. Stock RetroArch with ParaLLEl-N64 reported 4 MiB and showed the same instruction screen. The physical N64, analog video and Pak power-cycle check remain pending.

Private review folder `build/n64/review/temple-health-20261128/` contains the extracted bundle, verified ZIP, before/after gameplay captures and 4 MiB screenshot. The .n64 SHA-256 is `9b45ebb8684173a3b7487c48d15b59d67036bb182e071ffddb4b9acd30387bef` and the .z64 SHA-256 is `96a3d1e0a782b4e3ad3899122b298653cc147ac0bfee10abc398a5d94416e97f`. A clean sibling build reproduced the stripped executable and DragonFS; the embedded symbol file and whole-ROM hashes differed. The handoff identifies the tested image. The capture, audio and profile receipts reside under `build/health03` and `build/health-combined` in the temple-health-art worktree.

### Private timing probe around the Temple boss

Two diagnostic cartridges replayed the same inputs and production assets from `775e573` in the isolated temple-pacing worktree. They retained timing counters every 60 inputs and at event boundaries, then emitted them after the presentation fence. The first sampled the RSP and RDP every millisecond during logic, drawing and pacing. The second also timed room and object drawing separately and sampled the existing room-light cache counters. Both reached SEEYA with all 26,526 states matching the host exactly. All four framebuffer/PCM windows and audio counters passed. The sampling builds ran at 29.84 and 29.92 fps versus the integrated build's 30.735 fps, so the figures below compare intervals **within** each diagnostic.

| Inputs | Rooms | Scene submission (ms/input, first probe) | Shading cache misses (second probe) | Time on misses (ms/input) | Object drawing (ms/input) |
| --- | --- | ---: | ---: | ---: | ---: |
| 2,000–3,000 | ENTER | 3.17 | 1 | 0.002 | 1.08 |
| 4,000–5,000 | FLEX | 4.29 | 128 | 0.314 | 2.92 |
| 16,000–17,000 | JEFFER | 6.01 | 500 | 2.102 | 2.18 |
| 23,000–24,000 | EXIT → TOJAG → PLACE | 1.89 | 1 | 0.011 | 0.85 |
| 24,000–25,000 | PLACE | 11.26 | 413 | 5.127 | 3.11 |
| 25,000–26,000 | PLACE → TREASURE | 7.84 | 254 | 3.077 | 2.31 |

During the 24,000–25,000 interval, all 5.127 seconds of missed-cache room shading belonged to PLACE. Total room submission took 6.261 seconds. Player-update time was 6.19 ms/input, compared with 6.35 in the preceding interval. The average asynchronous RDP completion fence was 12.26 ms and the longest gap between completion callbacks was 66.81 ms. The RDP was busy in 41.5% of all samples and in 48.6% of samples taken during CPU logic, showing overlap. Adding the fence duration to CPU time would count some work twice. Every interval boundary had at most one pending presentation.

In PLACE the 817 inputs through regeneration averaged 10.72 ms/input in scene submission. The next 183 averaged 13.68. After the boss award the remaining 620 inputs through 26,000 averaged 4.83. Both before and after regeneration, repeated room shading and object drawing account for much of the added scene time. The PLACE room shader is the largest measured part of that increase. The traces do not assign every millisecond to one cause. Private patches, ROMs and 465 snapshots per run are under `build/attribution` and `build/shading` in the temple-pacing worktree.
