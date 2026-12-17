# Standalone Temple in stock M64Plus FZ, with the Harkinian Pad FZ skin

December 1, 2026. Source: `codex/n64-temple-fz` (from `371ec24`).

## Builds

| File | SHA-256 | How |
| --- | --- | --- |
| `Temple-FZ.z64` | `69fd6b2d2d57bc5bec575e7a1af00ada863ac72ed55ac7baf48d36a97d333f26` | `bash scripts/n64/fz_temple.sh temple-fz-01 build/n64/demo/temple-release-03` (the release Temple data, `rdp-compat`, FZ SDK and signed IPL3 trampoline from `fz_campaign.sh`) |
| `Harkinian Pad FZ Skin.zip` | `f286d73c085e1d3229f52889eb15975b80492b81ad7ba6a3a3d60476a28ef31c` | `scripts/n64/overlay/harkinian_fz_skin.py` with `local/n64/venv` Python 3.13; other Pillow builds write different PNG bytes with identical pixels |
| `Montezuma-N64-Temple-FZ-02.zip` | `44aa0be7e9e9d03e1d1cb379740e21d74261c1d95765ea5a3dc9b3237036da9f` | `local/n64/venv/bin/python3 scripts/n64/package_fz_temple.py build/n64/demo/temple-fz-01 OUT.zip` |

The cartridge holds all 213 Temple files (`check_campaign_files.py`). Its first
4 KiB is the same trampoline header as FZ campaign candidate 15.

## Stock FZ 3.0.335, virtual Android 15 (`MR64Private35`)

Game profile: Software-Renderer-Cached (copy of Software-Renderer, cached
interpreter, threaded mode off). Lines are the cartridge's own log.

| Step | Result |
| --- | --- |
| Add with Refresh ROMs > Select File | Listed as Temple-FZ-01 |
| Start | Title art at 31 fps, `menu screen=1` |
| Start → Start Temple (A) | `menu new_game`, CANNY → FUNNEL → NGCAVE |
| FZ default touch stick, held up | z 176.51 → 169.05 |
| Start → Pause, L | `pak saved slot=A generation=1 bytes=12816 pages=51 crc=8c4600b0`, "Saved to Controller Pak" |
| Back → Exit → OK | EmulationProcess ended |
| Fresh **Start** → stick down → Load Game | `pak loaded slot=A generation=1 bytes=12816 crc=8c4600b0`, NGCAVE at saved stage time 23.97 s; play resumed at 26–28 fps |

FZ's D-pad drawn by the WiiU skin did not register a 200 ms touch in the
title menu; the stick moves the menu selection.

## Harkinian Pad FZ skin

Settings > Touchscreen > Import Touchscreen Graphics accepted the ZIP (all
60 entries are on FZ's allowed list). Button style Custom, opacity 100%,
built-in layout:

| Step | Result |
| --- | --- |
| Title | Blue-knob stick, green B, blue A, amber C diamond, red Start, Z/L/R pills drawn |
| Start, stick down, A | `menu screen=1 selection=1`, then `pak loaded … crc=8c4600b0` |
| Stick held up, then C-left held | x −18.43 → −22.49, z 168.44 → 173.21 |
| Start, then L | `pak saved slot=B generation=2 … crc=c0879dd3` |

Not tested: physical phones, FZ's default GlideN64 or Glide64 profiles with
this cartridge, and real N64 hardware. Screenshots are private, in
`build/n64/demo/temple-fz-01/screenshots`.

## Built-in FZ profiles crash this cartridge

After the owner reported that `Temple-FZ.z64` failed on his Android phone
(symptom and settings not yet known), the same cartridge was started on the
virtual device with FZ's built-in **GlideN64-Fast** profile (dynamic
recompiler, `rsp-hle`). The core printed the ROM header, selected
GLideN64 and rsp-hle, and about 0.9 s later the emulation process died with
`SIGSEGV` (null pointer) inside `libmupen64plus-core.so`, with
`0x807f7ec0` in x2/x3/x21: the dynamic recompiler working on the FZ loader
just below its `0x807F8000` link address. FZ returned to the game list.

