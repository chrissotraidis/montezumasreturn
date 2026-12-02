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
