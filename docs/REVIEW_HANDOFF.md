# Review on another machine

**Gopher64-tested Temple update.** The private ZIP in `build/n64/review/temple-indexed-gopher-20261129/` contains the updated renderer, both ROM byte orders, portable launcher and captured previews. Its SHA-256 is `4915d33bca27c0bea5fe7a9509675763c8846d434b8e64922e66e61399c33199`. Open the extracted `Temple-N64-Review/Temple-Demo.n64` in Gopher64 with 8 MiB. It earned the 20,200-point result, passed a production cold Pak restore and averaged 31.26 fps with a 26.11 fps boss interval. The current fully checked ares package is listed below. [Room-index verification](evidence/N5/temple-palette-scale/RESULT.md#drawing-objects-in-room-order)

**Current ares and Gopher64 Temple review.** Open `build/n64/review/temple-prewarmed-20261129/Temple-N64-Review/Launch Temple.command` or extract the ZIP in the same parent folder. Its SHA-256 is `be6c4464f23b7ae780fa476d3ed0611182e298abdb79cc9ec4c3fda04ac3b69b`. Two builds reproduced the cartridge. On ares the complete replay averaged 31.03 fps and the slowest thousand inputs averaged 24.22. The production Pak cold-restored in Gopher64. [Timing and gameplay evidence](evidence/N5/temple-palette-scale/RESULT.md#reusing-validated-room-vertices)

**Previous fenced Temple cartridge.** The private bundle is in `build/n64/review/temple-fenced-20261128/`. Its ZIP SHA-256 is `fd1c47ccab5603b1a68594f18f2396ca70500001490e9ead386e29fe68cc23db`. Two independent builds matched in both byte orders. The exact production cartridge passed a cold title-menu save restore in Gopher64 v1.2.2. It preserves held movement through menu transitions and waits for a fresh jump or kick press after a menu confirmation. The ordinary-control test reached SEEYA after 27,246 inputs, displayed the 20,200-point result and restarted through Play Again. Sustained 30 fps and physical-console play remain open. [Temple interface evidence](evidence/N64_DEMO/temple-interface/RESULT.md)

**ParaLLEl-N64 Temple.** The separate compatibility package is in `build/n64/review/temple-parallel-20261129/Temple-ParaLLEl.zip`. Open Launch Temple in RetroArch.command on macOS. The stock RetroArch app reached the cave and restored its Pak in a second process using the included configuration. The kit contains both byte orders, controller instructions, window captures and four gameplay image/audio pairs. On this core the compatibility build renders the cave, completes Temple and cold-loads the production Pak note. [Compatibility evidence](evidence/N64_DEMO/parallel-temple/RESULT.md)

The Temple demo frontend is delivered on `main` in [PR #106](https://github.com/chrissotraidis/montezumasreturn/pull/106).
It includes the retail-art title, controller-driven menus, matching HUD,
controls pages, safe confirmations, Pak feedback and retained scene history.
This standalone cartridge contains Temple. The assembled campaign preview below includes all nine stages and nine bonuses.
The original-engine macOS build path remains in the same repository.

## Play the current candidate

From the main checkout open `build/n64/review/temple-prewarmed-20261129/Temple-N64-Review/Temple-Demo.n64` in an 8 MiB N64 emulator. The adjacent ZIP packages that same cartridge, its big-endian counterpart and the launcher. The little-endian ROM SHA-256 is `22dfd4eab15e0441b402d93c5f9c4d29764c447851105773287c5ecb5eb25393`. The extracted folder includes real cartridge previews, including `previews/controls.png`.

## Play the assembled campaign preview

Gopher64 v1.2.2 completed all nine default stages in one 8 MiB New Game session. All 1,490 sampled states matched across 369,027 ordinary inputs. The cartridge played all 1,530 ending pictures, restored the earned Halls results and returned to the ninth map slot. [Uninterrupted campaign](evidence/N5/live-campaign-chain/RESULT.md#new-game-through-the-ending-in-gopher64)

Open `build/n64/review/campaign-finale-20261129/Campaign-Entry.n64` with 8 MiB and a fresh Controller Pak. The adjacent guide covers the earned map, stage saves and bonus entry. The Halls exit plays the complete stereo ending and restores the results and map. The ares playback and earned-exit checks reported zero cache-coherence warnings. Two builds reproduced this nine-default, nine-bonus preview in both byte orders. Saving now retains map progress and earned bonus access. The exact production image saved and cold-loaded through the assembled title selector in Gopher64. The earlier two-stage preview is still in `build/n64/review/campaign-temple-cat-20261128/`. [Earned ending and production checks](evidence/N5/ending/RESULT.md#coherent-ending-playback-from-the-earned-halls-exit) · [Late-stage transfers](evidence/N5/rat-halls-transfer/RESULT.md)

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
| Native Apple port | [README macOS build](../README.md#apple-silicon-mac) | Original executable translated locally to native ARM64; full native Mac campaign baseline verified. |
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
