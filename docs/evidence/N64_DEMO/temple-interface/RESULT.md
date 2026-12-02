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

The full ares route showed +2 at 326.733093 seconds, +5 at 327.724548 seconds and 6/84 at the sample at 329.259705 seconds. All 26,526 states matched, with zero position error. The cartridge completed 13,484 frames at 30.561223 fps, used at most 7,723,008 bytes, and submitted 14,129,152 stereo frames without clipping or underruns. The stage ended at SEEYA with 12,700 points, eight treasures and two hats. The native event-order, regeneration, pickup cue, music and residency checks passed. Build n4_treasure_burst.z64 with the ordinary full Temple recording and run av_log.py with --treasure-burst. All four completed framebuffer and PCM windows passed. The separate retained-frame test covers batched pickups, expiry, a new group and a save restore during the notice. All five pearl sounds are also measurable in the retained gameplay mix. [Stereo waveform comparison](../../../N64_AUDIO.md#five-overlapping-temple-treasure-sounds-in-the-gameplay-mix)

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

### Reproducible production ROMs

Source `04551d1` produced byte-identical whole .n64 and .z64 images in two separate clean worktrees, using different output labels. The executable, full 201-file DragonFS and complete symbol table all matched. The executable and filesystem also match the previous reviewed health cartridge. The only changed ROM contents are the embedded debug records and their archive metadata. Development probes continue to use the SDK symbolizer configuration.

The previous mismatch reproduced when running libdragon’s installed n64sym 24 times against one identical unstripped ELF. GNU binutils 2.45’s DWARF lookup in `bfd/dwarf2.c` selects between tied address ranges using the host allocation address. In the two historical tables, four mixer PCs omitted an inline caller. Even a single GNU addr2line lookup of 0x80066468 against the same ELF varied between invocations. Suppressing inline callers still left 19 differing instruction records in a separate-checkout build.

The production build now gives libdragon’s n64sym the original cross-objdump for finding instructions, and LLVM’s addr2line for DWARF resolution. It retains all exception sites, source lines, function names and inline callers. All 24 repeated symbolizations matched, and the pinned SDK's n64symdump decoded 46,845 records. At the test address it records both mixer_fx15_scale inline frames and their enclosing mixer_channel_volumes caller. LLVM 18.1.8 and the reference LLVM 20.1.8 produced the same symbol table on this executable. See the [build prerequisites](../../../N64_DEMO.md) to select the resolver.

Gopher64 v1.2.2 directly opened the reviewed .n64 with 8 MiB, entered the cave, paused and resumed. Ares v148 passed the 4 MiB gate on that image. RetroArch/ParaLLEl-N64 reported 4 MiB and displayed the Expansion Pak card; its timed capture process was stopped after the guest halted on the card. The 8 MiB ares frontend probe covered all ten screens, a Pak save and two exact restores. All 48 framebuffer captures matched the previous reviewed health build. The full Temple playthrough receipt above applies to the matching game executable and assets; this diagnostics-only release did not repeat the full route. All 192 host and 10 script tests passed.

The private bundle in `build/n64/review/temple-reproducible-20261128/` contains the verified ZIP and the extracted standalone cartridge. The adjacent independent-receipt.json identifies the two ROMs, stripped executable, full DragonFS and diagnostic table. The .n64 SHA-256 is `7e5eade5f4a55eeb7d952f629c4a1019076b5870a8d629dca7f9eb9f50a6965d`, the .z64 SHA-256 is `8579ae0a0532f00259a804a51e39922a2e52356e7ad845795c4bf5907910eb7f` and the ZIP SHA-256 is `942316e8e27d52dfd376c49fc738d29dfd3f75412bf2c5b642b45b6ef40ade22`. The extracted ROMs match the second checkout byte for byte.

## In-game pause confirmations

In the prior 320×240 captures, Load, Restart and Return to Title erased the paused cave, showed title art around the edges and repeated the same warning. The player had already seen the right room and HUD when opening Pause. All three dialogs now use the frozen scene beneath a centered 238×156 panel, the original Temple carving, the current action, its consequence and a separate save warning. Go Back remains the initial selection. Confirming or cancelling retains the established input and Pak behavior.

Nintendo documents the 22-pixel horizontal and 16-pixel vertical safe margins used for Super Mario 64. The new panel sits 41 pixels from the sides and 42 pixels from the top and bottom on the original 320×240 output. Its prompts, choices and action labels all sit inside those margins. The comparison was made at cartridge resolution. The native game's Temple portrait supplies the frame artwork. [Nintendo 64 Programming Manual, §30.4.2](https://jrra.zone/n64/doc/pro-man/pro30/30-04.htm)

The first render clipped the end of the Restart instruction. The retained revision reads “Start at the Temple entrance.” Ares captured both choices for all three dialogs at frames 177, 179, 213, 215, 291 and 293. The other 42 of 48 images match the previous frontend byte for byte. The probe exercised all ten screens in 362 frames with one Controller Pak save and two exact restores. The results screens still use fixtures. In stock Gopher64, the interactive cartridge accepted Start into Temple, Pause, R to open Load, B to cancel and Start to resume. Physical CRT and controller review remain pending.

The review bundle combines the dialog change, deterministic debug symbols and the tested lighting optimization. Two independent checkouts of `82f1238` produced identical full cartridges. The .n64 SHA-256 is `2cac8aa9c16bc691f507eb33a594c0602979ade55ae043d3d2217a55d0af49d0`. The private ZIP in `build/n64/review/temple-pause-scenes-20261128/` has SHA-256 `57079079df60bbbabfa750b611bcc85a5e97a7a918f2491a1f13cd07dd0e1cf3`. An original-resolution comparison sits beside it. The integrated frontend reproduced all 48 candidate captures and reported 505,856 stereo frames, zero clipping, zero underruns and zero mismatches. The separate whole-stage shader replay matched 26,526 host states at 30.72 fps with 7,727,104 bytes peak. The slower PLACE interval measured 21.74 fps. [Shader comparison](../../N5/temple-palette-scale/RESULT.md)

## Controller Pak result and recovery

The empty-Pak cartridge captures showed that a failed load hid both button prompts. In Pause the save success message also replaced Select and Resume. Title now makes room for a result inside its carved panel. In Pause the result temporarily occupies the clock row. Selecting another action clears it and restores the clock. The player can still see the selected action and button prompts after save or failure.

Build `n4_pak_feedback.z64` against the same 201-file Temple filesystem as the interactive demo and run it with `scripts/n64/run_ares.py` in a new output directory, with its default isolated saves. The test uses synthetic controller input and real Controller Pak I/O. On an empty Pak the title Load action and in-game Load confirmation both returned PAK_EMPTY. The title retained Load Game, and the pause shortcut returned to Resume. A subsequent save verified generation 1. The paused stage remained at 1.456 seconds throughout, then advanced on resume. The test preserved three 320×240 result frames. The full frontend probe exercised all ten screens and both exact restores. Only the save notice (frame 165) changed in its 48 captures. The mixer submitted 521,216 stereo frames with zero underruns, clips or audited mismatches. All 193 host tests passed.

Two independent checkouts of `9f897dc` built identical 5,275,648-byte cartridges. Gopher64 v1.2.2 cold-opened the .n64, entered the cave, opened the Load dialog, cancelled and resumed. Ares detected 4 MiB and displayed the Expansion Pak instruction on the same image. The .n64 SHA-256 is `f364ac9ac68f12531e0c2e4ed0bc412c4ba58e0a58447d1525974379027ab6d8`. The private ZIP in `build/n64/review/temple-pak-feedback-20261128/` has SHA-256 `e5a7d4076fa41c50b4e228209edf088b62b6edef961537f627107ffac4f16ba4`. Before/after captures are adjacent. Physical media and analog display review remain pending.

## Earned Temple score

The previous finish screen showed only the points earned inside the level.
The original Mac playthrough reached SEEYA with 12,700 stage points and
saved 20,700 after awarding the remaining health and spare-hat bonuses.
The N64 screen now gives the final score first, identifies those two awards
on separate lines, and keeps treasure, elapsed time and Play Again in view.
Mario Kart 64 documents a results screen followed by Retry or course
selection. Its sequence informed the placement of Play Again after the tally.
The Star Fox 64 3D guide shows mission hits, total hits and remaining vehicles
separately.
Montezuma's original scorer supplied the rules and its level selector
supplied the portrait and stone frame. [Mario Kart 64 booklet, pp. 14–15](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/nintendo_8/Manual_Nintendo64_MarioKart64_EN.pdf) · [Nintendo mission results guide](https://www.nintendo.com/eu/media/downloads/games_8/quick_start_guide/QuickStartGuide_3DS_StarFox643D_EN.pdf)

The non-timed stage tally drains remaining health at the simulation timestep
and awards 500 when it passes the next tenth. It awards 5,000 per hat above
one. The N64 displays the settled total immediately. Ordinary stage points
remain available separately. With the recorded original Temple health and
hats the host reproduces 20,700. A comparison across the nine saved Mac
results found one other stage, Cat Caves, with a one-step health award
difference at the fixed 16 ms timestep. Its variable-tick result remains open.

The new route starts in CANNY, uses ordinary controller actions throughout
and leaves the moving skull during its first ascent. Every input lasts the
same 16 ms as interactive play. The older native-timed replay still checks
all 26,526 portable-host and MIPS states. At the new clock the route through
all 28 room visits, 14 stage-score changes, four enemy defeats and a lost
hat agrees with the original Mac. Regeneration in PLACE preserves the score,
treasure, facing and GOG's damage. The 48-screen navigation check differs
from the preceding package only on the completed-stage image. It also
repeats the ordinary Pak save and both exact restores.

Reproduce the earned exit separately from the frontend fixture. On this Mac
the native host compiler was tested with `SDKROOT` set to the installed
MacOSX12.1 SDK. The source test suite also passed using MacOSX26.5. The
default 27.2 SDK's architecture list was rejected by this machine's linker.
Each command below takes a fresh output label.

```sh
bash scripts/n64/demo.sh score-review
bash scripts/n64/temple_live_finish.sh build/n64/demo/score-review score-route
```

The production build has 201 stage assets. The test build adds just the
streamed input file and samples the ordinary input loop every 500 actions
and at the finish. The private captured exit and host/MIPS reports are
under `build/n64/campaign/score-route/` when using the example labels.

On source `3faa8b4`, the 8 MiB cartridge reached SEEYA after 27,246
controller inputs and 435.882507 stage seconds. All 55 sampled cartridge
states matched the host. At frame 13,635 the earned screen showed
**20,200** (12,700 stage, 2,500 health, 5,000 spare hats), 8/84 treasure
and 7:15. After confirming Play Again the new session ran with three hats,
zero points and zero treasure. The guest produced 14,807,040 stereo frames
with zero clipped samples, underruns or audited cache mismatches. This is
an emulated controller-input run. Physical console and TV review is pending.

The private `build/n64/review/temple-earned-score-20261128/` folder contains
the verified ZIP, both standalone byte orders, the earned screenshot,
a same-fixture before/after layout comparison and stock Gopher64 captures.
Two clean worktrees built identical 5,275,648-byte images. The .n64 SHA-256
is `871ced27e1acd013278aac5ce400e7851a8e82c805d75d546c02e4804a5676d6`,
the .z64 is `8340d55cef078161f05bcd686df6b48fd8618348e433790b7e68f7dc5edbb7c1`,
and the ZIP is `baf5f8e1db29c0b8fc9c1e1ca5576311869165a79aedac8b5528fe27a30a7ce6`.
The ZIP passed CRC, per-member SHA-256 and extracted-ROM comparisons.
Stock Gopher64 v1.2.2 opened the exact .n64 and accepted Start,
Pause, Load, cancel and Resume. Ares v148 passed the 4 MiB Expansion Pak
check on the same file. The merged-source host suite passed 194 tests.

## In-game health, lives and collection

The previous gameplay display used a tiny heart beside the health rail and
a separate treasure count. Max's hats and score required opening Pause.
The revised display keeps the center of the 320×240 scene clear. The left
corner pairs the original hat artwork and remaining lives with the health
rail. The right pairs the original gold star with stage points and a turquoise
gem with the collected/available treasure count. Large numerals use the same
14-pixel outlined typeface as the menus. The original HAT, STAR, HEALTHFR and
HEALTH2 bitmaps are converted locally. The source repository contains the
conversion and drawing code.

A hit immediately reduces health. A short red trailing segment shows how
much Max lost and clears within 0.65 stage seconds. A subsequent hit can
extend the trail. Healing and a fresh session clear it. Collecting treasure
briefly replaces the score with the number just gained. The treasure total
stays readable during pickups, air warnings and checkpoint notices. The
Nintendo reference separates remaining power and collection counters and
describes health loss in proportion to damage. [Super Mario 64 booklet, pp. 16–17](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/nintendo_8/Manual_Nintendo64_SuperMario64_EN.pdf)

The cartridge renderer drew 26 successive HUD states onto a retained
framebuffer. The checks cover single and grouped pickups, a save restore
during a notice, checkpoint and air priority, changing health by a single
display step, healing, and the damage trail shrinking and clearing.
Completion and game-over now keep a crop of the last room behind the score
tablet. Cropping below the in-game counters keeps fragments of old numbers
out of that screen. The standalone save identity remains `2c05e38f`.

The full native-timed Temple route matched the host through 26,526 states
with zero position error. The cartridge rendered 13,484 frames at 30.39 fps
and peaked at 7,743,488 bytes. The preceding matrix-packing build recorded
30.75 fps and 7,731,200 bytes. This HUD costs about 0.36 fps on this route.
Guest audio submitted 14,208,512 stereo frames with zero underruns, clipped
samples or audited mismatches. Native campaign and regeneration, music/effect
order and room residency checks passed. All four completed framebuffer
captures matched the preceding build pixel-for-pixel outside the HUD areas.
The final room was SEEYA with 12,700 stage points, eight treasures and two
hats. This full-stage replay and the separate controller/menu checks cover
different entry points.

Source `3061b99` built identical .n64 and .z64 images in two independent
clean worktrees. All 201 existing assets matched the prior cartridge. The
new inventory atlas is the 202nd asset. The exact raw .n64 reached the
paused interactive loop with three hats and a zero stage clock on an 8 MiB
ares cold boot. At 4 MiB it showed the Expansion Pak requirement. The
48-frame navigation test saved once and restored twice. The .n64 SHA-256
is `239d17ceddf610551c5877bcbd64d3e98a2cf7efcf46a2f5cb1c57e6810c0d64`
and the review ZIP SHA-256 is
`634a717ba6812c58b7fa7ae6779cb4c3dd0a0598fcf4569b042eeb1ec0aee6ff`.
Both byte orders and all ZIP file hashes passed after extraction. The
private package and four-image gameplay sheet are under
`build/n64/review/temple-in-game-20261128/`. Physical console controls,
CRT readability and the owner's Mac playtest remain pending.

### Reusing the fenced room vertices

When a room occupies the same offset on the next use of a fenced vertex buffer and its ordered lighting inputs are unchanged, the renderer can submit the retained vertex data. The complete Temple replay with this optimization and four cached light contributions matched all 26,526 host states with zero position error. All four captured framebuffers matched the prior fenced-buffer run pixel for pixel. Native campaign and regeneration comparisons, music/effect ordering and asset residency checks passed.

The 8 MiB emulator presented 13,484 frames at 30.70 fps overall. Inputs 24,000–25,000 in PLACE averaged 22.61 fps, the slowest 1,000-input interval. Observed peak memory was 7,665,664 bytes. SDL audio submitted 14,063,616 stereo frames with zero clipping and underruns. The separate build with eight cached contributions averaged 30.89 fps with the same four captures. Private combined receipts are under `build/integrated` in the temple-room-slots worktree. Sustained 30 fps and physical playback remain open.

Two independent production builds of `dac2dbe` reproduced both 5,292,032-byte cartridge orders. The big-endian SHA-256 is `6f8396588a2aef2600bde0d4fa5e217310a33212a939da08bc4bf5dbea516b88`. The little-endian SHA-256 is `8555ccde38e9a421a8274537050b364d8207524c4683f8bd2963419d25eaa978`.

Gopher64 v1.2.2 built from unmodified upstream source booted that little-endian production image in a fresh portable directory with Expansion Pak enabled and overclocking off. Keyboard input opened the title, started Temple, moved Max and opened Pause. The save confirmation and cartridge log agreed on generation 1. After a normal window close, a second emulator process used Load Game at the title and resumed Temple at 2.608002 stage seconds. The loaded 12,812-byte note matched the first process's CRC `0b3c767e`. Private title, save-confirmation and resumed-gameplay captures are in `build/integrated/gopher-window`.

### Standalone delivery with fenced room vertices

Both production builds emitted identical 5,292,032-byte cartridges in each byte order. The ordinary interactive run consumed 27,246 fixed-clock inputs. All 55 sampled states matched through SEEYA. Results showed eight treasures, two hats, 12,700 stage points and 20,200 total. Play Again restarted Temple. The mixer submitted 14,858,752 stereo frames with zero clipping, underruns and audited cache mismatches. The full reference replay averaged 30.70 fps. Its slowest thousand-input interval averaged 22.61 fps.

The frontend cartridge saved once and restored twice. Its 49 captures matched the prior frontend pixel for pixel. The exact production cartridge presented its Expansion Pak notice at 4 MiB and cold-restored the same note across two Gopher64 launches. The private ZIP and extracted launcher are under `build/n64/review/temple-fenced-20261128/`. ZIP SHA-256 is `fd1c47ccab5603b1a68594f18f2396ca70500001490e9ead386e29fe68cc23db`. Each packaged member was verified. Console timing, analog output and physical Pak persistence still need hardware.

## First-person limbs during the opening fall

In the native Mac reference, Max's limbs enter the lower viewport during the
initial downward-facing fall in CANNY. The ares cartridge opening and the
Android ParaLLEl compatibility opening showed the scenery without Max. This
is an open rendering defect in both review builds. The original models and
all seven named textures used by the arms and legs are present across the
retail main and Temple archives.

The headless Mac reference exposed both player body caches on 76 consecutive
ticks with neutral input. The nine leg joints played MNTFALL at 24 frames per
second. The 23 arm joints had ARMSROPE selected at 30 frames per second.
A clip being selected describes the cached pose. Visibility and the final
camera-space placement still need their own checks.

The cartridge animation sampler, compiled on the host, reproduced all 2,432
local joint transforms. The largest component error was 0.000000762 against
a tolerance of 0.00002. This covers the two opening poses. The relative body
transforms, visibility and rasterized output are still outstanding.

To repeat the numerical comparison, run the native feedback fixture with
Temple direct entry, PLAYER selected and MONTE_ANIMATION_TRACE pointing to
animation.csv in its private output directory. Compile n64/host/animation_probe.c
with n64/engine/animation.c and floating-point contraction disabled. Then run

```sh
python3 n64/tools/check_player_opening_pose.py local/retail-us/DATA/main.wpr \
  "$private_native_output" "$animation_probe"
```

### Isolating the boots and trousers

Three private native runs disabled the leg model, arm model or both on copies
of the retail data. Max's position, camera and stage time matched the original
through the neutral opening. On all 24 sampled gameplay pictures the legless
and completely bodyless images were identical. Removing the legs changed
2,729 to 2,949 pixels of the 320 × 200 frame. The visible trousers and boots
in this fall therefore come from MLEGS. ARMS still has a live pose cache.

The native body origins follow the player and heading. For the opening drop,
the legs are 0.018 world units below Max's origin and the arms are 0.2 units
above it. A neutral descent and a second descent with a held right turn gave
684 body frames. The largest position error against the authored offsets
was 0.0000061 world units, and the largest rotation component error was
0.000000116. Enable MONTE_PLAYER_FRAME_TRACE with the path body-frames.csv
beside the animation trace to repeat that check.

A longer 541-tick native run reached the cave, moved forward and strafed in
both directions. Eight selected clips accounted for all 17,312 observed
joint transforms. The host build of the cartridge sampler matched them
within 0.000000954 per component. This included all 162 side-kick joints
using the retail track indices on the differently named kick skeleton.

The experimental Temple build uses the same object batches, joint sampler,
body offsets, world depth and textures as the stage renderer for the falling
leg model. To build it from normal source, run

```sh
MR64_PLAYER_OPENING=1 bash scripts/n64/demo.sh temple-opening-review rdp-compat
```

The opt-in build adds ten player files. All 202 existing staged files,
including the save identity, matched the private compatibility release.
Only the opening descent in CANNY and FUNNEL currently draws the model.

### Standing punch and front kick

The private headless retail run pressed Shift to punch and Space to kick in
the first cave. The arm model selected ARMSHURC and the leg model selected
MNTFKICK. In both moves the pose advances to frame five, holds and retracts.
The Mac animation trace captured 21,792 joint transforms in 681 ticks.
The cartridge sampler reproduced all of them within 0.000001013 per
component, including 7,383 arm-punch and 279 front-kick joint samples.

The experimental renderer now selects these two clips from ordinary N64
controller actions. It derives their poses from the existing saved strike
and recovery timers. The existing cartridge timers approximate the original
hold and release behavior. Native pose samples establish clip geometry;
phase-matched strike pictures on the cartridge remain pending. The opening
fall and both combat actions have separate fenced matrix storage as needed.

The normal assembled build supports the same option. The shared limb assets
reside under the Temple directory and can be loaded from any stage, including
a direct save load. The boss-start compatibility build contains 2,735 files
in a 62,308,352-byte cartridge. Its 2,725 existing files matched the prior
compatibility campaign byte for byte, including all 27 save identities and
both ending streams. The ten additional files are the player bodies, poses,
texture table and seven textures. This is a filesystem comparison; a complete
campaign playthrough with the experimental renderer is still outstanding.

```sh
MR64_PLAYER_OPENING=1 bash scripts/n64/campaign_assets.sh player-review boss-starts rdp-compat
```

For the native input fixture, use scripts/fixtures/temple_player_poses.py at
a 16 ms pinned clock step. It continues the standing strikes with forward
and backward walking, strafes and a turn. From tick 650, the forward/backward
rate matched all 127 walking samples using the magnitude of the full velocity
vector, capped at 3.5 units per second, scaled to 50 animation frames per
second and reversed for backward travel. Turning in place can animate the
strafe pose with zero translational speed.

In a separate 1,011-tick native check, each punch and kick was repeated
while moving forward, backward, strafing, turning and jumping. A left turn
with punch selected the right hook (ARMSRHK), while a right turn selected
the left hook (ARMSLHK). The corresponding kicks selected MNTRKICK and
MNTLKICK. There were also airborne side kicks (MNTSKICK). Comparing the
full player clip bundle with the native joint cache passed all 32,352
samples, with maximum component error 0.000001013. The current trial
renders the straight punch and front kick; it still needs controller-driven
selection for the hooks, roundhouse kicks and airborne side kick.

### Directional strikes from ordinary controller input

Two more runs of the native Mac game exercised held turns, released turns,
reversals and airborne attacks. A left turn on the punch input selected the
right hook even when Max was still rotating right. Releasing the stick before
punching selected the straight punch even while he was still rotating. The
same rule selected the opposite-leg roundhouse on a turning kick. With Max
airborne, a held turn still selected the roundhouse. A kick with neither turn
held selected the side kick.

The opt-in Temple cartridge now chooses those clips on the attack input and
keeps the selection through recovery. The controller probe covers ground and
air attacks, both turn directions and releasing the turn during a strike.
The compatibility Temple cartridge built with 212 verified files. An Android
cartridge frame comparison is pending.

Checking the nine clips actually shipped in this trial against the Mac
joint cache matched all 26,961 comparable joint samples. The largest
component error was 0.000001013. The reference also contained 5,391
samples from clips outside the trial bundle.

The assembled directional-strike candidate also built with normal starts,
boss starts, bonuses and both ending streams. The cartridge audit verified
all 2,735 staged files inside the 62,324,736-byte playable image.

### Android cartridge captures of punches and kicks

The Android arm64 ParaLLEl core accepted ordinary emulated controller
input from the title through the cave. Separate runs captured the earlier
bodyless cartridge, the standalone strike trial and the assembled standing
strike trial. At cave-relative video callbacks 86 and 94 the two trials
show Max's arm extending and retracting. At callback 132 both show the boot
projecting into the cave. The corresponding bodyless frames show the floor.

A second pair of runs checked the directional standalone cartridge. Captures
at offsets 82 and 132 show opposite arms swinging in from opposite edges
after left and right turn punches. Offsets 182 and 232 show opposite boots
on turn kicks, and offset 282 shows the side kick after a jump. The run
returned to Pause and the core delivered 674,412 stereo frames. The image
check establishes which limb is visible for those inputs. Native joint
comparisons above cover the animation data. Exact attack silhouette alignment
against matched Mac camera frames and physical-controller checks remain open.

### Cave lighting on the first-person body

The standing forearm in the previous Android cartridge was visibly brighter
than in the Mac game. The opt-in renderer now animates the face normals
with the joints and shades the skin, clothes and boots with the active
room lights and the original palette brightness curve. The material table
contains 281 entries. The vertex storage covers 436 packed pairs when both
models draw. Rooms with no selected light use prepared ambient colors.

The Android ParaLLEl probe waited another 300 video callbacks after entering
the cave before pressing punch and kick. At 240 × 180 review resolution,
five-by-five patches on the forearm and trouser leg gave these median RGB
values. These samples compare locally corresponding surfaces. The original
and cartridge cameras and attack frames are not registered pixel for pixel.

| Surface | Native Mac | Previous cartridge | New cartridge |
| --- | --- | --- | --- |
| Forearm | 73, 51, 38 | 177, 133, 104 | 40, 28, 21 |
| Trouser leg | 28, 14, 8 | 101, 51, 37 | 36, 20, 13 |

For the Mac samples, crop the gameplay window at (56,36) to (261,164)
exclusive in native fixture frames 780 and 855, then resize to 240 × 180.
The patch centers are (66,123) and (136,137). The cartridge centers are
(66,117) for the forearm in both builds and (122,151) and (117,145) for the
old and new trouser samples. The cartridge offsets are 374 and 436 relative
to each run's cave marker.

Shading every corner independently took 785 video callbacks from starting
the game to the cave marker on this Android probe. Sharing illumination
across adjacent corners with the same material on the same rigid part took
652 callbacks, compared with 606 for the old fixed shading. The optimized
trial reached Pause after both strikes and delivered 794,191 stereo frames.
The forearm still measures darker than the native sample, and the opening
still costs more to draw. These measurements are from the Android virtual
device. The lighting trial remains opt-in.

The assembled lighting trial passed the 2,736-file cartridge check at
62,341,120 bytes. Compared with the previous assembled directional build,
only the player's object geometry changed and one player lighting table
was added. Every stage, save identity and ending asset remained byte-identical.
The full campaign entered the cave from its title on Android, responded to
both attacks, reached Pause and delivered 795,537 stereo frames.

### First-person visibility and Temple pacing

The renderer now bounds each rigid player mesh from its packed vertices.
At draw time it transforms the bounds with that joint's current pose and
expands the box by one near-plane distance on each side. A mesh outside
the camera frustum skips matrix upload, lighting and drawing.

Two arm64 Android ParaLLEl diagnostic ROMs drove the normal title, drop,
landing, straight and turning attacks, jumping side kick and a downward look
during a front kick with the same scripted controller samples. The reference
drew every player mesh. Both calculated a 32-bit fingerprint over all 76,800
RGBA16 pixels after the RDP finished each gameplay frame. All 501 frame
fingerprints matched: 175 in CANNY, 132 in FUNNEL and 194 in NGCAVE. This
included 90 frames of active strikes. A smaller 0.025-unit margin differed
on frames 517 and 518 during the downward-looking kick recovery. The final
0.10-unit margin passed both frames and the remainder of the run.

With the ordinary standalone cartridge, the Android probe took 610 video
callbacks from Start Temple to the cave marker, down from 652 with all
lit meshes submitted. The earlier fixed-shading cartridge took 606.
The lighting trial's second FPS sample rose from 25.53 to 28.56. These are
emulator measurements. All 213 standalone files and all 2,736 assembled
cartridge files matched the previous lighting trial byte for byte. The
assembled cartridge reached the cave in 609 callbacks, displayed both
strikes, paused, and delivered 773,675 stereo frames.

To reproduce the framebuffer comparison, use a standalone Temple demo build's
filesystem and object directory. With the N64 SDK environment active, set
`MR64_PLAYER_OPENING=1` and `MR64_RDP_COMPAT=1` and build the
`n4_player_view_ref.z64` and `n4_player_view.z64` targets with the engine
Makefile. Run each ROM from a fresh boot through its completion marker,
capture the ISViewer log, then run:

```sh
python3 n64/tools/check_player_view.py reference.log candidate.log
```

### Jumping and looking down in Temple

Three jumps in the original cave used ordinary Ctrl with Page Down held.
The native game drew the knees rising, then the boots extending beneath the
camera. The jump clip MNTJUMPY advanced at 60 animation frames per simulation
second. Across four native recordings, all 234 samples in 12 jump intervals
agreed with that rate within 0.000031 frames. Releasing jump did not rewind
the legs. A kick interrupted them. The separate 555-tick downward-view
fixture contributed 639 jump joints and 144 stomp joints. All 15,920
comparable joint transforms in that fixture matched the packaged sampler
within 0.000000865 per component.

A further 36 native input combinations varied pitch, strike and airborne
state. Another 48 tested pressing or releasing the glance on the attack tick,
including attacks while turning. Retail evaluates the previous camera pitch.
At negative pitch, an airborne kick selects MNTSTOMP even with a turn held.
A grounded kick or punch at negative pitch does not start. Pressing the
downward glance and strike together from level view still allows the ordinary
strike. Upward glances allow the ordinary straight or turning attack.

The opt-in cartridge starts the leg clock on an actual dry takeoff. A
level-view airborne punch can show the arms and jumping legs together.
On Android ParaLLEl, three controller jumps under a downward glance showed
Max's rising knees and extending boots. The last kick displayed both boots
in the stomp. The same view in the previous cartridge showed only the floor
during an ordinary jump. The two rendering probes again matched all 501
frame fingerprints, including 12 active stomp frames. Both probes included the new pose selection.

To repeat the Mac run, use scripts/fixtures/temple_jump_view.py with the
Temple direct entry, PLAYER entity filter, animation trace, five-presentation
capture interval and 16 ms pinned clock. The resting stance visible between
jumps in these native captures is still missing from the cartridge. Retail
also varies the attack hold duration; exact held-stomp timing remains open.

The assembled campaign trial also completed the three-jump control sequence
on Android, returned to Pause and delivered 858,993 stereo frames. The
62,357,504-byte playable image passed the full 2,736-file check. Its only
changed staged file relative to the visibility build was the player animation
bundle. Stage save identities and both ending streams matched.

### Standing boots before takeoff and after landing

The opt-in first-person player renderer now draws the settled MNTRSTAN pose
when Max looks down on dry ground. The Mac stance settles at animation frame
9.999. The port uses that endpoint for either leading foot while Max is at
rest relative to the floor. Walking, turning, and the brief transition into
or out of the stance still need their own animation comparisons.

We replayed the same Mac input fixture with and without the visible legs.
On Android we paired each new cartridge with the preceding jump cartridge
under the same controls. The checker crops the original Mac game viewport,
resizes both platforms to 160 by 120 and isolates pixels whose largest RGB
channel change exceeds 12 within each platform. It rejects pairs with changes
in the top 35 rows. These figures measure the visible outline of the boots
and legs in two poses. They do not measure texture, lighting or motion.

| Moment | Mac presentation | Standalone / campaign callback | Pixels in both outlines / either outline | Overlap |
| --- | ---: | ---: | ---: | ---: |
| Looking down before takeoff | 830 | 1336 / 1340 | 2122 / 2412 | 87.98% |
| Settled after landing | 930 | 1428 / 1432 | 2119 / 2435 | 87.02% |

Run `python3 n64/tools/check_player_stance.py MAC MAC_WITHOUT_LEGS ROM PREVIOUS_ROM`
with the four corresponding PPM captures. Both Android builds gave the same
outline counts. The assembled campaign reached the cave at callback 982 and
paused at 1667 after the control sequence, delivering 858,995 stereo frames.
The 501-frame reference-versus-culled rendering check matched in all three
rooms, including 12 stomp frames. All 224 host tests passed. Of the 2,736
staged campaign files, only the Temple player animation bundle changed from
the preceding midair-save build.

### Holding and releasing the airborne stomp

The interactive Temple and campaign cartridges now track how long kick is held
during a downward-looking airborne stomp. A tap gives Max time to extend his
boots. A longer press holds frame five until release, contact with the floor,
or the roughly 0.6-second limit. The first recovery frame also accounts for
the fraction of the simulation tick left after extension.

In a fresh, private Mac Temple game, the fixture jumped from the cave floor
twelve times, first varying hold duration and then delaying the press into
the descent. The table shows the active phase for a press eight updates after
takeoff. Each row was followed by 0.256 seconds of recovery.

| Button hold | Mac active updates at 32 ms | Mac active updates at 16 ms |
| ---: | ---: | ---: |
| 32 ms | 2 | 4 |
| 64 ms | 2 | 4 |
| 128 ms | 4 | 8 |
| 384 ms | 12 | 24 |
| 768 ms | 18 | 37 |
| 1280 ms | 18 | 37 |

The host player probe matched those six durations at both rates on a flat
floor with an early jump press. It also checked the first extension and
retraction animation frames. The Mac descent series illustrates an additional
dependency on landing time: holding for 1280 ms starting 15, 20 and 25 updates
after takeoff produced 16, 12 and 6 active updates in the combined 32 ms
fixture. Exact landing-tick agreement on that cave route remains to be measured
on the cartridge.

To reproduce the native 32 ms trace, use the private host diagnostic with
the following arguments. The 16 ms trace used an 8 ms pinned clock and
doubled each input duration and offset in ticks.

```sh
out=build/landing/stomp-holds-native
MONTE_ANIMATION_TRACE="$PWD/$out/animation.csv" python3 scripts/verify_native_feedback.py "$out" \
  --route scripts/fixtures/temple_stomp_holds.py --guest-args='-wt1.wpr t1' \
  --entity-ids PLAYER --clock-step 16 --close-on-stop --seconds 80
```

Both Android ParaLLEl trials took the ordinary New Game entrance, reached
the cave, received three different kick holds and returned to Pause. The
standalone core delivered 857,772 stereo frames and the assembled cartridge
delivered 858,995. The 2,736 staged files matched the preceding stance
campaign byte for byte. [Saving during a held stomp](../../../N64_SAVES.md#cold-loading-a-held-stomp)

All 224 host tests passed. On Android the culled and unculled test renderers
matched for all 501 frames in CANNY, FUNNEL and NGCAVE, including ten frames
with the stomp selected.

### Walking forward and backward while looking down

The experimental player renderer now draws MNTWALK while Max walks forward,
backs up or coasts after releasing the stick. The original starts the stride
at frame ten, reverses the cycle when walking backward, and advances at up
to 50 animation frames per second. The cartridge measures velocity relative
to the floor. Neutral motion during the opening drop does not initiate a
walk. Side steps, turning in place and the foot transition into the resting
pose remain open.

The Mac fixture `scripts/fixtures/temple_walk_view.py` holds the downward
glance, walks forward in NGCAVE, rests and backs up. With a 16 ms pinned
clock the fixture checked all 68 moving updates, including coast and wrap
in each direction. Using the standalone ROM's staged animation bundle and
the host build of the cartridge sampler, all 612 local joint samples matched
the original nine-part leg skeleton within 0.000000954 per component. This
is a joint comparison. The paired native captures had background differences
during movement, so they do not support a whole-frame pixel accuracy score.

On Android ParaLLEl the deterministic renderer probe now continues after the
stomp through two ordinary stick movements in the cave. The optimized and
unculled renderers matched for 601 consecutive frame fingerprints in three
rooms. The 39 rendered walking frames included the forward and reverse
wraps. In the sampled full-speed sections the cycle advanced or retreated
1.6 animation frames per two 16 ms simulation updates, as on the Mac.
The assembled play cartridge reached Pause after both walks and delivered
858,995 stereo frames. It reported 22.99 fps in the sampled downward-looking
cave interval. That interval remains below the 30 fps target. Of 2,736 staged
files, only the Temple player animation bundle differed from the held-stomp
campaign. All 224 host tests passed.

### Temple walking and stationary render pacing on Android

The player renderer validates each limb's immutable triangle indices and
packed vertex count when loading it. It records the drawing commands on the
first use of each visible limb, with separate commands for ambient and lit
geometry. The lit commands reference the current fenced vertex buffer so
position, pose, visibility and light changes still apply each frame.

| Standalone Temple build | Walking interval, fps | Core callbacks to finish the fixed-input rendering check |
| --- | ---: | ---: |
| Previous walking cartridge | 22.90 | 1,802 |
| Validate immutable geometry once | 23.19 | 1,798 |
| Also reuse drawing commands | 23.54 | 1,769 |

Two runs of each play cartridge reproduced its walking interval on the
Android ParaLLEl core. The fixed-input runs drew the same 601 frame
fingerprints as the preceding unculled reference, including 39 walking
frames. In a second control sequence Max stayed in the same cave position
and looked at his feet. From the first glance input to Pause, the old
cartridge advanced 23.9203 stage seconds and the new one advanced 25.0082
in the same 1,615 core callbacks between button presses. A further trial
that reused previously shaded vertices still took 1,769 callbacks on the
fixed-input route and did not improve the stationary result. The shipped
trial uses the command blocks alone.

The assembled ROM reached the cave, walked forward and backward, and
paused on Android with 857,439 stereo frames. Its five-second walking
window measured 23.78 fps compared with 22.99 in the previous assembled
trial. The 30 fps target remains open. All 224 host tests passed, and
all 2,736 staged campaign asset files matched the previous walking build.

### Checking walking silhouettes from the Android framebuffer

The two Android view probes ran the same fixed inputs to frame 632. One
omitted only the first-person body draw. All 601 recorded gameplay and
animation states matched between the two probes. Seven selected 320 by 240
framebuffers from each run isolated Max's legs directly, before the Android
video plugin scaled or presented the picture.

For the Mac comparison we replayed the cave walking fixture with and without
the legs, recorded the last written presentation at each input callback, and
compared the native and cartridge outlines at 160 by 120. Native comparisons
included the 32 ms walk, its 16 ms equivalent with doubled input durations,
and a 16 ms run that backed up first. To qualify a pair, the top 20 rows and
both 16-column side margins had to agree within the RGB change threshold.
For each cartridge view we selected the closest qualifying native walking
frame in the same direction, using the animation phase before comparing
pixels.

| Cartridge frame | Direction | Difference in animation frames | Outline intersection / union |
| ---: | --- | ---: | ---: |
| 558 | Forward | 0.110 | 2344 / 2773 (84.5%) |
| 562 | Forward | 1.098 | 2315 / 2699 (85.8%) |
| 596 | Backward | 1.325 | 2080 / 2552 (81.5%) |
| 606 | Backward | 0.798 | 1963 / 2463 (79.7%) |

The other three cartridge captures had no clean same-direction Mac pair
within two animation frames. Their nearest phase differences were 7.498,
5.302 and 2.516 frames. Those poses still need closer visual references.
The scores above measure outline agreement. Texture, illumination and pose
timing need separate checks.

For direct Android captures, build `n4_player_view.z64` and
`n4_player_view_hidden.z64` with `MR64_PLAYER_OPENING=1`,
`MR64_RDP_COMPAT=1`, `MR64_SHORT_FRAME_ROWS=1` and a fresh object directory.
Capture the ISViewer lines from each ROM on the core. The short format
writes at most 96 pixel bytes per message so the core's log line limit
cannot cut off the right side. Decode each log with
`python3 scripts/n64/decode_core_frames.py LOG NEW_DIRECTORY`.
Use `python3 n64/tools/check_player_stance.py --walking MAC MAC_HIDDEN ROM ROM_HIDDEN`
for a selected pair. The decoder also recovered all 14 synthetic lighting
test images. The lighting checker passed coverage, light motion, ambient,
directional, planar and flicker checks. It counted 2,893 changed pixels in
the flicker comparison and the saved flicker state reproduced its image.

The command-block play cartridge also loaded a copy of the previous walking
Pak on Android, at stage time 15.103863 and walking frame 16.942346573.
It resumed for 55,458 stereo frames and paused again at 16.527876.

## Phase-matched walking outlines in both directions

A second paired Mac capture moved the primary player body above the camera
in a private copy of the game. This kept its animation and lighting active.
The visible and raised captures agreed across 1,061 game ticks, 33,952
joint records and the presentation schedule. The checker discards pairs
with changed background or HUD pixels and selects the closest animation
phase in the same walking direction before comparing outlines.

| Android frame | Direction | Mac tick | Phase difference (frames) | Outline intersection / union |
| ---: | --- | ---: | ---: | ---: |
| 558 | Forward | 794 | 0.010 | 2423 / 2766 |
| 562 | Forward | 802 | 0.010 | 2294 / 2568 |
| 566 | Forward | 810 | 0.010 | 2201 / 2423 |
| 570 | Forward | 818 | 0.010 | 2331 / 2594 |
| 596 | Backward | 966 | 0.002 | 2120 / 2452 |
| 600 | Backward | 924 | 0.193 | 2410 / 2772 |
| 606 | Backward | 936 | 0.306 | 2098 / 2420 |

All seven overlap scores fall between 86.46% and 90.84%. These measurements
cover the leg outlines in the opening cave. Lighting, textures and other
rooms require separate comparisons.

Run the following from the development worktree with the private Mac inputs
installed. Supply the paired Android logs and decoded framebuffer directories
described above as the second checker argument.

```sh
python3 scripts/capture_native_walk.py build/native-walk-reference
python3 n64/tools/check_walk_outlines.py build/native-walk-reference "$ANDROID_WALK_CAPTURES"
```

The separate native input fixture `scripts/fixtures/temple_turn_view.py`
records stationary turns. Left input selected MNTRSH and right input
selected MNTLSH. Release restored the standing pose while yaw continued
to coast. Reversing without release retained the initial shuffle. This
records the Mac behavior for a future cartridge comparison.

Run `python3 n64/tools/check_native_turn.py path/to/animation.csv` on the
fixture's 32 ms trace to check every held tick, the loop wraps and releases.
It matched 80 turning ticks, including the five immediately after reversal.

## Turning in place in the Temple opening

A stationary left turn selects the original right shuffle and a right turn
selects the left shuffle. The authored frame advances at 30 frames per
second and wraps at 20.999. A direct stick reversal retains the selected
clip until release. Ground speed is measured relative to the supporting
surface. This change covers stationary turns. Translating sideways and
settling onto the correct resting foot remain open.

The production Temple player animation bank matched all 720 native
leg-joint records over the 80 turning ticks (405 right-shuffle and 315
left-shuffle joints). The largest matrix or position component difference
was 0.00000087. The host repeated both directions, a wrap, release and
held reversal with 16 ms and 32 ms simulation steps.

On the Android 15 arm64 virtual device, the ParaLLEl-N64 core ran both
Temple view probes for 691 gameplay frames. Their framebuffer hashes and
game state agreed on every frame, including 94 active shuffle frames. In
the final stationary sequence, frames 642–674 retained the right shuffle
through a stick reversal, frames 675–691 rested, and frames 692–716 used
the left shuffle. Each displayed turn frame advanced by 0.96 modulo the
authored loop length. Run `python3 n64/tools/check_player_view.py REFERENCE_LOG
CANDIDATE_LOG` on the paired probes to repeat these checks.

The standalone play cartridge saved during a left turn at stage time
15.231861. A fresh Android core process loaded the same shuffle direction
and frame 7.680000305, played 55,458 stereo sample frames and paused again
at 16.799889. The save checker verified the footer against the Pak bytes.
The current private Android transfer is `Montezuma-Turn-Trial.zip`, SHA-256
`bd8e61203c5b048a56364c331c276ef89f3e1c546c07a7b672834b2c0673a640`.

The little-endian standalone file in the transfer package also cold-loaded
the same note at the same stage time and shuffle frame. A separate Android
core process opened the little-endian assembled campaign, started New Game,
reached NGCAVE and generated 857,441 stereo frames. These checks use
ParaLLEl-N64 on the virtual device. The reported M64Plus FZ phone crash
remains open.

A third run hid the player body. All 691 gameplay records still agreed on
stage time, room, attack and gait state. Removing the body changed the
framebuffer on every one of the 33 consecutive right-shuffle frames and
all 25 consecutive left-shuffle frames in the final stationary sequence.

## Strafing in the Temple opening

C-right and C-left select the original right and left shuffle clips. The
leg animation accelerates with speed relative to the supporting surface,
up to 30 animation frames per second at 3.5 world units per second. After
release the feet continue moving as Max coasts. Pressing the opposite side
button selects its clip immediately, even while Max still slides the other
way. Slowing below 0.5 units per second interrupts the animation. The
Mac also accelerated sideways again on a slope with both buttons released.

The 32 ms Mac fixture checked 55 moving ticks, including a direct reversal
and the intervening standing pose. All 495 original leg-joint records
matched the production animation bank (largest component error 0.00000078).
Two independent 16 ms Mac captures had identical animation traces.

The Android ParaLLEl-N64 rendered view and reference renderer agreed on all
791 gameplay frame hashes. Removing the body changed all 62 frames in
the final sidestep sequence with an active shuffle. The last 26 sampled
frames covering right input, reversal, left input and coast stayed within
0.032 animation frames of their same-direction Mac poses. During the first
seven displayed rightward frames, the Mac reached sloping ground and the
phase difference reached 1.193 frames. The paired tests do not establish
matching collision or animation across all slopes and diagonals.

To repeat the native checks, use the private Temple feedback runner with
`scripts/fixtures/temple_strafe_view.py` at clock step 16, then
`scripts/fixtures/temple_strafe_half_step.py` at clock step 8. Both use
`-wt1.wpr t1`, entity `PLAYER`, and a separate animation CSV in each
private run directory. Run `n64/tools/check_player_view.py` on the paired
Android view logs and `n64/tools/check_strafe_reference.py` on the
16 ms native animation CSV and the Android view log.

The standalone transfer ROM saved mid-strafe at stage time 15.199862.
A fresh Android core process recovered the left shuffle at frame
5.125405312 from the Pak bytes and produced 55,458 stereo frames before
pausing again at 16.799889. The assembled transfer ROM also entered the
cave from New Game and paused with 857,975 stereo frames produced.
Both checks ran on an Android 15 arm64 virtual device. The private
`Montezuma-Strafe-Trial.zip` has SHA-256
`66b9aa2e6dea56eb20e7389e43b86983cb35b078db1e092db34a8bcc93c38988`.

The two trial generations also exchanged copies of their notes. The
sidestep ROM restored the prior turn save at 15.231861 seconds, right
shuffle frame 7.680000305. The prior turn ROM restored the sidestep save
at 15.199862 seconds, left shuffle frame 5.125405312. The independent
cold-save checker matched both receipts to the corresponding Pak bytes.

### Comparing rendered sidesteps with the Mac

The four framebuffer comparisons use fixed ticks anchored to the same
button presses. The paired visible and raised-body Mac runs agreed on
campaign state, entity state, every animation joint, and the presentation
schedule. The paired Android runs agreed on all 791 gameplay records.
The checker rejected off-body changes at the top and side borders before
computing each outline intersection over union.

| Android frame | Mac tick | Action | Phase difference | Intersection / union | Overlap |
| ---: | ---: | --- | ---: | ---: | ---: |
| 785 | 898 | Start right | 0.00110 | 2132 / 2425 | 87.92% |
| 790 | 908 | Continue right | 0.00629 | 2701 / 2933 | 92.09% |
| 792 | 912 | Reverse to left | 0.00003 | 2439 / 2662 | 91.62% |
| 800 | 928 | Moving left | 0.01259 | 2487 / 2942 | 84.53% |

Use `python3 scripts/capture_native_walk.py --strafe build/strafe-reference`
and decode the paired short-row cartridge logs as for the walking check.
Then run `python3 n64/tools/check_walk_outlines.py --strafe build/strafe-reference CARTRIDGE`.
The original seven forward/backward comparisons still produced their
previous measurements.

## Diagonal walking in the Temple cave

The Mac game uses MNTWALK when holding forward or backward together with
a side button. The stride advances or reverses according to travel
direction, scales with the total speed relative to the floor, and
continues during the coast after release. The previous cartridge could
drop the walking pose when lateral and forward speed were equal.

The private 32 ms Mac input fixture checked 71 moving ticks across all
four diagonals. All 639 leg-joint records matched the exported cartridge
animation bank within 0.00000081 per matrix or position component.
On Android, the normal and reference renderers matched all 931 gameplay
frame hashes. In the 72 displayed diagonal frames, the hidden-body
comparison changed every framebuffer while gameplay state matched.

For backward-left, forward-left and backward-right, the phases of the
18 successive Android frames in each interval stayed within 0.042
animation frames of the 16 ms Mac run. Forward-right differed by up to
2.259 frames as the original approached a slope. The two input fixtures
start their diagonals in different positions in the opening cave.

| Android frame | Original tick | Direction | Phase difference | Outline intersection / union |
| ---: | ---: | --- | ---: | ---: |
| 835 | 788 | Forward-right | 0.0105 | 2044 / 2404 (85.02%) |
| 872 | 862 | Backward-left | 0.0105 | 2163 / 2583 (83.74%) |
| 905 | 928 | Forward-left | 0.0141 | 2332 / 2634 (88.53%) |
| 940 | 998 | Backward-right | 0.0245 | 2067 / 2439 (84.75%) |

Repeat the native input checks with `temple_diagonal_view.py` at clock
step 16 and `temple_diagonal_half_step.py` at clock step 8. Pass the
latter's animation CSV to `check_player_view.py --diagonal-native` with
the two Android view logs. The paired outline capture and checker both
accept `--diagonal` with the same private directory layout as the sidestep
comparison.

The standalone little-endian ROM saved while moving backward-left at
stage time 15.199862. A fresh Android process loaded the same walk frame
1.457657337, resumed for 55,458 stereo frames and paused again at
16.767887. The assembled little-endian ROM entered the Temple cave and
produced 857,973 stereo frames. The private transfer archive is
`Montezuma-Diagonal-Playtest.zip`, SHA-256
`b9c7debdbda9c0e6ceec68ef1660a166a48706e71890021ccd41ede3bd41ec2f`.

## Resting foot after releasing a diagonal

The native Mac stopped on different feet after the four diagonal inputs.
At a 32 ms simulation step it selected right, right, left and right. At
16 ms it selected left, right, left and right. The first walk ended at
frame 29.808 at 32 ms and 31.853 at 16 ms. Comparing the input direction
alone would miss this difference.

The diagonal fixtures check the selected clip and frame on all 195
post-release ticks across the two runs. The foot settled at 60 animation
frames per second and held at frame 9.12, 9.6 or 9.999 depending on the
transition. The private production exporter now packs both standing clips.
The cartridge sampler reproduced all 1,755 original joint observations
on the host, with a maximum component error below 0.000000269. These
measurements cover pose data and establish the reference for the runtime
transition. The current Android playtest still draws a fixed right stance.

### Resting feet in the Android cartridge

The interactive cartridges now choose a foot from the last walk frame
and advance the standing clip as Max stops. An ordinary shuffle ends on
the left resting foot. Both Android renderer configurations produced the
same 931 frames. After 72 moving diagonal frames the checker compared
all 56 following rest frames. Hiding the legs changed every one of those 56
framebuffers. All 56 also differed from the prior fixed-stance build. At the four releases the Android cartridge
and the 16 ms Mac run both selected left, right, left and right. The
forward-right release still encounters different slope timing in the two
runs. Android held frame 9.6 there and the Mac held 9.12.

| Android frame | Mac tick | Foot | Phase difference | Boot outline intersection / union |
| ---: | ---: | --- | ---: | ---: |
| 851 | 828 | Left | 0.4800 | 2157 / 2458 (87.75%) |
| 883 | 884 | Right | <0.000001 | 2269 / 2434 (93.22%) |
| 915 | 948 | Left | <0.000001 | 1939 / 2403 (80.69%) |
| 949 | 1016 | Right | <0.000001 | 2060 / 2391 (86.16%) |

To repeat the image comparison, capture the native diagonal fixture with
the normal and raised leg roots. Decode the visible and hidden cartridge
framebuffers and run `check_walk_outlines.py NATIVE CARTRIDGE --resting`.
The comparator checks that the input-driven native states and the two
cartridge clocks agree before comparing silhouettes.

On Android 15 arm64 with ParaLLEl-N64, the standalone ROM saved a
right-foot transition at frame 4.800000191 and stage time 15.647856.
A new process restored both numbers, produced 55,458 stereo frames and
paused at 17.263910. The verified Pak payload occupied 51 pages with
a 12-byte pose footer. The preceding diagonal cartridge loaded a copy of
this note and resumed gameplay using its older standing pose. The new
cartridge loaded a copy of the earlier moving diagonal note and restored
walk frame 1.457657337.

The assembled little-endian cartridge entered Temple from New Game,
reached NGCAVE and paused at stage time 19.648022 with 858,507 stereo
frames produced. The private transfer package is
`Montezuma-Resting-Foot-Playtest.zip`, SHA-256
`528171fdd7eea27938a8931494130de133c3e60af981f9815b13409eb43b1159`.

### Keeping the boots visible after a stationary turn

Releasing the turn control selects the left resting foot while the camera
still rotates. The Mac trace held that foot through ticks 426–429,
496–499 and 541–544. The cartridge had selected the correct pose, but
hid both boots for the first two displayed frames after one turn and
three after the other. The renderer now draws the selected stance during
the remaining camera rotation.

On Android 15 arm64 with ParaLLEl-N64, hiding the player changed every
one of the 22 release frames tested. Comparing the new cartridge with
the previous one changed exactly frames 675, 676, 717, 718 and 719.
All 931 displayed states and all 931 framebuffer hashes agreed between
the new culled and unculled draws. For the native check, pass
`--campaign campaign.csv` to `check_native_turn.py`. For the cartridge
check, pass `--hidden HIDDEN_LOG` to `check_player_view.py` alongside
the two visible logs.

The interactive standalone restored the right foot at frame 4.800000191
and stage time 15.647856 after a cold Pak load, then produced 55,458
stereo frames. The assembled cartridge entered NGCAVE from New Game,
paused at stage time 19.648022 and produced 858,507 stereo frames.
The private transfer file is `Montezuma-Turn-Release-Playtest.zip`.

### Temple cave pacing while looking at Max’s boots

The first-person renderer now keeps the last 10 leg and 24 arm joint
transforms. A change to the player position, yaw, clip or animation
time recomputes that body's joints. Lighting, the camera frustum and
the submitted draw commands still use the current frame. The cached
transforms occupy 1,632 bytes. The new Android cartridge matched the
preceding reference on every one of the 931 fixed-input framebuffers
and completed the render check in 2,834 core callbacks, down from 2,837.

On the interactive Android 15 arm64 ParaLLEl-N64 standalone cartridge,
looking down and walking forward and back measured 23.75 fps in the
five-second walking window, up from 23.52. With 1,900 core callbacks
between the cave input marker and the pause press, the previous build
reached stage time 36.144299 and the new build reached 38.656116. Their
resting positions differed by 0.0635 world units after walking. A second
comparison omitted translation input. The five consecutive cave windows
then sampled the same player position throughout.

| Stationary cave window | Previous fps | New fps |
| ---: | ---: | ---: |
| 1 | 26.51 | 26.89 |
| 2 | 26.60 | 26.66 |
| 3 | 26.98 | 27.36 |
| 4 | 29.57 | 29.84 |
| 5 | 29.00 | 29.34 |

The new standalone ROM cold-loaded the right resting foot at frame
4.800000191 and stage time 15.647856. Playback resumed for 55,458 stereo
frames. The assembled little-endian ROM reached NGCAVE through New Game
and paused at stage time 19.680023 with 857,973 stereo frames produced.
The private transfer package and rebuild hashes are recorded in the
[source audit](../../../LEGAL_AND_RELEASE.md#cave-pacing-playtest-rebuild).

The fixed-tick timing cartridge isolates the cost at an identical pose.
After the normal opening drop, it looks down, walks forward and back,
and measures 500 rendered frames over 1,000 physics ticks. It waits for
the graphics queue at both timing boundaries. Both builds started and
ended the measurement in NGCAVE at position (-16.250589, 13.695014,
177.052780), yaw zero, pitch -1.570796 and right-foot frame 9.6. The
previous cartridge took 17.902891 seconds (27.928 fps), and the new one took
17.718767 seconds (28.219 fps). Both runs missed the 30 fps gate.

To build the timing cartridge, use the staged filesystem from an
interactive Temple build with the first-person player enabled. Run in Bash
from the repository root and replace MY-TEMPLE with that build label.

```bash
source scripts/n64/env.sh
out="$mr64_repo/build/n64/demo/MY-TEMPLE"
make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
    BUILD_DIR="$out/obj-idle-feet" FS_ROOT="$out/fs" MR64_PLAYER_OPENING=1 \
    MR64_RDP_COMPAT=1 -j8 n4_idle_feet.z64
```

## Locating the forward-right discrepancy before the cave

The portable host replayed the private 16 ms native diagonal recording
from ordinary Temple entry. Each of the 1,056 updates used the original
row's simulation step, including the two longer startup steps. Changes
in the native key log took effect on their recorded next tick. Both
runs entered FUNNEL before any directional input.

At the first slide contact, tick 363, the three-dimensional position
difference grew past 0.00001 world units for the first time, to 0.001698.
Both players had been falling vertically at 25 units/s. At tick 381 the
position difference reached 0.10537. The host then lost health at tick
399 in FUNNEL, reaching 0.8938. The native player kept full health
through the entire recording. Immediately before forward-right input at
tick 781, the host was already 0.777767 units farther left and 0.166031
units farther along positive Z. This narrows the next physics comparison
to contact and damage on the opening slide, several seconds before the
first diagonal. It also explains why matching the stride animation alone
cannot align the two paths.

The velocity traces narrow down the health loss. From ticks 398 to 399,
the host's vertical velocity changed from −21.14 to −10.41 units/s.
Its 0.1062 health loss is consistent with the existing impact rule of
one percent of the entire impact once it exceeds ten units/s. The native player was already slowing on approach.
Its sharpest change in that interval came one tick later, from −18.37 to
−8.91. Those are whole-tick velocities. The cartridge evaluates impact
in substeps, so these rows identify the contact to inspect without
establishing a different damage threshold.

## Directional field on the Temple slide

A fresh headless Mac reference captured 510 physics substeps through FUNNEL.
The observer recorded the velocity before the sweep, the velocity requested
by the forces, and the constrained result. All 1,057 campaign rows matched
the earlier diagonal capture after excluding wall-clock logging.

On entering the velocity field, Max was moving at about (−0.94, −23.03,
−9.68) units/s. The original applied full drag along the field direction
and one quarter drag across it. The corrected C calculation, including
gravity and air resistance, reproduced every requested velocity component
at the nine printed significant digits for 69 consecutive contact-free
substeps. The previous implementation omitted the perpendicular component.

Using production contact handling, the corrected portable host kept full
health through all 1,056 opening inputs. The first-contact timing offset
and the forward-right position difference remain. A separate trial that
sampled contacts at the current position and used previous-contact
friction reduced the tick-399 position error to 0.0009 world units.
Later in the cave it still differed by 0.48 units. This contact trial
was confined to private diagnostics.

The complete fixed-step controller fixture collected all 84 Temple
treasures in 84,012 inputs, reached SEEYA with one hat and 61,450 stage
points, and triggered the completion state. The staircase approach now
tracks progress along the long descent and still times out if it stalls.
An independent normal Cat Caves run collected 74/88 and reached ENDIT in
55,460 inputs with 68,400 points and three hats. Fixed input recordings
for the remaining seven stages and all nine perfect bonuses reproduced
every prior host row. The old Temple and Cat recordings diverged after
the field change. The revised recordings are required for a new full
cartridge route.

Three previously earned Android notes restored on the new host. All
353 continuation rows matched the earlier host, including two generations
of Cat Caves and the Temple resting-foot note. The 226-test suite passed.
Both interactive Temple ROM variants built and passed filesystem checks.
The updated Android cartridges subsequently passed the [opening and cold-save checks](../android-mupen/RESULT.md#playing-the-corrected-slide-and-restoring-the-previous-android-campaign). The ares replays are queued.

The assembled diagnostic ROM embeds the revised Temple and Cat recordings
alongside the other seven regular stages and the ending. Its filesystem
check verified 2,734 members and 64,136,783 payload bytes in a
64,995,328-byte cartridge. The normal route totals 455,182 controller
inputs. This verifies assembly. An uninterrupted replay must still verify
the stage transitions and ending on this revision.

A separate ares Temple comparison measured the existing body lookup change
using the earlier physics build. Both cartridges completed Temple and
matched all 26,526 host positions. The four sampled framebuffers matched
pixel for pixel. Whole-stage throughput measured 31.151 and 31.176 fps,
respectively. Windows below 30 fps fell from five to four. Neither mixer
reported clipping or an underrun. These measurements cover the desktop
Temple route. The Android cave benchmark is recorded separately above.

### Independent 32 ms slide check

A second original Mac opening used the 32 ms diagonal fixture. Over 528
inputs Max kept full health. With the same input and time-step sequence,
the earlier portable build finished at 0.8936 health and the corrected
build at 1.0000. Ground position still differs. Immediately before the
first diagonal the corrected position was 0.315 world units from the Mac.

The two native physics captures contain 510 substeps at the shorter
interval and 280 at the longer one. Selecting from each capture by
the exported FUNNEL field bounds, speed above 6.25 units/s, and zero
contacts on the current and previous substeps yields 71 and 35 samples.
The corrected C helper plus gravity and air drag matched the requested
velocity on all three axes. Maximum component errors at the printed
precision were zero and 0.00000006 units/s respectively.

### Contact timing at the original player position

A host probe loaded the production Temple collision mesh and queried it at the
recorded Mac player center on each physics substep. Across 510 substeps at
16 ms and 280 at 32 ms, contact presence matched on every row (168 and 112
positive contacts). Querying one requested displacement ahead detected the
first contact one substep early in both captures. Each capture then had two
false positives and one missed contact. Applying a minimum penetration of
0.0127 at the original center excluded 79 and 52 genuine contacts.

On the 280 positive contacts, projecting the original requested velocity
against the mesh normals at the original center reproduced the constrained
Mac velocity to within 0.00414 units/s per component. Probing at the
predicted position raised the worst component errors to 0.676 and 0.480
units/s. For the 251 positive-contact rows with a subsequent sample in the
same tick, advancing by constrained velocity times substep duration predicted
the next Mac position to within 0.0000082 world units per component.

This isolates a timing discrepancy in static slide contact. The comparison
starts each sample at the original Mac position. It does not establish
free-running trajectory agreement or cover moving platforms and drum skins.

### Continuous slide and upper cave contact trial

A private host build sampled contacts at Max's current center, projected the
requested velocity before advancing, and calculated friction from the previous
substep's contact and velocity. The same original input and time steps drove
production and trial from New Game. Both kept full health over all 1,056 short
and 528 long ticks. At tick 399 of the short run, position error against the
Mac fell from 0.30346 to 0.00093 world units. The first error above 0.01 moved
from tick 373 to 435. The long run crossed 0.01 at tick 191 instead of 187,
but finished 0.84953 units from the Mac compared with 0.32260 in production.
Including the controller and directional field forces in the friction load
increased position error at short tick 420 from 0.00552 to 0.08355.

The ordinary perfect-Temple controller reached the rocking slab and the cave
exit ledge in the trial. It then missed the upper cave gem and fell. The
fixture stopped after 5,613 inputs in NGCAVE with 1,000 points. Production
completed the same controller route with all 84 treasures. The trial remains
private. A closer first impact alone did not preserve traversal.

Across adjacent samples within a native tick, the next starting velocity
agreed with the preceding constrained velocity within 0.000002 units/s in
both captures. This bounds any velocity change between those two observation
points on the opening slide.

### Native contact normals and the second face of the slide

Two fresh headless Mac runs recorded each returned contact normal alongside
the bounded player sweep trace. Both ordinary input fixtures passed their
animation checks and the 790 velocity records matched the earlier captures
byte for byte. Enable `MONTE_PLAYER_CONTACT_PLANES` with the existing bounded
vector observer to write one row per plane. The zero-based sweep index
identifies the corresponding velocity row even when ten rows share one tick.

The two windows contain 270 single-plane and ten two-plane contacts. For
each, choosing the nearest admissible velocity from the requested velocity,
its face and intersection projections, and zero reproduced the original
result within 0.000001 units/s per component when using the original normals.
The native feasibility test allows 0.001 units/s inward relative to a plane.
On two 32 ms samples the original accepted inward components of 0.000198
and 0.000382 units/s and returned the requested velocity unchanged.

A free-running host trial exposed a different source of error at 32 ms.
At sweep 84 it touched the next face at a depth of just 0.0000343 world units.
The Mac added that face at sweep 85. By then the trial velocity was already
0.6214 units/s away. In a separate trial, using the preceding substep's
gravity and drag to compute friction reproduced the first post-impact
acceleration on both captures to the displayed four decimals. Applying
that load and the native velocity tolerance together still left position
errors of 0.443 and 0.882 units at the end of the two openings. The published
ROM retains its verified cave traversal.

### Position after each native slide contact

On the opening slide, multiplying the returned velocity by the substep
duration and adding the starting position reproduced the next Mac position
on all three axes for every adjacent pair. Both arithmetic operations use
single precision. The 16 ms capture matched 509 advances and the 32 ms
capture matched 279, including all ten observed advances with two contact
planes. Using the requested velocity instead missed 155 and 93 advances
respectively. This bounds the search for the early second-face contact:
there was no measurable additional position adjustment after applying the
returned velocity in these windows. A free-running N64 comparison still
needs to reproduce the velocities and face choices from its own positions.

Run `python3 n64/tools/check_slide_positions.py PATH16/steps.csv PATH32/steps.csv`
on the two continuous ten-substep captures from the native vector observer.

### Isolating the early second slide face

At 32 ms the experimental host and Mac entered the first contact at the
same position with the same requested velocity. Their surface normals
already differed by 0.000066 on the vertical axis. To test whether that
difference could explain the later contact timing, a private host replay
used the recorded Mac normal only while it detected exactly one face during
the first continuous contact interval. It still chose its own contacts,
computed acceleration and velocity, and integrated its own position.
The second face and all subsequent normals came from the host mesh.

| Native tick | Positions compared from first contact through the following sweep | Exact starts with host normals | Exact starts with recorded first-face normals |
| --- | ---: | ---: | ---: |
| 16 ms | 88 | 3 | 88 |
| 32 ms | 48 | 1 | 48 |

At 32 ms the second face then appeared at sweep 85, matching the Mac.
The requested velocity stayed within 0.000004 units/s per axis in both
windows. Over the whole 528-tick opening the final position error fell
from 0.882 to 0.278 world units. Two independent geometry trials, projecting
the sphere center directly onto the interior plane or evaluating the final
barycentric weights in double precision, still hit the second face early.
The next physics comparison should measure how the original produces the
contact point and normal in room coordinates. The recorded normals were
used only to isolate the discrepancy and are absent from the cartridge.

### Contact points on the opening slide

The bounded native plane trace now includes the world-space surface point.
Two fresh runs repeated the 16 and 32 ms input fixtures and reproduced the
previous 790 sweep records byte for byte. For all 290 returned planes,
subtracting the observed point from the starting sphere center and
normalizing reproduced each surface-normal component within 0.000000030.
Center-to-point distances ranged from 0.46875 to 0.49987 world units for
the half-unit player sphere. Use the existing position checker with
`--check-planes` and a sibling `planes.csv` for each capture.

At the first 32 ms contact, a perpendicular projection onto the triangle
built from the retail FUNNEL vertices gave a distance of 0.4915783. The Mac
reported a point 0.4915233 units from the same sphere center. The largest
position difference lay along world Z at about 0.0000645 units. This gives
a direct point comparison for checking the native geometry transform before
changing the slide response in the player.

### Reconstructing slide contacts from the authored room plane

The original represents a face in two dimensions on the room's authored
partition plane. Reconstructing the plane origin and both axes from the
retail plane record, projecting the starting sphere center into that frame
and transforming back reproduced all 152 observed world-space points on the
first slide face, bit for bit. This includes 100 points in the 16 ms capture
and 52 in the 32 ms capture. The plane record and room translation supply
the geometry. The trace identifies the face and supplies the player position
and the expected result for comparison.

Run `python3 n64/tools/check_slide_plane.py PATH/t1.wpr CAPTURE16 CAPTURE32`
on the two private capture directories. A private free-running host trial
using the authored planes and basis projection detected the second face on
the original sweep 85 at 32 ms. The final position error fell from 0.882 to
0.234 units. At 16 ms the trial lost health, ending at 0.8963 while the Mac
finished at full health. The trial approximated the face boundary with a
3D triangle test. Edge contacts and the subsequent landing need comparison
before this change goes into a playable cartridge.

### Face and edge contacts through the Temple slide

The slide checker now projects each collidable FUNNEL triangle into its
authored plane. At each original player position it selects the closest
point inside the triangle or on its edges, transforms back to world space
and checks the sphere radius. It obtains the complete contact list from
the room geometry before comparing it with the trace. All 790 sweeps
matched, including the empty lists. All 280 face points and ten edge points
had exactly the recorded float coordinates. Altering one recorded point
by 0.0001 caused the comparison to fail on that sweep.

In the earlier interior-only host trial the 16 ms health loss occurred at
tick 667 in NGCAVE. With the plane-space edges and a simultaneous velocity
projection on two static contacts, the private trial reached the cave at
full health on both opening fixtures. Its final position was 0.011 world
units from the Mac at 16 ms and 0.279 at 32 ms. These endpoint measurements
cover the complete opening including the directional inputs.

The perfect-Temple controller previously waited indefinitely when this
trial came to rest 0.027 units behind its cave approach threshold. The
fixture now accepts a fully settled landing up to 0.15 units farther back
and walks to its existing jump target. From retail New Game a fresh native
run reached the east ledge at tick 777 at full health. The private host
trial collected all eight entrance treasures and kept full health through
6,854 inputs, then failed to pass the moving eye gate. The established
playable ROM and its perfect route remain the cartridge baseline.

### Perfect Temple with the authored-plane host trial

Changing the timing of jumps at the entrance gate did not free the blocked
trial. The right eye panel was still enabled. Four-tick object samples
showed that the fallback panel and the counter's disable actions had already
fired before the right plate enabled its eye. In the successful reference
route the right eye stayed disabled after both buttons. Both runs awarded
the 200 entrance points, so the score alone could not establish passage.

The new ordinary controller fixture lines up west of both plates and crosses
each once going east. A fresh native Mac New Game reached FLEX at tick 6,282
with 8/84 treasures, 5,200 points, full health and all three hats. The
authored-plane host trial reached the same room with the same totals.
In the later secret passage the guard followed Max through the door and
dropped its gem on the Jeffer side. The controller collected it, walked back
into SECROT and completed the east passage with its existing room checks.

Two independent 16 ms host runs of `fixtures.temple_perfect_slide` from New
Game matched all 65,336 controller inputs and all 65,337 state rows. Both
finished in SEEYA with 84/84 treasures, 61,450 stage points, one hat,
0.80 health and completion state 4. All 233 host tests passed. Cartridge
execution, frame pacing and Pak restoration with this experimental collision
implementation still need verification.

### Assembling the authored-plane Temple cartridges

The converter's opt-in `--authored-planes` uses the room's validated BSP
face lists to export the original partition plane for each solid triangle.
This preserves distinct records for coincident faces. The earlier private
byte-replacement prototype missed four records in SUE. The direct conversion
tagged all 2,742 records across 34 rooms. The new export retains the
canonical save identity 2c05e38f. A fresh host run using this export
reproduced all 65,336 inputs and every state of the perfect Temple finish.

The private interactive RDP compatibility build links the experimental player
with the first-person opening enabled. Its filesystem audit verified all 213
files, totalling 4,829,491 payload bytes. The little-endian cartridge is
5,423,104 bytes. Reversing the words reproduced the canonical cartridge byte
for byte. Its SHA-256 is
`3ac61f7b7dee98249fe2b4971294d4f7f4c3421c6a191ec7c1044b2b8865ccbc`.
The separate fixed-input diagnostic contains one additional file, the perfect
route. Its SHA-256 is
`e4f9f861843ccf3c32a4b7a3e350670f0ac9549a30c54b6fffad739997d29fab`.
Neither image has yet completed a cartridge boot test. The current
owner playtest package is the earlier verified build.

### Timing the authored-plane Temple replay on virtual Android

On virtual Android 15 with ParaLLEl-N64, Angrylion and CXD4, the experimental cartridge reported five complete timing windows entirely within the opening NGCAVE visit. The median was 20.36 fps, and the slowest was 11.18 fps across inputs 836–948. All five windows fell below 30 fps. This measures the fixed-input replay and includes the cost of the full game. It does not isolate the collision routine.

To attribute a timing window to a room, the checker looks up both endpoints in the host trace by stage clock, verifies position and hat count, and checks the room on every intervening input. Windows spanning multiple rooms contribute only to the overall count. Run `python3 n64/tools/campaign_room_pacing.py CARTRIDGE_LOG HOST_CSV --standalone` on a completed Temple route. Add `--in-progress` for an active capture.

The collision query now retains the most recent projected face geometry in 32 slots. Each hit compares the source triangle, including its corners and plane, before reusing edge directions and lengths. This matters when the room streamer reuses an address. The regression probe changes the plane and then the vertices at one address and verifies both new contact results.

In two host runs per version, the original query took 17.58 and 17.38 seconds for the full route. The cached query took 16.85 and 14.62 seconds. All four runs reproduced all 65,337 gameplay rows including the 84/84 exit. A fresh Pak load on the two-surface slide also matched through input 1,700. Both cartridge filesystems passed verification. Android timing for this revision is being measured separately.

### Full authored-plane Temple replay on virtual Android

The fixed-input standalone cartridge ran from New Game through SEEYA and Play Again in the ParaLLEl-N64 core on virtual Android 15 with Angrylion graphics and CXD4 RSP. All 131 scheduled gameplay checkpoints and all 84 treasure pickup events matched the independent host route across 65,336 controller inputs. Max finished with one hat, 0.80 health and 61,450 stage points. The results screen added nine 500-point health steps for a total of 65,950. The driver reported 30,301 changed sampled images. This was a diagnostic controller replay on the virtual device.

Across the complete route, 176 of 249 gameplay timing windows were below 30 fps. The median was 26.78 fps. The slowest full window measured 6.30 fps in FLEX across inputs 6,945–7,007. NGCAVE's five full windows had a median of 20.36 fps, and PLACE's ten had a median of 20.79 fps. The game mixer submitted 38,631,424 stereo frames with zero underruns or clipped samples. All 30,720 audited cache samples matched. These measurements precede the projected-face cache change.

Run `python3 n64/tools/check_live_finish.py --perfect-temple --authored-slide HOST_CSV ANDROID_LOG` to check the inputs, pickup locations, final score and restart. Use `campaign_room_pacing.py --standalone` and `check_audio_counters.py` on the same log for pacing and sound.

### Android opening with cached collision geometry

Four fresh virtual Android processes played the same 3,500 inputs in baseline, cached, cached, baseline order. Both baseline runs reached input 3,500 at video callback 4,244. Both cached runs reached it at callback 3,861 (9.0% fewer). The seven sampled gameplay states and all pickup events matched the host on every run. The five complete NGCAVE windows improved from a median of 20.36 to 21.78 fps and from a minimum of 11.18 to 16.40 fps. Window boundaries vary with speed. All five stayed below 30 fps on both builds.

The interactive ROMs from the normal standalone and campaign build scripts also reached the cave through New Game on virtual Android. Each saved to a private test Pak and restored that save through its ordinary menu in a new process. Temple restored generation one at 14.655869 seconds with CRC `c52efc99`. The assembled campaign restored generation one at 14.671868 seconds with CRC `a7e237c0`. Controls resumed in both. The standalone delivered 55,458 stereo frames after loading, and the campaign delivered 55,394.

### Comparing edge distances in Temple collision queries

The collision query ranks three candidate points to find the closest edge of an authored face. It now compares their squared distances. During the first 3,500 Temple inputs this removed 233,022 calls to the two-dimensional length function. Across the full 65,336-input route it removed 3,454,128 calls. The final collision response still computes the contact distance.

A host capture retained the triangle, query center, cache slot and original result for all 77,674 face queries in those first 3,500 inputs. Replaying the capture produced bit-identical closest points. Across three alternating trials of 36 passes each, median CPU time for the captured queries fell from 0.11474 to 0.09281 seconds on the Mac. Android frame pacing requires a separate cartridge measurement.

The integrated host reproduced every recorded gameplay row for all nine normal stages. Replaying the native Mac opening inputs at 16 ms and 32 ms preserved the previous host trace at every step and reached NGCAVE at full health in both cases. The nine perfect bonus routes and twelve fresh-process bonus restores also passed. The baseline and candidate diagnostic Temple cartridges contain byte-identical game filesystems.

### Stomp recovery on the landing substep

A private native Mac trace of the last 32 ms test jump showed the floor stopping Max on substep eight of ten. His boots had already advanced two substeps into retraction in that displayed frame (animation frame 5.471315). The N64 player now starts recovery in the substep where it detects contact after extension. The remaining substeps advance the recovery animation before the next draw.

The portable host replayed the Mac controller sequence from the ordinary Temple entrance, including twelve cave jumps at each rate. At 32 ms, combat-phase disagreements fell from ten updates to four out of 1,170. At 16 ms they fell from eight to two out of 2,340. All six early hold durations still matched at both rates. A remaining source of error is takeoff velocity. On the last 32 ms jump the Mac finished the first update at 2.81705 vertical units/s and the host at 2.88642. The host reached the floor one update later. Cartridge comparisons at both rates are pending.

Six cold restores immediately before, on and after late-stomp recovery reproduced every remaining host gameplay row. All nine campaign routes kept their previous movement, scores, collections and exits. Rat Race changed combat phase on two recorded updates. All nine perfect bonus routes also passed. The flat-floor regression test fails with the previous player and passes with the landing correction.

### Takeoff speed and the last stomp frame

In the last 32 ms cave jump, the Mac physics trace shows two substeps of contact as Max leaves the floor. The jump impulse already contributes to air resistance. The previous supporting surface also slows his outward motion while he is still within its contact radius. With those two effects the flat-floor regression reaches 2.817045 units/s at the end of the first update, against 2.817046 on the Mac. The stomp now finishes when the retracting boots reach frame 24. At 16 ms a late landing can leave frame 23.85 visible for one last update.

From the ordinary entrance, the N64 host matched the Mac combat phase on all 1,170 updates of the 32 ms fixture and 2,339 of 2,340 at 16 ms. The remaining difference was the landing on update 2,274, when the host still showed extension and the Mac had begun retraction. A separate diagnostic that placed Max at the recorded Mac position just before each jump matched all 3,510 phases. That diagnostic isolates the launch response from differences accumulated on the approach.

Two independent ordinary-input Temple runs collected all 84 treasures in 75,739 inputs, reached SEEYA with 61,450 stage points, one hat and 0.70 health, and produced identical recordings and host state rows. The eight other normal stage traces retained every gameplay row from the landing-substep revision. The nine bonus stages still reached perfect results. The standard perfect-Temple check now detects the converted authored-plane level, selects its feedback route, and builds its diagnostic with the interactive demo's first-person assets and renderer profile.

Twelve cold loads spanning launch, touchdown and the end of retraction reproduced the remaining host trace at both update rates. Six notes created before the takeoff change also reproduced the remaining trace of a run that switched physics on the corresponding input. Both interactive ROMs passed their cartridge filesystem checks, with 213 files in Temple and 2,736 in the assembled campaign. Android cartridge execution for this revision remains queued.

### Comparing framebuffer captures across desktop and Android cores

The virtual Android campaign's ISViewer log clipped the full-width framebuffer rows. Its gameplay, sound and timing records are usable, but it cannot supply complete stage-opening pictures. For cross-core image comparisons, build the diagnostic in a fresh object directory with `MR64_SHORT_FRAME_ROWS=1`. The cartridge writes up to 96 pixel bytes per message. On Android, run `scripts/n64/decode_core_frames.py CORE_LOG NEW_DIRECTORY`. The desktop ares runner now decodes the same fragments while retaining support for full rows.

Replaying the previously captured Android Temple messages for frames 558 and 562 through the desktop capture reader reproduced both independently decoded 320×240 RGB images pixel for pixel. This checks the capture readers. Visual agreement with the Mac game requires matching gameplay frames and the scene-specific image checks.

At input one of all nine stages, every row in the assembled Android log retained at least its first 59 complete pixels. The leftmost 59×240 RGB pixels matched the same region in the desktop ares campaign at every entrance (127,440 pixels in total). The full image is 320×240. The center and right side need a fresh short-row capture for an Android comparison.

The authored Temple jump probes subsequently completed on virtual Android 15. From the ordinary entrance the cartridge matched the host combat phase on all 1,170 updates at 32 ms and all 2,340 updates at 16 ms. Both mixer checks passed, with 1,161,728 and 1,402,880 stereo frames respectively.

The corrected Android campaign diagnostic produced complete 320×240 entrance pictures through Circus. Dragonfly, Monkey Madness and Circus matched their older desktop ares entrance pictures pixel for pixel. At the Dragonfly entrance, the ceiling edge differed from the native Mac reference by 0.125 scaled rows and the maximum mean color-channel difference across the ceiling and wall bands was 2.14 levels out of 255. The Temple, Cat Caves and Lair pictures differed from the older ares captures. Those stages need comparison against the same cartridge revision before attributing the differences to an emulator.

### Native visibility of the Temple entrance staircase pearls

A fresh headless native New Game collected the CANNY gem at tick 254 and
the NGCAVE gem at 1,653. The six ENTER stair pearls registered at ticks
3,142, 3,193, 3,236, 4,617, 4,658 and 4,687. Max reached FLEX with 8/84
treasures and 5,200 points. A second run used a private data clone with only
the six stair pearls hidden. Player room, camera, angles, score and treasure
matched on the first 3,142 trace rows.

Subtracting the hidden view from the original isolates the pixels contributed
by the pearls. On the first staircase approach, the six sampled presentations
(6,744, 6,768, 6,792, 6,840, 6,888 and 6,936) contained 60, 213, 133, 267,
462 and 1,200 changed pixels respectively after scaling the gameplay viewport
and excluding the N64 HUD margins. These counts include visible fragments of
multiple pearls when they enter the frame. Both source captures remain private.

Use `n64/tools/measure_temple_pearls.py NATIVE_VISIBLE NATIVE_HIDDEN CART_VISIBLE CART_HIDDEN`
to measure the two masks and their overlap. All six same-image control pairs
gave an intersection over union of 1.0. An all-hidden cartridge control gave
zero detected pixels in all six. The Android measurement uses separate
diagnostics with the production object renderer and the recorded native camera
views. It measures the foreground pickups independently of movement parity.

The comparison also reports overlap for each eight-connected native fragment.
At presentation 6,768 the upper pearl contributed 106 pixels and the next
pearl down contributed 107. At 6,792 the upper pearl contributed 128 pixels
and five pixels of the next pearl touched the lower comparison boundary.
Removing one fragment from a same-image control reported zero overlap for
that fragment and retained every pixel of the other at both presentations.

Projecting the converted upper pearl's world position from the six recorded
camera poses gives a second check on placement. On the last five views, its
predicted center and the native mask centroid differed by at most 0.92 pixels
horizontally and 1.18 vertically. At the earliest view the differences were
3.00 and 1.19 pixels. The next pearl down at presentation 6,768 was within
0.56 horizontally and 1.37 vertically. The clipped five-pixel fragment at
6,792 cannot establish the center of that pearl. These are projected object
positions compared with native pixels. Rasterized cartridge coverage still
requires the paired Android captures.

The hidden-pearl native control also completed both flights of stairs and
reached FLEX with 8/84 treasures. All 6,316 recorded states agreed with the
unmodified run on room, player and camera positions, yaw, pitch, health,
game state, score and treasure count. This extended comparison sampled
285 presentations after tick 2,900. On the second flight the mask detected
pearls in ten consecutive samples at ticks 4,460–4,568. Their visible area
grew from 14 to 637 pixels before the nearest pearl crossed the lower
viewport boundary. Across the 135 samples after the sixth stair pickup,
the visible and hidden runs had identical gameplay-region pixels.

Two additional diagnostic ROMs reproduce those ten second-flight cameras.
Both disable the three first-flight bodies already collected on that route.
The paired control hides the three remaining pearls as well. Android frame
capture and comparison for these camera positions are pending.

On the second stair flight, the converted upper pearl (instance 18) came
within 1.12 horizontal and 1.95 vertical pixels of its visible native
fragment centroid on seven successive views, presentations 9,648–9,792.
Its native area grew from 80 to 637 pixels. The other pearl visible at
9,672 (instance 16) contributed 100 pixels and was within 0.08 horizontal
and 1.58 vertical pixels. At 9,816 the upper pearl's projected center was
at row 236. Only 126 pixels above the HUD mask remained, so that fragment's
centroid cannot locate the center. These comparisons use the recorded Mac
camera, the standalone cartridge's converted centers, and native
visible-minus-hidden images.

The production-renderer staircase diagnostics now have paired virtual
Android captures for all sixteen native camera poses. The visible-minus-hidden
masks contained pearls in every view. Across the first six views, 2,237
of the 2,643 pixels in either mask overlapped (84.6%). Across the ten
second-flight views, 1,861 of 2,402 overlapped (77.5%). The most distant
first-flight view reached only 47% overlap, and the clipped last second-flight
view reached 51%. Both flights reproduce the pickups; their outlines differ
most at small visible sizes and at the comparison boundary.

### Native timing for the first Temple fall

The portable host replayed all 11 physics updates in the available neutral
Mac CANNY opening trace with their original durations, starting at
33.333 ms. Max's three position coordinates agreed at the printed precision
on every update. The maximum pitch difference was 0.00000037 radians.
Room, locomotion mode, health, lives, treasure and score agreed throughout.

The `n5_entrance_frames` cartridge records each presented opening frame
with its replay tick, room, position, yaw and pitch. It uses the ordinary
draw cadence and the level prefix completion check. The Temple fixture
contains the 11 native input durations and passed its 214-file cartridge
audit. The virtual Android frame comparison is pending.

The extended boot gives a visible landmark during the fall. After cropping
the measured 205 × 128 Mac viewport and scaling it to 320 × 240, the center
of the bright toe moved from (188.56, 109.41) in native frame 54 to
(181.24, 133.18) in frame 74. The ten repeated presentations between
distinct views gave identical coordinates. In the ordinary Android campaign
entry frame the same highlight was centered at (189.15, 107.28). That
campaign recording used a different first simulation step.

Use `n64/tools/temple_boot_highlight.py --native PPM...` for the original
capture or pass the cartridge PNGs without the flag. The measurement uses
the largest connected patch of near-neutral bright pixels within the toe
region, after visual identification in both views. Moving the complete
Android image down five rows moved the measured center exactly five rows,
and a blank image failed detection. This establishes a measurable trajectory
for the queued native-timed capture. It does not establish exact pose timing
or a full-frame match.

### Perfect standalone Temple on virtual Android with the Lair collision build

The standalone replay cartridge built with the 230a198 gameplay code ran
from New Game to SEEYA on virtual Android 15 with ParaLLEl-N64, Angrylion
and CXD4. The ordinary controller loop consumed 75,739 recorded inputs.
All 152 checkpoints and the complete pickup sequence matched the host.
Max earned 84/84 treasures, 61,450 base points and 4,000 health points.
The results tablet matched the reviewed pixels with the variable time field
masked, and Play Again started a new game. A one-pixel change inside the
tablet failed the comparison. After decoding the Android log, run
`n64/tools/check_live_finish.py HOST_CSV ANDROID_LOG --perfect-temple
--decoded-perfect-frame DECODED_DIRECTORY` to repeat the scorecard check.

All 31 music requests and 91 pickup sounds matched the converted descriptors
and host route. All 2,097 logged sound requests, including movement, combat
and environmental sounds, matched the assembled Android replay in order.
The mixer submitted 39,892,992 stereo frames with zero clipped samples or
underruns. These counters measure delivery to the emulated audio interface.

Median pacing was 31.13 fps. Of 257 measured gameplay windows, 93 fell below
30 fps. The minimum was 11.56 fps in FLEX (inputs 7,144–7,259), overlapping
the slowest fight window in the assembled campaign. The AC room median was
24.07 fps. The interactive download was tested separately for fresh-process
save/load and restoration of an earned perfect exit.

The native-timed CANNY cartridge rendered seven views during the eleven
recorded physics updates. At every presented tick, room and position matched
the Mac at the logged precision and heading and pitch differed by less than
0.000001 radians. Pairing the eleven distinct original views (native frames
54, 56, …, 74) in order with those eleven updates, the boot highlight
centers at the seven rendered ticks differed by at most 0.29 horizontal
pixels and 0.86 vertical pixels in 320 × 240 coordinates. This measures one
identified moving landmark.

### Temple cave controls after the contact and force-zone update

The host at `1a9335f` replayed the original Mac cave inputs at both update
rates. It matched the native combat phase on 1,170/1,170 updates at 32 ms
and 2,339/2,340 at 16 ms, preserving the earlier result on touchdown.
The complete gameplay rows matched the preceding build at both rates.
Twelve earlier saves around takeoff, touchdown and stomp retraction
cold-loaded with the same remaining gameplay rows as the preceding build.