Every built-in FZ emulation profile sets `r4300Emulator=2` (dynamic
recompiler), including Software-Renderer and Parallel, so none of them can
boot this cartridge. FZ has no per-game automatic profile beyond a hard-coded
list of retail titles. Only a user-made copy with **Cached interpreter**
works. Even with a working recompiler, the GlideN64/Glide64 profiles use the
HLE RSP, which cannot run libdragon's microcode, so a no-setup FZ build would
need both a recompiler-safe boot path and the Software-Renderer or Parallel
profile.

## Fix: both FZ cartridges now run on FZ's built-in Software-Renderer

December 2, 2026. Cause, found with `scripts/n64/fz/observer` on the stock
FZ core and a logging build of the same core source (FZ `f3c381b`): FZ's
arm64 dynamic recompiler crashes (`set_jump_target` on a null branch site in
`new_recompile_block`) whenever it compiles a block holding a MIPS
branch-and-link instruction (`bal`, `bgezal`, `bltzal`). The cartridges
hit three:

1. The IPL3 loader called the program decompressor, which it copies onto
   its own stack (`0x807F7D60`) and runs there. Fixed by storing the
   program uncompressed: `N64_ROM_ELFCOMPRESS=0` in `fz_temple.sh` and
   `fz_campaign.sh` (ROM grows 229 KiB).
2. libdragon's LZ4 asset decompressor (`lz4_dec_fast.S`) uses `bgezal`.
3. Its Shrinkler and aPLib decompressors use `bal`/`bgezal`.

`libdragon-fz.patch` now rewrites (2) and (3) as ordinary `jal` calls with
the same behavior; the linked programs contain no branch-and-link
instruction. The FZ SDK stamp now includes the patch hash, so a changed
patch rebuilds the SDK. The game source is unchanged.

| Build | SHA-256 |
| --- | --- |
| `Temple-FZ.z64` (labels `temple-fz-07`, rebuilt identically as `temple-fz-08` on the clean SDK) | `335d2fbfd9dcdc35abb4a8866f7b91d95fee2d810508657885b7cfd3568a2411` |
| `Campaign-FZ.z64` candidate 16 (`fz-release-16`, staged `release-03`) | `18fc7411283766c6f9b307f9543a4170461718828e067ec03df51bf697bce041` |
| `Montezuma-N64-Temple-FZ-03.zip` | `c7219d6f5a4cb068ff34ccac34afbc9842c20454fecd011efd392cfe8c1f337e` |

Stock FZ 3.0.335, virtual Android 15, built-in **Software-Renderer**
profile unedited (core log: `Starting R4300 emulator: Dynamic Recompiler`,
`emulation profile found: Software-Renderer`):

| Cartridge | Path | Result |
| --- | --- | --- |
| Temple-FZ | Start → Start Temple → slide → NGCAVE → stick + C-left → Pause → L → FZ Exit → cold Start → Load Game | Pass. x −16.36 → −21.84; `pak saved slot=A … crc=3bfa804e`; emulation process ended; `pak loaded … crc=3bfa804e` at stage 13.04 s; 20–31 fps |
| Campaign-FZ 16 | Start → Start Temple → NGCAVE → stick → Pause → L → FZ Exit → cold Start → Load Game → The Temple | Pass. `pak saved slot=A … bytes=12833 crc=4ea260ce`; `pak loaded … crc=4ea260ce` at stage 15.28 s |
| Temple-FZ in desktop ares | Boot to title | Title and music at 31 fps |

The cached-interpreter Software-Renderer copy still works (cached
interpreter does not use the recompiler). The GlideN64, Glide64, Gln64 and
Rice profiles still cannot run the game: their HLE RSP only executes
Nintendo's retail microcode, not libdragon's.

