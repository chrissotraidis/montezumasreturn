# Montezuma’s Return! release and N64 continuation loop

Gopher64 v1.2.2 completed all nine default stages in one 8 MiB New Game session. All 1,490 sampled states matched across 369,027 ordinary inputs. The cartridge played all 1,530 ending pictures, restored the earned Halls results and returned to the ninth map slot. [Uninterrupted campaign](evidence/N5/live-campaign-chain/RESULT.md#new-game-through-the-ending-in-gopher64)

The integrated source snapshot passed 221 tests from the extracted ZIP on the development Mac and reproduced both campaign ROM byte orders. The second-Mac playtest is deferred. [Snapshot and checksum](LEGAL_AND_RELEASE.md#source-rebuild-of-the-27-layout-campaign)

Normal Dragonfly supplied the seventh exit. The cartridge reached WATEND with 32,500 points and matched 46,730 host states. Normal Dragonfly averaged 28.26 fps and clipped two samples. The alternate reached WATENDX at 31.28 fps with clean audio. [Dragonfly cartridge results](evidence/N5/dragonfly-water/RESULT.md#completed-cartridge-routes)

**Earlier on 28 November.** Rat Race supplied the fifth verified normal exit. Rat Race reaches the boss, earns its 5,000-point award and exits through RATEND with 26,833 matching host/cartridge states. Its 29.79 fps average misses the 30 fps target. Lair previously reached its normal exit with 19,200 points at 28.96 fps. [Rat Race cartridge evidence](evidence/N5/rat-race-lift/RESULT.md) · [Lair evidence](evidence/N5/lair-mine-timing/RESULT.md) The three moving platforms in CONMAN now match 2,778 native transforms across their first activation and outbound passage. [Halls conveyor comparison](evidence/N5/conveyors/RESULT.md)

Active from 27 November 2026. Starting revision `e73f1bb`.

Prepare a general release of the Apple port and finish the full N64 campaign. Use the verified native macOS retail playthrough as the behavior reference. Work from current main in an isolated worktree. The older axis-radial checkout has an independent source checkpoint. Start with the [review handoff](REVIEW_HANDOFF.md), [Apple loop](MONTEZUMA_APPLE_GOAL_LOOP.md), [N64 resume plan](N64_RESUME.md) and [N5 coverage ledger](N64_N5_COVERAGE.md).

## Current priority

Deliver the standalone Temple cartridge first. Build both cartridge byte orders, reproduce the reviewed image, exercise ordinary boot, input and Controller Pak saves in emulation, and keep hardware results explicit. Use a physical N64 with an Expansion Pak, flash cartridge and Controller Pak when available. Mac playtesting is deferred to the owner. Once the demo compatibility work is established, resume the campaign and release tasks below.

### Temple interface loop

Start each pass with 320×240 captures of the current cartridge. Choose a player task, compare it with the game's own artwork and contemporary N64 references, revise it in the interactive renderer, then run the controller/Pak flow in ares and inspect the same scenes again. Build both cartridge byte orders and take the production .n64 from cold boot into play in a second emulator. Keep the comparison and an isolated playable package for review.

The title, pause, control guide and confirmations passed the first revision cycle. The second pass followed actual low health, treasure and checkpoint events from normal Temple entry to the exit. The shared air indicator also passed a normal-entry swim and resurfacing in Spikes. The menu now passes held-stick jitter, reversal and D-pad override checks in ares. The normal DRUM route now shows its five rapid pickups as a running count. Check physical stick feel and analog-TV readability when hardware is available. Continue independent emulator and campaign work in the meantime. [Interface evidence](evidence/N64_DEMO/temple-interface/RESULT.md)

## Following milestones

- **Mac delivery.** Prepare a tagged-by-revision source candidate with a tested build path from the supported U.S. V1.29W disc. On a second Apple Silicon Mac, follow the candidate instructions with a fresh profile. Build, launch Temple, move and jump, listen to audio, earn a save, quit, relaunch and resume. Record the Mac model, OS, revision, build fingerprint and save outcome. Fix the first step that requires undocumented developer setup. If the owner chooses a downloadable app, test the exact packaged app through its intended installation and disc setup flow.
- **N64 progression.** Reproduce Lair of the Lavalord’s HBOSS conversion failure. Capture native evidence of when HOT’s cobra controller creates, owns and retires MINEFACT products. Implement the observed behavior, build the ROM, and exercise the encounter from normal level entry in ares. The first milestone passes when the mines appear and retire under the observed conditions and the player can progress past the encounter. Continue to the authored exit and log any intervening blocker. [Lair survey](evidence/N5/lair-conversion-survey/RESULT.md)
- **Temple playtest.** Keep the delivered Temple review ROM available. Collect a manual start, play, pause, Pak save, quit and resume on a physical controller, plus the room and action for any control, audio or frame-pacing issue. Continue Lair work while awaiting feedback.

## Repeat for each change

1. Select the earliest reproducible failure in the current player journey. Name the exact candidate or ROM, the expected player-visible outcome, the native reference and the check that will settle it.
2. Make the smallest complete change through the normal build and play path. Preserve the supplied disc and audited extraction. Put configurations, logs and saves in a private writable play directory. Keep game-bearing builds, translated output, captures and traces in ignored directories.
3. Run the affected build and play the failing path. Compare the result with the reference, including measured differences. For shared N64 physics, rendering or save changes, rerun affected verified routes and earned saves. Serialize N64 asset staging and use fresh run labels.
4. Record revision, reproduction command, private artifact location, outcome and remaining gaps in STATUS, TEST_MATRIX and the relevant evidence or coverage ledger. If two attempts produce no new evidence, switch diagnostic method. When hardware or owner feedback is pending, record the exact pending check and continue independent work.
5. Commit a verified slice under the existing project workflow and take the next failing requirement. Report a milestone when its acceptance check passes or a decision changes the route.

## Release and completion gates

**Apple.** Reuse the Mac core on iPhone and iPad. Verify the release candidate’s clean build or install, disc setup, controls, audio, save persistence and relaunch. Retain the full campaign evidence and repeat affected routes when gameplay changes. Record physical iPhone and iPad results separately from simulator campaigns. Correct stale compatibility text, consolidate notices for the actual shipped dependencies, audit the source snapshot and history against the retail manifest, and record the contents and checksum of each proposed deliverable. Bring the exact artifact and channel to the owner for publication.

**N64.** Begin with three verified default exits out of nine. Cover the remaining six, required alternate records, WATERB and all nine bonuses, then play from a new campaign through the ending in one assembled ROM. Exercise the title, name entry, HUD, pause, restart, death, earned Pak saves, fresh-process continuation and corrupt-generation fallback. Use the [N64 continuation loop](N64_SOL61_LOOP.md) for the full media and regression matrix. Demonstrate deterministic conversion, a cartridge within 64 MB, peak memory within 8 MiB and the 30 completed-fps target. Measure sustained slow windows and local stalls. Retain Cat Caves’ verified silent opening and audible later windows when improving its roughly 20–22 fps sections. [Cat opening audio](evidence/N5/light-contributions/RESULT.md#cat-caves-audio-before-and-after-landing) Record ares, secondary-emulator and physical-console results separately. Identify the exact ROM and supported configurations for release review.
