# Review on another machine

**Android Temple and full campaign.** The private review package in Downloads is `Montezuma N64 - Temple and Campaign 230a198.zip`, SHA-256 `4dbbacff7a1b1b47d5c4267d57ae5f1a83c50a5aa4dc530f2b73aa40617480d5`. Use RetroArch with ParaLLEl-N64 and the included per-game options. Both ROMs booted, saved, cold-loaded and resumed stereo audio on virtual Android 15. Touch worked there. Stock M64Plus FZ fails at startup. Physical phone, Razer Kishi and N64 tests remain open. [Android play guide](https://github.com/chrissotraidis/montezumasreturn/blob/ee4aeef/n64/ANDROID_PLAY_GUIDE.txt) · [Package verification](https://github.com/chrissotraidis/montezumasreturn/blob/4f9ab0d/docs/LEGAL_AND_RELEASE.md#android-playtest-package-from-230a198)

**Standalone Temple for ares and Gopher64.** The current private package is `build/n64/review/temple-beams-20261129/Temple-N64-Review.zip`. Its SHA-256 is `219ff568a1d1a3424f21f395acbb5d7c8850de31d9f12df455fbd2d5f22ad172`. Extract it into a new writable folder. On macOS, open `Launch Temple.command` to start ares. In Gopher64, select the ROM with 8 MiB enabled. Both emulators averaged above 31 fps. The slowest boss interval measured 25.341 fps in ares and 26.591 fps in Gopher64. Physical playback remains pending. [Temple review evidence](evidence/N5/temple-palette-scale/RESULT.md#shared-directional-beams-on-temple)

**Standalone Temple for RetroArch.** Extract `build/n64/review/temple-indexed-parallel-20261129/Temple-ParaLLEl.zip` and open `Launch Temple in RetroArch.command`. The stock ParaLLEl-N64 core finished the stage and cold-restored an earned Pak note. For a save transfer, work on copies of both emulator profiles. [Compatibility evidence](evidence/N64_DEMO/cartridge/RESULT.md#indexed-temple-on-parallel-n64) · [Pak transfer](evidence/N64_DEMO/cartridge/RESULT.md#moving-a-temple-pak-between-gopher64-and-retroarch)

The Temple demo frontend is delivered on `main` in [PR #106](https://github.com/chrissotraidis/montezumasreturn/pull/106).
It includes the retail-art title, controller-driven menus, matching HUD,
controls pages, safe confirmations, Pak feedback and retained scene history.
This standalone cartridge contains Temple. The assembled campaign preview below includes all nine stages and nine bonuses.
The original-engine macOS build path remains in the same repository.

## Play the current candidate

From the main checkout open `build/n64/review/temple-beams-20261129/Temple-N64-Review/Temple-Demo.n64` in an 8 MiB N64 emulator. The adjacent ZIP packages that same cartridge, its big-endian counterpart and the launcher. The little-endian ROM SHA-256 is `394c0d2d3371e02b374bdd2b94ef63c88028ce3a4d0e4efc7988c48b16a9db3e`. The extracted folder includes real cartridge previews, including `previews/controls.png`.

## Play the assembled campaign preview

**Named-player engineering preview.** The private folder `build/n64/review/campaign-players-32f8213/` contains both byte orders of the 27-layout production ROM, a play guide, runtime and font notices, and file checksums. Open either ROM with 8 MiB and a port-one Controller Pak. At the title, choose Players to create a name or select Original saves. In the production ROM, Gopher64 retained the new player across a restart and recovered an earlier 391-second Temple checkpoint when switched back to Original saves. Three builds reproduced the packaged bytes. [Save checks](N64_SAVES.md#named-players-and-original-saves-across-cold-starts) · [Build hashes](LEGAL_AND_RELEASE.md#source-rebuild-of-the-27-layout-campaign)

Gopher64 v1.2.2 and ares v148 each completed all nine default stages in one 8 MiB New Game session. All 1,490 sampled states matched across 369,027 ordinary inputs. The cartridge played all 1,530 ending pictures, restored the earned Halls results and returned to the ninth map slot. [Uninterrupted campaign](evidence/N5/live-campaign-chain/RESULT.md#new-game-through-the-ending-in-gopher64)

Open `build/n64/review/campaign-indexed-20261129/Campaign-Entry.n64` with 8 MiB and a fresh Controller Pak. The adjacent guide covers the earned map, stage saves and bonus entry. The Halls exit plays the complete stereo ending and restores the results and map. The ares playback and earned-exit checks reported zero cache-coherence warnings. Two builds reproduced this nine-default, nine-bonus preview in both byte orders. Saving now retains map progress and earned bonus access. The exact production image saved and cold-loaded through the assembled title selector in Gopher64. The earlier two-stage preview is still in `build/n64/review/campaign-temple-cat-20261128/`. [Earned ending and production checks](evidence/N5/ending/RESULT.md#coherent-ending-playback-from-the-earned-halls-exit) · [Late-stage transfers](evidence/N5/rat-halls-transfer/RESULT.md)

For the optional Boss Start build, open `build/n64/review/campaign-enemy-counts-20261129/Campaign-Entry.n64` with 8 MiB and a fresh port-one Controller Pak. Pause after Temple’s checkpoint and select Stage Map. Highlight Temple and press L to enter PLACEX. At the title, select Load Game and highlight Temple. A loads the regular note and L loads the boss note. Cleared stages also offer Boss Start with zero counters if their checkpoint is empty. [Cleared Cat map and cold save](evidence/N5/alternate-exits/RESULT.md#cleared-cat-caves-from-the-original-and-cartridge-maps) [Temple Boss Start and Pak checks](evidence/N5/alternate-exits/RESULT.md#earned-temple-boss-start-on-the-cartridge)

## Download the 24 November baseline

Download the ZIP and checksum from the private
[Temple review release](https://github.com/chrissotraidis/montezumasreturn/releases/tag/n64-temple-demo-20261124).
Sign into a GitHub account with repository access. With the GitHub CLI:

```sh
mkdir -p monte-review
cd monte-review
gh release download n64-temple-demo-20261124 \
  --repo chrissotraidis/montezumasreturn \
  --pattern 'Temple-N64-Review-20261124.zip' \
  --pattern 'Temple-N64-Review-20261124.zip.sha256'
shasum -a 256 -c Temple-N64-Review-20261124.zip.sha256
unzip Temple-N64-Review-20261124.zip
```

The ZIP contains the standalone ROM, macOS launcher, controls guide, verification
notes, build/source hashes and five actual emulator preview images. It excludes
personal saves, session logs, the source disc and the developer's absolute-path
settings. No N64 SDK or source build is needed to play this review copy.

On macOS, install ares and Python 3, then launch:

```sh
brew install --cask ares-emulator
brew install python@3.13
cd Temple-N64-Review
bash 'Launch Temple.command'
```

The launcher generates its own settings and save/screenshot paths. Moving the
folder updates those paths on the next launch while preserving custom controls.
Use `MR64_ARES` if ares is installed elsewhere. On another host or with another
emulator, load `Temple-Demo.z64` directly and configure **8 MiB RAM / Expansion
Pak** and controller port 1. The tested setup is ares v148 on macOS; other hosts
and emulators are not newly certified.

Enter opens the title menu. Arrows select, Space confirms and X goes back.
Choose Start Temple. The opening fall takes roughly nine seconds. During play,
arrows move/turn, Space jumps, Z punches, X kicks and Enter pauses. The packaged
Play Guide has the remaining mappings. Quit normally to flush Controller Pak
saves, and retain the review folder's `saves` directory.

ROM SHA-256:

```text
39f8850ce694bbb8094fab2d75f9a56679f7b4a470c040671fcdb679cd2784d1
```

The 5,259,264-byte ROM was built from
`76bfa23904601db0a60d41af9a3d0cddabd83ad0`. Packaging and handoff documentation
are subsequent changes; they do not change the ROM. The archive has its own
checksum, and `review-build.json` records hashes for the packaged files.

## Review and rebuild the source

```sh
gh repo clone chrissotraidis/montezumasreturn
cd montezumasreturn
git switch main
git pull --ff-only
```

| Build path | Instructions | Scope |
| --- | --- | --- |
| Native Apple port | [README macOS build](BUILD_AND_PLAY.md#apple-silicon-mac) | Original executable translated locally to native ARM64; full native Mac campaign baseline verified. |
| Portable N64 engine | [N64 demo guide](N64_DEMO.md) | Interactive Temple demo, original asset conversion and emulator setup. |

Both source build paths require the supported U.S. retail disc. Generated
original-derived translation, extracted game data, toolchains, screenshots and
game-bearing builds stay outside Git. The N64 demo build does not require the
private native reference traces or a full macOS translation/build.

To reproduce a review ZIP after building your own demo:

```sh
python3 scripts/n64/package_demo.py \
  build/n64/demo/my-temple-demo \
  build/n64/review/My-Temple-Review.zip
```

`--screenshots <probe-output-directory>` optionally adds the known title/menu/
HUD captures. Review archives stay in the ignored build directory and are
attached separately to the private GitHub release.

## Preserved earlier source checkpoint

The original checkout contained 33 uncommitted source/notes files from an older
physics and instrumentation experiment. They are all preserved on
[`codex/source-checkpoint-20261124`](https://github.com/chrissotraidis/montezumasreturn/tree/codex/source-checkpoint-20261124),
commit `45f0c3b`, with a per-file hash manifest. Review the
[checkpoint changes](https://github.com/chrissotraidis/montezumasreturn/compare/3bdf039...45f0c3b).

This is an unvalidated checkpoint based on the older `3bdf039` tree, not the
current demo implementation. Its older files were not applied over the newer
verified `main`. Inspect it in a separate checkout or worktree. The original
local checkout and index remain unchanged.

## Verification and limits

The demo's original gameplay source completed Temple with 26,526 matching
host/ROM states and 63 inspected scene-tour images. The frontend passed 179 host
tests, all ten menu screens, a real Pak write and two exact restores, clock
freezing, audio checks and 72 legacy HUD pixel cases. Final frontend probe pairs
have 42 byte-identical PNGs. The owner confirmed physical Enter/Pause; synthetic
pad tests are not a full manual keyboard/gamepad playthrough. See
[frontend evidence](evidence/N64_FRONTEND/RESULT.md) and the package's
Verification.md for the distinctions.

The portable packaging test covers archive/file hashes, executable launcher
metadata, first-launch configuration, movement between folders with spaces and
preservation of custom input settings. It does not certify a second physical
machine. Remaining work includes native rendering differences, brief gameplay
stalls, additional emulator and hardware checks, Bonus 8 collection and earned campaign-map bonus access.