Rendering note: the frame just after a load, and moments on the slide, show
large black or dark regions in this camera position with both CPU modes; it
matched the cached-interpreter reference and is not new. A synchronous-frame
experiment (`rdpq_detach_wait` every frame) did not change it and was
dropped.


## On-screen hint for FZ profiles that cannot draw the game

December 2, 2026. Source: `n64/engine/fz_profile_hint.h` (FZ builds only;
included through `render_queue.h` and called after `display_init` in
`tests/n4_temple.c`, which both cartridges use). On GlideN64-Fast the game ran
normally (its RSP work goes through FZ's LLE fallback, 31 fps on the title)
but nothing reached the screen, because GLideN64 draws on the host GPU and does
not copy this game's RDP output. At startup the FZ build fills a 16 × 4 surface
through the RDP and reads it back from RDRAM; if the fill never arrives (or the
RSP does not answer within 500 ms) it draws a setup message with the CPU and
waits there.

| Build | SHA-256 |
| --- | --- |
| `Temple-FZ.z64` (`hint2-temple-fz`) | `1d6910f07d2d95858eb0745cc51f522c96642368f5f67cf81fc64d0156f650fe` |
| `Campaign-FZ.z64` (`hint-camp-fz`) | `02eac1c620e9e4f70fc9501691febe0e2cf0954c4fb48ec8e99a9385f70d29d1` |

Stock FZ 3.0.335, virtual Android 15:

| Cartridge | Profile | Result |
| --- | --- | --- |
| Temple-FZ | GlideN64-Fast | Setup message: "This emulator profile cannot run this game" and the three steps to choose Software-Renderer |
| Campaign-FZ | GlideN64-Fast | Same message |
| Temple-FZ | Software-Renderer (built-in) | Title, Start Temple, NGCAVE, `pak saved slot=A generation=3 … crc=dc6e6a2f`, FZ Exit, cold Start, `pak loaded … crc=dc6e6a2f` |
| Campaign-FZ | Software-Renderer (built-in) | NGCAVE, `pak saved slot=A generation=3 bytes=12833 crc=5a72d049`, FZ Exit, cold Start, `pak loaded … crc=5a72d049` |

The standard builds are unchanged: `demo.sh` still gives `Temple-Demo.z64`
`6888611b…e382` and `campaign_assets.sh` `Campaign-Entry.n64` `68b872e3…0b94`.

## Catch-up tick builds (00e72e2) on stock FZ

December 2, 2026. Stock FZ 3.0.335, virtual Android 15. The cartridges are
from `~/Downloads/Montezuma N64 - Android (00e72e2)/FZ`:
`Temple-FZ.z64` `fa011ceb…f2aa` and `Campaign-FZ.z64` `163d3857…a313`
(file MD5 `59d59550…882e`).

| Cartridge | Profile | Path | Result |
| --- | --- | --- | --- |
| Temple-FZ | Software-Renderer (built-in) | Start → Start Temple → NGCAVE → stick → Pause → L → FZ Exit → cold Start → Load Game | Pass. Dynamic recompiler; `pak saved slot=B generation=4 … crc=d32fd907` at stage 19.70 s; new emulation process; `pak loaded … crc=d32fd907`, same position; 25–31 fps |
| Campaign-FZ | GlideN64-Very-Accurate (FZ's global default here) | Start | Setup message shown (`MR64 BEGIN`, then the profile message). The old cd9fb0f campaign shows the same message on this profile |
| Campaign-FZ | Software-Renderer (built-in) | Start → Start Temple → NGCAVE → Pause → L → FZ Exit → cold Start → Load Game → The Temple | Pass. `pak saved slot=A generation=1 bytes=12833 … crc=1829e6d7` at 12.45 s; `pak loaded … crc=1829e6d7`; 25.6 fps |

Test-setup pitfalls, not cartridge faults:

- Replacing a ROM that FZ already lists, in place with `adb push`, let the media
  index record a half-written 30.53 MB file. That copy failed with
  `MR64 DONE fail load`.
- With about 5 MB free on the virtual device, FZ cached a corrupt copy. Its
  game ID became `978732ED…` instead of the file's MD5, and the cartridge
  never reached `MR64 BEGIN`.
- Freeing space and adding the file under a new name (Campaign-FZ-18) gave the
  correct ID `59D59550…`. The same file also boots on FZ's stock core through
  `fzobs`.

Two old diagnostic ROM copies were moved off the device to
`build/n64/fz-stock/device-backup-20261202/`. The library on the virtual
device now lists only the Campaign-FZ-16/17/18 test entries.

## 18fa8ba download on stock FZ

December 2, 2026. Stock FZ 3.0.335, virtual Android 15, built-in
Software-Renderer. Cartridges from `~/Downloads/Montezuma N64 - Android (18fa8ba)/FZ`.
These builds add half-rate room lighting and the unchanged-body pose skip.

| Cartridge | SHA-256 | Path | Result |
| --- | --- | --- | --- |
| Temple-FZ-05 | `e532b65a…0140` | Start Temple → NGCAVE → Pause → L → FZ Exit → cold Start → Load Game | Pass. FZ game ID equals the file MD5; `pak saved slot=A … crc=8ebb6c8a` at 16.83 s; `pak loaded … crc=8ebb6c8a` at the saved position |
| Campaign-FZ-19 | `db6577ca…c526` | Same, then Load Game → The Temple | Pass. ID equals the file MD5; `pak saved slot=A … bytes=12833 crc=2499c498` at 11.65 s; new emulation process; `pak loaded … crc=2499c498` |

Before pushing, two earlier test copies on the device were checked against
the 00e72e2 download by MD5 and removed. That left about 95 MB free, enough for
FZ's internal copy of the 62 MB campaign.

## 58e2d8e download on stock FZ

December 2, 2026. Stock FZ 3.0.335, virtual Android 15, built-in
Software-Renderer. Cartridges from `~/Downloads/Montezuma N64 - Android (58e2d8e)/FZ`,
pushed under new names and added with Refresh ROMs > Select File. The MD5s on the
device matched the download. These builds add the cheaper drawn limb animation
(`animations_fast_draw`).

| Cartridge | SHA-256 | Path | Result |
| --- | --- | --- | --- |
| Temple-FZ-06 | `20abf66c…d930` | Start → Start Temple → NGCAVE → stick → Pause → L → FZ Exit → cold Start → Load Game | Pass. Title and NGCAVE at 31 fps. `pak saved slot=A generation=1 bytes=12816 … crc=05b290ad` at 19.52 s. After exit the emulation process was gone. A new process logged `pak loaded … crc=05b290ad` at the same stage time and position |
| Campaign-FZ-20 | `674aab0a…e274` | Same, then Load Game → The Temple | Pass. `pak saved slot=A generation=1 bytes=12833 … crc=b7d51706` at 13.49 s; new emulation process; `pak loaded … crc=b7d51706` and play resumed at the saved position |

To make room, two old campaign test copies (Campaign-FZ-13 and -15) were
copied to `build/n64/fz-stock/device-backup-20261202b/` and checked by SHA-256
before being removed from the device.

## Cat Caves cold load on December 2

Stock M64Plus FZ 3.0.335 on the MR64Private35 virtual Android 15 device
used its built-in Software-Renderer with Campaign-FZ-20, SHA-256
`674aab0a523efb1d31be77bb089db2709b938518faeeca8aa2d077b5faafe274`.
The private Android test used a disposable emulator disk overlay and the
earned Cat Caves Pak from the Cat-to-Lair transfer check for port one.

| Action | Observed |
| --- | --- |
| Start → Load Game → Cat Caves | PID 3593 entered rec, loaded slot A generation 1, 13,000 bytes, CRC ecae7dab, and played NEWJAG |
| Touch stick → pause → L | Slot B generation 2, 13,017 bytes, 51 pages, CRC **b56c919f**, stage time 702.643677 |
| FZ Exit → OK → fresh Start | PID 3593 disappeared. The new emulation process was PID 4419 |
| Load Game → Cat Caves | Slot B generation 2, 13,017 bytes, CRC **b56c919f**. NEWJAG became resident, stage time advanced to 707.105225 with two hats and play resumed |

This run covers the installed Campaign-FZ-20 cartridge. The latest
reproducible build has separate release evidence.

## December 3 private Android package

The README commands rebuilt the Android player package at `b17ed304`
on macOS. The new private download is `Montezuma N64 - Android (b17ed304)`.
All 26 entries in its SHA-256 manifest verified after extraction. The ZIP
SHA-256 is `6c3841f8208033c09e234ac1c0a41a365cf3402d7f7fc8f045d261b4f597c09c`.

| File | SHA-256 |
| --- | --- |
| FZ/Campaign-FZ.z64 | `b2a8683027cb84fe3546e407019811451d9f635aa7e51e3115d7684983c17363` |
| FZ/Temple-FZ.z64 | `3adea2116d1cb235d8acc2efefe8810e50fafad267bfd3c7f7efa912fd32adfa` |
| Full-Campaign-ParaLLEl.n64 | `69db3b823f7b1d3cd4b61ddb5e7d81d3d629aa2ee0e22875defb128549f3d620` |
| Temple-Demo-ParaLLEl.n64 | `d5c3dbad720d9e4d5e67a96529f6d7a607cd2dcbdaab8a2d970a40a406fd7c01` |

Compared with the clean PadMint player build at `a474649`, all four
DragonFS images matched byte for byte. In each player executable,
extracting the loadable sections with `mips64-elf-objcopy -O binary`
found one changed byte. It is the source-line number passed to the
scene-history allocation assertion in `retain_menu_scene`, from 287 to
288. The optional RBOSS limb experiment is absent from the player builds.

Stock M64Plus FZ 3.0.335 on the MR64Private35 virtual Android 15
device used the built-in Software-Renderer profile for each new ROM.
Each test started a new game, reached NGCAVE, moved with touch controls,
paused and saved with L. FZ Exit ended the emulation process. A new Start
and Load Game reopened the same note and unpaused play. The campaign used
the Temple entry on the stage save menu.

| Cartridge | Save PID | Cold PID | Slot / generation | Note bytes | Stage seconds at save and load | Matching CRC |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| Temple-FZ | 3806 | 4836 | A / 1 | 12,816 | 10.751946 | `4139bf09` |
| Campaign-FZ | 7855 | 8568 | A / 1 | 12,833 | 10.159955 | `b8caf004` |


## Main menu and Android release at `137475f5`

The title menu now keeps the selection, Pak notice and button prompts in fixed positions. The default Temple action reads **Play Temple**. The full game reads **Start Campaign** and includes **Players**. A named profile still appears in the heading. Fresh virtual Android 15 runs on stock FZ 3.0.335 with its built-in Software-Renderer opened Controls from each title and returned to the selected Controls row with B. The standalone empty-Pak notice appeared below Load Game. Both primary actions entered playable Temple.

The old standalone screen displayed “Temple Demo”. Independently, FZ interpreted the neutral country byte as “(Demo)” for both games. The four Android player files now carry US country byte `0x45` and flashcart configuration `0x0e`. FZ created “Montezuma Temple (U)” and “Montezuma Campaign (U)” game data. A separate standard Temple build retained country byte zero and configuration `0x0e` for native console TV selection.

| Cartridge and save | Warm PID | Cold PID | Generation | Note bytes | Matching save/load CRC |
| --- | ---: | ---: | ---: | ---: | --- |
| Temple-FZ, NGCAVE | 9612 | 10635 | 1 | 12,816 | `4c845bb9` |
| Campaign-FZ, NGCAVE | 11879 | 13127 | 1 | 12,833 | `4a1531fa` |
| Campaign-FZ, Cat Caves NEWJAG | 14246 | 15409 | 2 | 13,017 | `6fd51302` |

Each warm process exited before the cold launch. In Cat Caves the emulator restored a private generation-1 note, played NEWJAG, wrote a new generation and reloaded it after exit. The disposable device’s NGCAVE Pak was restored after the Cat check.

The four README builds from `137475f5` were packaged into `~/Downloads/Montezuma N64 - Android (137475f5)/`. All 26 extracted manifest entries passed SHA-256 verification. ZIP SHA-256 `547d2abadf0f7afd5f78d48da99bf80f690b20e60c0dd0be138434552448631b`.

| File | SHA-256 |
| --- | --- |
| FZ/Campaign-FZ.z64 | `af91e9b240c64865a5818478118a949cff8d8eed4ec417621d2bb3abcc9956ab` |
| FZ/Temple-FZ.z64 | `82cd181c1b5e0e3d1dfed8caf5fff775872dec802f581c634bb4d07c048ea4ad` |
| Full-Campaign-ParaLLEl.n64 | `12ad12da96d0be69ebdb843e31ddff5771cef5803c8e1c99560de733899e7803` |
| Temple-Demo-ParaLLEl.n64 | `28cd4ee51e08261e75cf8dd678f5e694f3c8eea4452c8924132415c327d23fc1` |

## Pixel vertex colors

December 18, 2026. Physical Pixel 9 Pro XL, Android 17, M64Plus FZ Pro
3.0.332 (beta). The original campaign (`831802c6…9bbf9`) accepted input
and ran at about 31 fps while dark wedges, missing faces and green streaks
obscured the opening and NGCAVE. Disabling threading, switching to CXD4,
setting compatibility to Slow and selecting the cached interpreter did not
clear the corruption. The same ROM drew the room correctly on the Mac.

A private diagnostic build recorded 16 shaded, textured RDP triangle
commands in the second gameplay draw. The Pixel and the Mac ParaLLEl N64
core with CXD4 and Angrylion agreed on every edge, texture and depth word.
All 16 commands disagreed on RGBA. Bad alpha can discard otherwise solid
pixels because the game uses alpha testing for texture cutouts.

The FZ SDK now patches its private Tiny3D copy. One aligned SUV with element
zero writes the pair of colors. A word copy moves the second color into the
second vertex before UV writes reuse the temporary word. This avoids the
SUV with element 4. All 704 sampled command words then matched the original
Mac reference. The ordinary SDK and the source disc are unchanged.

| Clean player build | SHA-256 | Checks |
| --- | --- | --- |
| Campaign-FZ | `0e021e32f7a75cebf4d224e797e987c55db5f70967838456b00f8d6fd8f57aaf` | 2,736 files verified, warm build identical, 43 sampled desktop frames identical through the cave |
| Temple-FZ | `36f9c59946f291d3324d5344404ad5be12de53473281c55f705831ed51b27d54` | Built using the same staged Temple assets, 229 files verified. No phone playtest of this standalone file. |

The campaign on the Pixel matched the build hash. Logs showed the built-in
Software-Renderer, ParaLLEl RSP and dynamic recompiler. Touch events sent
over USB started the campaign, walked, jumped, turned, paused and resumed.
The descent and cave looked intact in the screen recording. Six unpaused
game log samples ranged from 28.94 to 31.33 fps. These measure game timing,
not panel refresh or scanout. No complete phone run or save migration was tested.

For the image check, take the cave frame after landing, before stick input.
Use `n64/tools/check_campaign_opening_images.py` with title, cave and pause
captures from each build. The two Pixel viewport boxes were `463 0 1781 1008`.
Against the corrected diagnostic capture, the old cave differed by
49.33 / 38.61 / 34.79 mean absolute RGB levels, while its HUD stayed within
three. The corrected player build differed by 8.77 / 7.82 / 7.39. The
24-level scenery threshold allows for different enemy and moving stone
positions. Reserve `--hud-only` for historical captures during the fall.
