# Resume here

For the current hardware tests and publication steps, start with [release readiness](STATUS.md). The dated results below document earlier builds.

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

Wrap-up dated December 1, 2026; updated December 2 after the N64 merge. Read this page first when the owner says
"let's resume". It says what works, on which exact build and platform, where
everything lives, and what is actually left. Longer history is in
[STATUS.md](STATUS.md) and the evidence folders; do not re-run finished checks
unless a source change makes them stale.

## The two products

1. **The Apple app** (Apple Silicon Mac, iPhone, iPad). The original Windows
   game code is translated ahead of time from the player's own U.S. V1.29W disc
   and runs natively. Source and docs are on `main`.
2. **The N64 port** (standalone Temple ROM and full-campaign ROM). A portable
   reimplementation that runs on N64 emulators and, untested, on hardware.
   Its source merged into `main` on December 2 (PR #239). From a clean
   worktree of the merge, the README commands rebuilt the release Temple
   (`6888611b…e382`) and campaign (`68b872e3…0b94`) byte for byte, and the
   two FZ cartridges passed in stock FZ.
   December 2, later: a fresh GitHub clone of `main` at `48bd136`, with
   only `local/` and `ref/` linked, built the Mac app (`build_native.sh`,
   4 min 21 s; `verify_temple.py` passed) and all four N64 cartridges from
   the README commands. The two RetroArch ROMs were byte-identical to the
   58e2d8e download. The FZ cartridges first differed because the FZ SDK path
   reached their backtrace symbols. `scripts/n64/fz/prefix_map_cc.sh` now
   maps those paths, and two checkouts produce identical FZ cartridges
   (Temple-FZ `c6bb98be…`, Campaign-FZ `61e9ebae…`). Their code and data
   sections equal the FZ-tested 58e2d8e builds.

## What has passed, exactly

Nothing below has been tested on physical phones, a Razer Kishi, or a real
N64. "Virtual Android" is the `MR64Private35` Android 15 emulator.

| Deliverable | Build | Passed on | Not yet |
| --- | --- | --- | --- |
| Mac app | `main` `d0faba1` | Apple Silicon Mac: clean build, Temple and profile checks, live play/save/relaunch, nine-stage exact replay | Owner playtest |
| iPhone / iPad app with Harkinian Pad touch and ••• menu | `main` `685aaf8` | iPhone 17 Pro and iPad Pro 13 Simulators (earlier builds also ran on a physical iPad Pro) | Physical iPhone; current build on physical iPad |
| N64 Temple, RetroArch/desktop | `Temple-Demo.n64` `f294c7f4…0fe8` | ares 84/84; Gopher64 controls/save/cold-load; RetroArch on virtual Android | Person-played session. The later catch-up player measured 29.36 fps in FLEX and 31.26 in AC |
| **N64 Temple for M64Plus FZ** | `137475f5`, Temple-FZ `82cd181c…ea4ad` | Stock FZ 3.0.335 on virtual Android 15, Software-Renderer. Play Temple, Controls, empty-Pak notice, save and cold load in NGCAVE. | Physical phone |
| N64 full campaign, RetroArch/desktop | `Full-Campaign-ParaLLEl.n64` `68b872e3…0b94` and separate ares verification cartridges | New Game through nine stages and ending, nine Boss Starts, RetroArch on virtual Android. All nine bonuses earned and cleared perfectly in ares from one New Game. | Person-played run |
| N64 full campaign for M64Plus FZ | `137475f5`, Campaign-FZ `af91e9b2…56ab` | Stock FZ 3.0.335 on virtual Android 15, Software-Renderer. Start Campaign, Controls, save and cold load in NGCAVE and Cat Caves NEWJAG. | Physical phone |
| PadMint | `padmint.json` (Apple and experimental N64 targets) | `player-check.sh` passed Dec 2: ios on `97fd70a`, macos on `a49b6b3`, N64 on `a474649` (four cartridges) | Catalog listing (owner's go-ahead) |

Release details and evidence links: [BETA_RELEASE_RECORD.md](BETA_RELEASE_RECORD.md).

## Private downloads on the owner's Mac

These contain game-derived data and stay private.

- `~/Downloads/Montezuma N64 - Android (137475f5)/` holds the current private package. All 26 manifest entries verified. ZIP `547d2aba…8631b`.
- `~/Downloads/Montezuma N64 - Android (fdfafa2)/`: previous download, the same game as `(58e2d8e)` built reproducibly. The RetroArch ROMs are byte-identical. The FZ cartridges (Temple-FZ `c6bb98be…`, Campaign-FZ `61e9ebae…`) match a clean-clone build byte for byte, and their code and data equal the 58e2d8e FZ cartridges; only crash-backtrace symbols differ. ZIP `b0feb82b…a4d5`. Not tested on a physical phone, Kishi or console.
- `~/Downloads/Montezuma N64 - Android (58e2d8e)/`: the previous download, adding cheaper drawn limb animation (Rat Race RBOSS 25.65 → 27.20 fps in ares). On stock FZ (virtual Android 15) both FZ cartridges save, fully exit, cold start and reload on Software-Renderer. Not tested on a physical phone, Kishi or console.
- `~/Downloads/Montezuma N64 - Android (18fa8ba)/`: the previous download, adding half-rate room lighting. On stock FZ (virtual Android 15) both FZ cartridges save, fully exit, cold start and reload on Software-Renderer. Not tested on a physical phone, Kishi or console.
- `~/Downloads/Montezuma N64 - Android (00e72e2)/`: the previous download, the same layout as `(cd9fb0f)`, with player ROMs that use catch-up ticks in slow rooms. On stock FZ (virtual Android 15) both FZ cartridges save, fully exit, cold start and reload on Software-Renderer, and Campaign-FZ shows the setup message on FZ's default GlideN64-Very-Accurate. Not yet tested on a physical phone, Kishi or console.
- `~/Downloads/Montezuma N64 - Android (cd9fb0f)/`: the previous download, the same as `(4f0c7ef)` plus the FZ setup message.
- `~/Downloads/Montezuma N64 - Android (4f0c7ef)/`: RetroArch Temple and campaign with `.opt` files, the Harkinian Pad overlay, and an `FZ` folder with Temple-FZ, Campaign-FZ and the FZ skin. Built from the merged source.
- `~/Downloads/Montezuma N64 - Temple for Mupen64 FZ (a477c07)/`: earlier FZ-only folder; Temple-FZ.z64,
  Campaign-FZ.z64 (candidate 16), `Harkinian Pad FZ Skin.zip`, FZ play
  guide, checksums. **Use this for M64Plus FZ.** The older `(55aa58f)`
  folder crashes on FZ's built-in profiles.
- `~/Downloads/Montezuma N64 - Android Beta (bc2143d)/`: RetroArch Temple and
  campaign with `.opt` files, the Harkinian Pad RetroArch overlay, and
  `FZ/Campaign-FZ.z64`.

## Touch controls and the three-dot menu, by app

| Where | Touch controls | Menu |
| --- | --- | --- |
| iPhone / iPad app | Harkinian Pad's N64 controls, built in | Harkinian Pad ••• menu; gameplay controls hide while it is open |
| RetroArch (Android) | `Touch Overlay/montezuma-harkinian-n64.cfg` (generated by `scripts/n64/overlay/harkinian_overlay.py`) | RetroArch's own menu |
| M64Plus FZ (Android) | `Harkinian Pad FZ Skin.zip` via Settings > Touchscreen > Import Touchscreen Graphics, Button style Custom (generated by `scripts/n64/overlay/harkinian_fz_skin.py`) | FZ's side menu via Android Back; FZ skins cannot add a ••• button |

## Where things live

- Main checkout: `~/GitHub/montezumasreturn` (on an old local branch;
  use worktrees). N64 work tree: `build/n64/worktrees/fz-compat`
  (`codex/n64-temple-fz` = `codex/n64-temple-slide`). Docs work tree:
  `build/n64/worktrees/beta-overlay-docs`.
- Release Temple data and builds: `build/n64/worktrees/fz-compat/build/n64/demo/`
  (`temple-release-03`, `temple-fz-01`); campaign builds in
  `…/build/n64/campaign-assets/`. The FZ SDK is `…/build/n64/fz-sdk`.
- Virtual Android with stock FZ and RetroArch installed:
  `ANDROID_AVD_HOME=build/n64/worktrees/native-landings/build/landing/android/avds`
  `emulator -avd MR64Private35`. FZ source for reference is in
  `…/landing/android/fz`.
- PadMint: `~/GitHub/padmint`. Owner's sibling projects, including
  Harkinian Pad, are in `~/GitHub`.

## Rebuilding

From a clean checkout of `codex/n64-temple-slide` with the one-time SDK and
disc setup in [N64_DEMO.md](https://github.com/chrissotraidis/montezumasreturn/blob/a477c07/docs/N64_DEMO.md#build-on-macos):

```sh
export MR64_PLAYER_OPENING=1 MR64_TEMPLE_AUTHORED_CONTACTS=1
bash scripts/n64/demo.sh my-temple rdp-compat
bash scripts/n64/campaign_assets.sh my-camp boss-starts rdp-compat
bash scripts/n64/fz_campaign.sh my-camp-fz build/n64/campaign-assets/my-camp/staged   # also builds or refreshes the FZ SDK
bash scripts/n64/fz_temple.sh my-temple-fz build/n64/demo/my-temple
local/n64/venv/bin/python3 scripts/n64/package_fz_temple.py build/n64/demo/my-temple-fz build/n64/my-temple-fz.zip
```

The Mac and iPhone/iPad app build from `main`; see the README.

## What is actually left

**Needs the owner or hardware (cannot be done by an agent):**

1. Play the Temple FZ download on a real Android phone.
2. Kishi controller on a real phone.
3. Real N64 with a flash cartridge and Controller Pak (the FZ trampoline
   header and RetroArch ROMs are both console-untested).
4. Owner playtests of the Mac app and the current iPhone/iPad build.

**Campaign work an agent can do:**

1. **Earned bonuses passed.** All nine earned bonuses cleared in one New Game in ares. [Cold-load evidence](evidence/N5/live-campaign-chain/RESULT.md#all-nine-bonuses-earned-in-one-new-game-in-ares)
2. **Frame rate.** December 2: the player ROMs now merge two 16 ms ticks
   into one 32 ms tick when a slow room falls behind (`MR64_CATCHUP`). In
   ares FLEX went 26.47 → 29.64 fps, AC 27.43 → 31.26, PLACE 23.46 → 28.95 and then 31.31 with half-rate room lighting, at close to real-time speed
   ([profiling](N64_PROFILING.md#catch-up-ticks-for-players-in-slow-rooms-december-2-2026)).
   Rat Race RBOSS: 18.80 → 25.65 fps, then 27.20 with cheaper drawn rat limbs
   ([RBOSS rats](N64_PROFILING.md#drawing-the-rboss-rats-december-2-2026)); Dragonfly WRITE 23.19 → 31.48; Cat
   NEWJAG and CHURLZ at 31.2 (campaign rooms now run in the same harness).
   Lair HBOSS 26.72 → 31.27. The repaired Dragonfly route also passes the 16 ms host check. Other campaign rooms, real phones and consoles are still to be
   measured. Earlier note: Temple's FLEX (about 18 fps) and AC (about 24 fps) rooms
   and several boss rooms run below 30. FZ on the virtual phone ran 20–31.
3. ~~FZ setup hint.~~ Done December 2: on GlideN64 and the other fast
   profiles, the FZ cartridges now show a message explaining how to pick
   Software-Renderer instead of a black screen.
4. **Campaign in FZ beyond Temple.** Cat Caves NEWJAG passed play, save, exit and cold reload on Campaign-FZ-20.
5. ~~Merge the N64 source into `main`.~~ Done December 2 (PR #239).

**PadMint (needs owner go-ahead to publish):**

1. ~~Re-run player-check for ios and macos.~~ Passed December 2.
2. The experimental N64 recipe builds all four cartridges into a private ZIP. Use a Builder with N64 target support (PadMint PR #305). See [PADMINT.md](PADMINT.md).
3. Publishing: [PADMINT.md](PADMINT.md#publishing-checklist). The repository
   is private and the catalog does not list the game.

## Next goal loop (copy this to start)

**Superseded December 2, 2026: use [FINISH_GOAL_LOOP.md](FINISH_GOAL_LOOP.md).**
The text below is kept for history.

> Finish Montezuma's Return! for builders. Start from docs/RESUME_HERE.md.
> (1) Done: the N64 source is on `main`. (2) Done: PadMint player-check
> passed for ios and macos. Next, if the owner wants it, add an N64 build path (android
> ROM-ZIP target or a new PadMint target, decided with the owner) and pass
> player-check for it. (3) Exercise Campaign-FZ past Temple. (4) Work the
> seven bonus routes, one stage at a time, starting with Cat Caves (74/88 on
> the host). (5) Raise Temple FLEX/AC and boss rooms to 30 fps. Keep the
> release record's per-platform labels exact; physical phone, Kishi and N64
> console tests belong to the owner. Stop on any owner pause.

Before starting, fetch origin, check `git worktree list`, and read the
latest rows of [BETA_RELEASE_RECORD.md](BETA_RELEASE_RECORD.md).
