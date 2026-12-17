# PadMint

## Build with PadMint

Use an **Apple Silicon Mac** with about **15 GB free** and [check your U.S. V1.29W ISO](BUILD_AND_PLAY.md#required-disc). Install the [Apple prerequisites](BUILD_AND_PLAY.md#get-montezumas-return) for Mac or iOS, or the [N64 prerequisites](BUILD_AND_PLAY.md#build-the-n64-roms) for cartridges.

In the [PadMint builder](https://github.com/chrissotraidis/padmint/releases/latest), look for **Montezuma’s Return!**. If listed, select your platform, choose the ISO and build. The game release’s JSON file describes how to build your copy. You don’t need to open it yourself.

### If the game is missing from the catalog

From a new directory in Terminal, clone both repositories and copy the included entry into your local PadMint catalog. Choose a directory without spaces for N64 builds.

```sh
git clone https://github.com/chrissotraidis/montezumasreturn.git
git clone --depth 1 https://github.com/chrissotraidis/padmint.git
game="$PWD/montezumasreturn"
cd padmint
cp "$game/docs/padmint-catalog.json" catalog/montezumasreturn.json
```

In the same Terminal, set `target` to `n64`, `macos` or `ios` and replace the ISO path.

```sh
target=n64
disc="/path/to/your disc.iso"
/usr/bin/python3 -m padmint doctor montezumasreturn --repo "$game" --target "$target" &&
/usr/bin/python3 -m padmint build montezumasreturn --repo "$game" --revision "$(git -C "$game" rev-parse HEAD)" --target "$target" --disc "$disc"
```

PadMint prints the personal build path. The first N64 build installs the cross compiler and uses Homebrew LLVM for the symbol table. If you have a compatible libdragon SDK, set `N64_INST` to its installation directory.

## What the recipe does

[`padmint.json`](../padmint.json) declares one input, the player's own U.S.
V1.29W ISO, pinned by SHA-256 and read at build time. The N64 target uses [the cartridge builder](../scripts/n64/padmint_campaign.sh). Both Apple targets run
[`scripts/padmint-build.sh`](../scripts/padmint-build.sh), which checks the
disc, links it at `ref/`, and runs the normal build:

| Target | Output | What the player does next |
|---|---|---|
| `n64` | Private cartridge ZIP | Use the included play guide to choose the cartridge for your emulator. |
| `ios` | Unsigned IPA | Sign and install it, open the app, and choose the same ISO in Files. |
| `macos` | ZIP of `MontezumaReturn.app` | Move the app to Applications and open it; it asks for the ISO once. |

The first Apple build downloads Recomp Toolkit and Ghidra 11.1.2 and translates the
game, so it needs Xcode, Homebrew's `cmake ninja bison sevenzip openjdk@17
python@3.13`, a Rust toolchain installed through rustup, and about 15 GB. Built copies contain translated game code
and are never published.

## First-time player setup check

The December 3 follow-up tested a clean checkout at `fce353ee` with PadMint 0.6.14. PadMint's doctor accepted all three targets. On macOS it also passed with Apple's Python 3.9 first on the shell path and Homebrew Python 3.13 available for the build. The Apple setup guide uses the [official Rust installer](https://rustup.rs/).

All three stock PadMint player checks passed in separate clean game checkouts and empty PadMint homes. The N64 run reused an installed compiler. The elapsed times below include concurrent builds on the same Mac.

| Target | Build time | Personal package SHA-256 |
| --- | ---: | --- |
| Mac | 17 min 56 s | `6320f05582cad923d6ac2cf158267147c8b35f3756da9f963825f17971055d52` |
| iPhone and iPad | 16 min 29 s | `1dbd3f50786f2059abf3f9f6b46b616f00877efde282014da2decd088bbc3b34` |
| Nintendo 64 | 10 min 56 s | `25915760e1e1dca845e7cfd12cd15b0546373c758972bb2bbc9f63b434806a96` |

The Mac app passed strict recursive code-signature and arm64 checks. The unsigned IPA contains the arm64 iOS 17 executable and declares both iPhone and iPad support. In ares, the packaged campaign opened its title with 8 MiB. With 4 MiB, the standalone Temple cartridge displayed its Expansion Pak requirement.

- **N64 build from Terminal.** With an installed libdragon SDK and ares unavailable, a caller outside the checkout supplied relative ISO and output paths containing spaces. The builder produced both games for both Android emulators. All 26 ZIP manifest hashes passed. The four mounted game filesystems matched the earlier private release, and the four linked program images matched the earlier PadMint build using the same installed SDK. An unsupported ISO, an existing output ZIP and a missing LLVM resolver each stopped the build with a diagnostic.
- **Mac gameplay.** The newly packaged Mac app ran Temple from the verified ISO with a fresh private profile and recorded 925 live gameplay updates in 18 seconds. The earlier three-target rehearsal recorded 967 updates and zero audio starvation events.
- **iPhone Simulator.** A fresh iPhone 17 Pro Simulator (iOS 26.5) imported a user-supplied ISO through the launcher's Verify & Import action. All 154 files matched the audited disc manifest. An XCTest touch sequence created a player, chose Temple and entered NGCAVE. The game recorded 3,590 live Temple updates. Screenshots and the imported disc stayed in private storage.
- **Source distribution.** The extracted source passed 245 core tests and 12 script tests in the Python environment created by the N64 setup. The audit examined 6,875 distinct path and blob entries across 1,728 commits reachable from 338 remote branch and tag refs at the time of review. It reported zero issues. GitHub release attachments were reviewed separately. The old Temple ROM prerelease has since been archived privately and removed from GitHub.

## December 3 private release rehearsal

PadMint **0.6.14** (`2462aee`) ran its stock player check on Apple Silicon using Apple Python 3.9.6, the U.S. retail ISO and a private catalog entry. Each target started with its own clean game clone at `d2bdec3d` and empty PadMint home. Xcode and Homebrew prerequisites were installed. The README revision changes documentation, illustrations and the candidate catalog entry.

| Target | Personal output | Elapsed | Package checks |
| --- | --- | ---: | --- |
| macOS | ZIP containing MontezumaReturn.app | 13 min 35 s | Extracted arm64 app passed strict recursive code-signature verification |
| iPhone and iPad | Unsigned IPA | 13 min 26 s | PadMint validated the executable and scene startup metadata. The extracted arm64 bundle declares iOS 17 and both device families |
| N64 | ZIP with Temple and Full Campaign for ParaLLEl and FZ | 29 min 35 s | Built the MIPS compiler, libdragon and Tiny3D from source. All 26 manifest hashes passed. Both ParaLLEl cartridges booted to the paused title in ares with 8 MiB and SDL audio |

The fresh N64 SDK produced different whole-cartridge hashes from the earlier private release. All four cartridges had the expected US header and mounted game filesystems that matched the earlier cartridges byte for byte. The new personal ZIP has SHA-256 `174b452dea3aa17492d1f548b6917f641a2d3dd82ee277c0aafaccbd997bd9c4`.

On stock Mupen64Plus FZ 3.0.335 (Software-Renderer, virtual Android 15), both FZ files from the PadMint ZIP opened the title and Controls, entered Temple and saved in NGCAVE. After a full process exit, Temple restored its 12,816-byte note with CRC `ae04a232` (PIDs 3165 → 6088). Campaign restored its 12,833-byte note with CRC `0df17603` (7163 → 8341). Both resumed live play. The Temple cold check succeeded after a retry on the disposable emulator, which had only 74 MiB of free guest storage on the first attempt. Physical Android phones, Kishi and N64 consoles still await testing.

## Private build history

| Part | State |
| --- | --- |
| Apple targets (`ios`, `macos`) | Recipe in [`padmint.json`](../padmint.json). **`player-check.sh` passed again on December 2, 2026** from PadMint `aeb6c41` (private copy with the catalog entry below), Apple's Python 3.9.6, an empty PadMint folder and a fresh clone: `ios` on `97fd70a` (7 min 48 s, `personal.ipa`), `macos` on `a49b6b3` (6 min 43 s, `personal.zip`). The two revisions differ only in N64 and documentation files. The personal builds were moved to the Trash afterwards. |
| N64 cartridges | The experimental `n64` target builds the standalone Temple and full campaign for RetroArch and stock FZ. It returns their private ZIP, per-game options and touch layout. PadMint's player check passed in 219.83 seconds. Builder support merged in [PadMint PR #305](https://github.com/chrissotraidis/padmint/pull/305). |
| Catalog | Not listed; the entry below is ready. Publishing needs the owner's go-ahead. |

For build instructions and emulator settings, see [Build and play](BUILD_AND_PLAY.md).

On 15 November 2026, PadMint's `scripts/player-check.sh` passed for both
targets with this repository's checkout at `6dc6c99`, using Apple's Python
3.9.6 and an empty PadMint folder. It ran from a private copy of PadMint that
held the catalog entry below; the real catalog does not list the game. The iOS
check made a personal IPA in 400 seconds and the Mac check a ZIP in 379
seconds, on an Apple M3 Max with this Mac's existing Rust and Homebrew caches.
PadMint's catalog audit found no difference between the entry and the recipe.

## N64 player check on macOS

PadMint's `scripts/player-check.sh montezumasreturn n64 ISO CHECKOUT` ran on
the game recipe at `a474649` with Apple's Python 3.9.6, a fresh game clone,
an empty PadMint home, a private catalog entry and the existing N64 compiler.
It rebuilt Tiny3D and produced the four cartridges in a personal ZIP.

| Cartridge | SHA-256 |
| --- | --- |
| Full campaign, ParaLLEl | `aa105a4e532dff8adc822208bd93005288abf5b37d3a7dcac881b3fc47ad31be` |
| Temple, ParaLLEl | `db50158509408d1d684f66cc79222e5959c922b1ab6f71e9873814718b807259` |
| Campaign-FZ | `61e9ebaee5fb03d261d84c5388544590d88ed9218f4e0ccda448b3dff9d7b7a9` |
| Temple-FZ | `c6bb98be220cb68d6d875dffa12ef8903005704e04e17e7773dd4b43b2b2d2e7` |

Both FZ cartridges match the private `fdfafa2` download byte for byte.
The ParaLLEl cartridge hashes differ. For the campaign, the clean build and
the local build that reproduced the download have identical stripped ELF
and DragonFS files and different embedded debug symbol tables.

### December 3 main-menu build

The private N64 player check at merged game revision `490ce08d` passed in
209.44 s on macOS using Apple Python 3.9.6, a fresh game clone, an empty
PadMint home and the installed compiler. Its ZIP passed all 26 manifest
hashes. Both ParaLLEl cartridges matched the `137475f5` download byte for
byte. Both FZ cartridges had matching loadable ELF bytes and mounted
DragonFS images. All four included the US region code and the region-free
flashcart flag. [Download and FZ menu checks](evidence/BETA/temple-fz/RESULT.md#main-menu-and-android-release-at-137475f5)

## Catalog entry to add when publishing

The [prepared catalog JSON](padmint-catalog.json) declares the three targets, the disc input, prerequisites and the instructions PadMint shows after each build.

## Before public release

The November 24 Temple ROM prerelease was removed. Its release metadata, review ZIP and checksum were archived privately. Both downloads matched GitHub’s SHA-256 digests, and every ZIP member passed its integrity check. The historical source tag remains.

1. Label the N64 beta as emulator-tested only until a [physical console test](BUILD_AND_PLAY.md#physical-n64-playtest) is recorded. Keep physical iOS and Simulator evidence separate.
2. Before tagging, copy the [prepared catalog entry](padmint-catalog.json) to `catalog/montezumasreturn.json` locally if it is absent. Run the following from PadMint’s current `main` on an Apple Silicon Mac. Set `ISO` to the absolute path of the retail disc image and `GAME_CHECKOUT` to the clean checkout at the exact game commit to tag. The script uses Apple’s Python and an empty PadMint folder for each check. Fix any failure before tagging.

   ```sh
   (for target in macos ios n64; do
     scripts/player-check.sh montezumasreturn "$target" "$ISO" "$GAME_CHECKOUT" || exit 1
   done)
   ```

3. Immediately before publication, repeat the source audit against the release commit and inspect any newly added GitHub attachments. Use `python3 scripts/audit_source_snapshot.py --history HEAD --retail-manifest local/retail-us/.manifest.json` from a checkout with the private manifest.
4. When the owner approves public access, publish the audited source and make the source-only beta the latest regular GitHub release. PadMint follows `/releases/latest`. Its two release assets are `montezumasreturn-padmint.json` (the tagged commit’s exact `padmint.json`) and `SHA256SUMS`, which lists that filename and its SHA-256. A GitHub draft is for private staging.
5. Add [the prepared game entry](padmint-catalog.json) to the PadMint catalog, run `python3 scripts/audit-catalog.py --game montezumasreturn`, and ship the catalog in a PadMint release.
6. After publication and catalog availability, repeat all three checks from PadMint’s current `main` with `scripts/player-check.sh montezumasreturn TARGET "$ISO"`, omitting the checkout argument. Confirm that public discovery, download and local compilation pass for each target before announcing the release.
