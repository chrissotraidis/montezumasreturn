# Finish goal loop (from December 2, 2026)

This is the next goal for an agent picking up Montezuma's Return!. Read
[RESUME_HERE.md](RESUME_HERE.md) first, then the latest rows of
[BETA_RELEASE_RECORD.md](BETA_RELEASE_RECORD.md).

## December 3 acceptance record

| Item | Result | Evidence |
| --- | --- | --- |
| 1. Ordinary routes | Halls, Temple, Dragonfly and the Cat statue routes reach their endpoints. Previously passing routes retained their inputs. | [Host and original Mac checks](evidence/N5/live-campaign-chain/RESULT.md#december-2-finish-loop--ordinary-route-checks) |
| 2. Campaign-FZ past Temple | After a full emulator exit, Cat Caves reloaded in NEWJAG with matching Pak CRC `6fd51302` on virtual Android 15. | [Stock FZ receipt](evidence/BETA/temple-fz/RESULT.md#main-menu-and-android-release-at-137475f5) |
| 3. Earn every bonus | One ares New Game cleared all nine stages and nine earned bonuses perfectly. All 2,458 sampled checkpoints matched the host. A cold load restored all nine bonus records. | [Full run](evidence/N5/live-campaign-chain/RESULT.md#all-nine-bonuses-earned-in-one-new-game-in-ares) |
| 4. Cat Caves | The original Mac game yielded the four gems behind John's Wall. The 88/88 cartridge route matches all 69,437 host states. | [Statue solution](evidence/N5/live-campaign-chain/RESULT.md#johns-wall-and-the-perfect-cat-caves-host-route) |
| 5. Room pacing | The paired replay table covers 317 normal rooms and 12 bonus rooms. It identifies each slow interval and accounts separately for the 15 other level records. | [Room measurements](evidence/N5/campaign-room-pacing/RESULT.md) |
| 6. Private release | Package `137475f5` contains four player cartridges. Both FZ builds cold-loaded NGCAVE on virtual Android 15. | [Release and CRCs](evidence/BETA/temple-fz/RESULT.md#main-menu-and-android-release-at-137475f5) |
| 7. Owner decisions | The approved private N64 PadMint target built all four players from a clean checkout. Half-rate rat limbs measured 28.65 fps in a private experiment. The release retains full-rate limbs and the original treasure rule. | [PadMint](PADMINT.md#december-3-main-menu-build) · [Limb comparison](N64_PROFILING.md#rboss-half-rate-limb-experiment) |
| 8. N64 menu | The full cartridge offers Start Campaign and the standalone offers Play Temple. Both FZ builds show US game metadata. Navigation, Controls, return and save feedback passed. | [Menu checks](evidence/BETA/temple-fz/RESULT.md#main-menu-and-android-release-at-137475f5) |

Physical phone, Kishi and N64 console checks and public PadMint publication belong to the owner.

## Starting point on December 2

The game is playable from start to finish. Nothing found so far is a broken
part of the port.

| Product | State | Tested on |
| --- | --- | --- |
| Mac app | Full campaign, ending, bonuses; builds from a clean clone (`48bd136`) | Mac |
| iPhone / iPad app | Full campaign; Harkinian Pad touch controls and ••• menu | Physical iPad, Simulator |
| N64 Temple and campaign | New Game through all nine stages and the ending; saves; all nine bonus stages clear from their direct entrances | ares and Gopher64 on the Mac; virtual Android (RetroArch, stock FZ) |

What remains is test coverage, speed and two owner decisions:

- **Earned bonuses.** A bonus opens when its stage is cleared with every
  treasure (`treasure == total`, as in the original). Only Temple (84/84) and
  Dragonfly (60/60) have automated routes that do this. The other seven bonus
  stages work, but no route has yet proved they can be earned through play.
  Best routes: Cat 81/88, Rat 43/84, Lair 20/129, Monkey 19/113, Circus
  22/99, Spikes 23/109, Halls 18/69.
- **Cat Caves statue room.** Four gems sit behind John's Wall, which rises
  when the fallen statue head rests on the headless statue's top. That top
  sits about 1.6 units above the walkway, and no surface in the room is high
  enough to drop the head from. The port matches the original for every
  mechanism tested: pushing moves the head, punches do not, and the pillar
  bumper only launches Max. The solution is unknown. If it is unreachable in
  the original too, the Cat bonus cannot be earned there either.
  [Findings](evidence/N5/live-campaign-chain/RESULT.md)
- **Slow rooms** (ares, player ROMs). Rat Race RBOSS runs at 27.20 fps, Temple
  FLEX at 29.36 and Spikes SKBROOM is unmeasured. Most other measured rooms
  run at 29.6–31.5 fps.
- **Stale test routes.** The camera change `ad94519` shifted moving-platform
  timing. These routes no longer finish on current `main`: `halls_n64_complete`
  (stops in ROOTER), `temple_live_finish` (NGCAVE portal),
  `dragonfly_live_finish` (DROPIT/JOINT), the Cat `statue-room` route (falls
  into the pit) and the native Cat route (`cat_caves_native_statue_head.py`,
  LTTONY fight).

## Rules

- **Work agentically until done.** This is a persistent goal. Do not stop
  after one item, one pull request or one report. After each item, start the
  next. When an item is blocked (it needs the owner, a physical device, or an
  idea that is not working), record the blocker and move to the next item.
  Keep cycling until every item is passed or recorded as an owner decision.
  Never end a turn on a plan alone: each turn must change the repository,
  produce evidence or finish a check. Do not mark the goal complete until the
  "Done means" audit below passes item by item with current evidence.
- **Wait without idling.** When a run takes minutes (ares, builds, the
  virtual phone), poll that same process and do independent work meanwhile.
  A slow run is not a blocker.
- **Stuck rule.** If one approach fails three times, write down what was
  tried and what was learned, try a different approach, and if that fails
  too, move on and return to it later.
- **Labels.** Name the exact build and platform for every result: ares,
  Gopher64, virtual Android, host simulator or Mac. Physical phones, the Razer
  Kishi and real N64 consoles are the owner's tests. Never claim them.
- **Private material.** Disc data, game-derived builds, screenshots and saves
  stay in ignored folders. Preserve older download folders and saves.
- **Before every commit**, run `python3 scripts/audit_source_snapshot.py --staged`.
- **Merging.** Branch `codex/…`, then `gh pr create --fill --base main` and
  `gh pr merge --merge`.
- **Commands.** No `rm -rf`; use fresh labels or move files to `~/.Trash`.
  Run only one ares instance at a time.
- **SDK.** Export `N64_INST=<repo>/local/n64/sdk` and
  `T3D_INST=<repo>/ref/tiny3d`, and use `local/n64/venv` Python.
- **Exact paths.** Gameplay sampling, fixed-tick probe ROMs and the host must
  stay exact. Player-ROM-only speedups follow the pattern of
  `level_light_half_rate` and `animations_fast_draw`: set where `MR64_CATCHUP`
  is defined, and check that the fixed-tick replay picture is unchanged.
- **Ask the owner first** before changing game rules (for example, the bonus
  threshold), making visible quality trade-offs (for example, half-rate limb
  animation), publishing to PadMint, or adding PadMint targets.

## Work items, in order

Each item lists its acceptance test. Record results in the evidence file
named, then update RESUME_HERE and STATUS.

1. **Repair the stale routes.** Use `git bisect` against `ad94519` if the cause
   is unclear. The fix is usually a waiting time or a launch point (see the
   Rat Race `corridor_wait` and Cat `balloon_launch_x` fixes).
   *Acceptance:* each route reaches its end room on the host with
   `live_stage_route.sh` or `live_cat_route.sh`, and the routes that
   already passed keep identical inputs.
2. **Campaign-FZ past Temple.** On the virtual phone (stock FZ,
   Software-Renderer), load a Cat Caves or Lair save, play, save, fully exit,
   cold start and reload.
   *Acceptance:* matching `pak saved` / `pak loaded` CRCs in
   [temple-fz RESULT](evidence/BETA/temple-fz/RESULT.md).
3. **Perfect routes, one stage at a time.** Order: Rat Race (FLOWER's 18
   rings, then RBOSS, PURDIE, INTOIT, SWEEP), Halls, Monkey, Circus, Spikes,
   Lair. `sim_feedback.py` lists the `remaining treasure` when a route ends.
   *Acceptance:* the host route clears the stage with N/N; the cartridge
   matches the host exactly in ares (`verify perfect`, like
   `dragonfly_cartridge.sh`); the bonus is earned from a New Game chain.
4. **Cat Caves.** First the three high coins: the STALFALZ coin, and CHURLZ
   coins 74 and 83. Compare peak heights with the original
   (`verify_native_feedback.py --guest-args="-wrec.wpr rec"`). Then the statue
   room. Replay `build/native/cat-statue-push-01/keys.csv` to reach the head
   (`cat_caves_native_statue_punch.py` shows how), then test ideas in the
   original before porting them. If the gems prove unreachable in the
   original, write that up and ask the owner. Do not change the bonus rule
   without the owner.
   *Acceptance:* 88/88 on the host and cartridge, or a documented proof plus
   an owner decision.
5. **Frame rate.** Measure SKBROOM and the rest of the campaign rooms with
   `temple_ac_pacing.sh` (campaign-room steps in
   [N64_PROFILING.md](N64_PROFILING.md)). Profile before changing anything: the
   section profile plus per-object timing found the RBOSS rats.
   *Acceptance:* each room's catch-up fps in ares, with the fixed-tick exact
   check still passing. Below 30, record the reason and next lever.
6. **Release after any player-ROM change.** Rebuild with the README N64
   commands under a fresh label, package into a new
   `~/Downloads/Montezuma N64 - Android (<sha>)` folder, and re-run the FZ
   save/reload check for both cartridges on the virtual phone.
   *Acceptance:* a new row in BETA_RELEASE_RECORD.
7. **Owner decisions** (ask, then act): an N64 PadMint target; half-rate limbs
   for RBOSS; anything about the Cat gems.

8. **N64 title menu (December 3 owner request).** Give both player cartridges a finished title menu. Identify the full campaign and the standalone Temple through their play choices. Verify that the emulator identifies both emulator releases as US game cartridges. Preserve native TV selection on standard console builds. Verify the default selection, navigation, save feedback and return path on the rebuilt cartridges, then repeat the private Android release checks in item 6.

## Each iteration

1. Fetch `origin`, check `git worktree list` and the branch state.
2. Pick the first unfinished item. State the acceptance test before starting.
3. Work on the host first, then the cartridge in ares, then the virtual phone.
4. Commit with the evidence and merge.
5. Report in plain language: what passed, on which platform, and what is
   next.

## Done means

Every item above is either passed with evidence or recorded as an owner
decision. The README, RESUME_HERE, STATUS and BETA_RELEASE_RECORD all agree.

## Prompt to start

> /goal Run the goal loop in docs/FINISH_GOAL_LOOP.md, starting from
> docs/RESUME_HERE.md. Work agentically and do not stop until every item is
> passed with evidence or recorded as an owner decision. Order: repair the
> stale routes, Campaign-FZ past Temple, perfect bonus routes stage by stage,
> Cat Caves, frame rate, and a new download after any player-ROM change. When
> an item is blocked, record why and move to the next one. Keep per-platform
> labels exact. Physical phone, Kishi and console tests are the owner's. Ask
> the owner before changing game rules or making visible quality trade-offs,
> and keep working on other items while you wait for an answer.
