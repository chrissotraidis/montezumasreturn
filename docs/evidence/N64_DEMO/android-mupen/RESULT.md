# Android M64Plus FZ campaign startup

A player reported an immediate exit on their Android device. On a private
arm64 Android 15 virtual device, the published FZ 3.0.335-beta Java header
reader and native core both accepted the previously handed-off full campaign.
The original phone, app build and rendering profile have not been observed.

## Import results

| Cartridge | Size in bytes | Native core MD5 after normalizing byte order |
| --- | ---: | --- |
| Earlier full campaign in Downloads, little-endian | 62,259,200 | 3E698E48F50DB87A90FCE7E1D7477034 |
| Campaign built from 7409724, little- or big-endian | 62,259,200 | 5F5AF4AE7091FABACF6254495FDC256E |
| Temple built from 7409724, little-endian | 5,292,032 | C444FB07711E1C155C849A2A609B37DE |

For each file, the unmodified Java file constructor ran under Android ART and
returned a valid header, the expected cartridge name and entry PC 80000400.
The native arm64 core completed ROM open, header read, settings read and
close with its bundled game database. It left expansion memory enabled.
Both current campaign byte orders yielded the same normalized MD5. The older
handoff's file SHA-256 was
`b38503bd3a386b09c45a2667bfb49d04c6f0bf118a6b3db35544120de7e1eda4`.
These checks cover local file parsing and core import. Rendering, first input,
the phone's file picker, touch and Kishi mapping still require a gameplay test.

The comparison used the author's fz-master revision f3c381b, the Android 34
Java API, NDK 26.1.10909125 and the API 35 AOSP arm64 system image. The
private captures and build live under `build/landing/android` in the
native-landings worktree. The separate AE frontend file-intent attempt returned to its gallery after a file-provider error.
The AE frontend is version 3.0.246-beta and uses its own bundled core.
[Published FZ source](https://github.com/fzurita/mupen64plus-ae/tree/f3c381bcc58e4adce897aba323193d3f407e30e3)
· [AE Android package](https://f-droid.org/packages/org.mupen64plusae.v3.alpha/)

### Cold startup on Android 15 arm64

With the FZ native core, CXD4 RSP and 8 MiB, both the cached interpreter and dynamic recompiler opened the production campaign and Temple cartridges. Neither advanced the game frame counter during eight one-second observations. This CPU test used dummy video, audio and controller interfaces.

A tiny control cartridge writes a marker and increments a counter immediately upon reaching its entry point. The same control code failed to reach entry with the stock loader. Giving the loader a fallback when cold memory detection returned zero let it reach entry. A second private loader measured the available memory on that path. The cached interpreter produced the marker and an increasing counter at both 8 MiB and 4 MiB. The dynamic recompiler at 8 MiB returned from the harness successfully but recorded zero for every marker and counter sample. It still failed the entry check.

Relinking the production campaign with that second loader advanced the cached interpreter to libdragon's optional emulator-extension detection in `__inspector_init`. The core reported reserved opcode `42800060` at `8007C4E0` before the first game frame. The separate compatibility Temple build stopped at the same instruction at `80065940`. These experimental loaders have no physical-console acceptance. The downloadable ROMs retain the production loader. The player's phone, Android video output, touch input and Kishi input remain unverified.

Build the control cartridge with `bash scripts/n64/boot_entry.sh`, optionally passing a private IPL3 header. The generated 32-bit MIPS ELF is byte-identical to the one used in these comparisons (SHA-256 `39db034f420ed6d2c55aa5d9da5becf2453aa472cf4be39a8f641a3fdaa01064`). The control writes `4d523634` to RDRAM offset `200000` and increments the next word. Check the eight one-second memory observations with `python3 n64/tools/check_boot_entry.py LOG 8 cached running`; the checker also accepts 4 MiB, dynamic CPU and the expected no-entry result.

| Loader | CPU | Memory | Control program |
| --- | --- | ---: | --- |
| Rebuilt stock | Cached interpreter | 8 MiB | Zero marker in all eight samples |
| Fixed 8 MiB fallback | Cached interpreter | 8 MiB | Running |
| Measured fallback | Cached interpreter | 8 MiB | Running |
| Measured fallback | Cached interpreter | 4 MiB | Running |
| Measured fallback | Dynamic recompiler | 8 MiB | Zero marker in all eight samples |

### Launching the public AE frontend from its Android gallery

The unmodified 3.0.246-beta app scanned the standard campaign from the Download/Montezuma folder through Android's folder picker. Selecting Full-Campaign and Start opened GameActivity, loaded the cartridge in 8 MiB with Glide64mk2 and started the dynamic recompiler. After about 2.3 seconds the core reported an attempt to compile at guest address 80800000. The game process aborted and Android returned to the gallery before the title appeared. This reproduces the reported symptom on the virtual device. The player's exact app and phone configuration remain unknown.

In the separate FZ 3.0.335-beta cached-interpreter test, skipping the optional emulator-feature queries allowed the private experimental campaign to progress beyond SDK inspector initialization. The first saved guest exception was a TLB load at 8007DCC0 while reading the cartridge at PI address 10001000 through the SDK's extended uncached mapping. The SDK's exception reporter then stopped on an unsupported 64-bit BadVAddr read. The older experimental Temple cartridge encountered the same reporting issue after a TLB store in its PI write path. Removing profiler markers as well gave the same results. The saved exception frames distinguish the original fault from the later diagnostic failure.

### Playable entry on the Android ParaLLEl-N64 core

The production RDP compatibility campaign from 7409724 (62,259,200 bytes, little-endian SHA-256 `2e0f79aedf2fce85e83ae20cf7a5f4f0d3ec8177c9ffcd2d420a9cbe894d4c88`) reached the illustrated title and accepted Start and New Game on the Android 15 arm64 virtual device. It rendered the opening Temple room and HUD, responded to the emulated analog stick and continued gameplay for over 39 seconds of stage time. An ordinary Android libretro client captured the core framebuffers and counted 1,569,370 stereo sample frames with peak magnitude 18,848. The core received simulated controller input. The client's fixed forward input ended against a wall in the opening area.

The [Android arm64 ParaLLEl-N64 core](https://buildbot.libretro.com/nightly/android/latest/arm64-v8a/) had SHA-256 `1f103530dc35fb63586e3320afd932944acf7078aeb1d7f874fa869a5c79151f`. It used the cached interpreter, Angrylion software graphics with multithreading off, CXD4 RSP and 8 MiB. The first stock RetroArch app attempt completed asset extraction and displayed its own menu. A game launch and touch mapping in that frontend, physical Android gameplay, Kishi input and a full mobile playthrough remain open. [Core options](https://docs.libretro.com/library/parallel_n64/)

### Campaign cave entry and Android frontend retest

On the Android 15 arm64 virtual device, a second run of the ParaLLEl compatibility campaign let Max drop into NGCAVE from New Game, then used the emulated controller’s Start button to pause at 9.983929 stage seconds. The core supplied 317 changed pictures and 489,530 audio frames, with peak amplitude 18,848. These counters came from the libretro test harness.

A separate test launched the unmodified RetroArch Android 1.22.2 frontend with the same core and a game-specific settings file. Its log recorded a core load followed by an unload. Android reported an input-dispatch timeout during the touchscreen test. No game title or in-game touch action was verified in the app. A second private FZ build using 32-bit cartridge reads also produced zero game frames. Physical Android, Kishi and physical N64 playtests are still open.

### Comparing Android core output with desktop RetroArch

The core harness captured the idle title, the first playable NGCAVE view and the Pause menu on Android. The comparison uses the same three screens from the desktop RetroArch campaign. It scales each gameplay viewport to 320×240 and checks fixed regions. The largest mean difference in any RGB channel was 4.86/255 for the title art, 3.53 for the health and hat display, 2.97 for the score and treasure display, and 1.54 for the pause choices (values rounded upward). Swapping the cave and pause captures failed the health-display check. The two cave pictures were taken at different moments during the fall, so only their HUD regions entered the comparison.

Run the following from the native-landings worktree with the private captures:

```sh
desktop=build/landing/dizzy/playable/parallel
android=build/landing/android/parallel/neutral-out
python3 n64/tools/check_campaign_opening_images.py --hud-only \
    --reference "$desktop/title.png" "$desktop/cave.png" "$desktop/pause.png" \
    --reference-box 112 132 1392 1092 \
    --candidate "$android/frame-356.ppm" "$android/frame-956.ppm" "$android/frame-973.ppm"
```

### FZ graphics initialization

The experimental 32-bit cartridge-read build on the FZ cached interpreter advanced as far as the playable campaign's main function. It reported 8 MiB and entered graphics initialization. With the CXD4 signal processor and dummy video, the first queue synchronization timed out after 200 ms inside `rdpq_init`. The ROM emitted a guest backtrace and presented zero frames across eight one-second observations. This narrows the remaining startup failure for that private build. The downloadable ROMs retain their original loader and SDK. The published AE app's separate startup failure and the owner's phone report still stand.

### RetroArch app touch entry on Android 15

On the arm64 virtual device, the unmodified RetroArch 1.22.2 Android frontend opened the production compatibility campaign with its game-specific options file and bundled N64 touch overlay. The first-launch screen had an Android fullscreen prompt above a RetroArch core prompt. After dismissing the Android prompt and selecting **Load Once** for the previously checked ParaLLEl core, RetroArch logged the matching `ParaLLEl N64/Full-Campaign.opt` and started the ROM. Ordinary Android touchscreen events on the overlay's Start button opened the game menu, selected New Game, paused in NGCAVE at 10.751919 stage seconds and resumed at the same clock. Screenshots and corresponding guest transitions are private under `build/landing/android/parallel/frontend-load-once`. The ROM and options matched the private Downloads copies by SHA-256. This confirms the app path and Start mapping on virtual Android. Physical phone, Kishi and a complete Android campaign run remain open.

### Standalone Temple save and audio on Android

The Android ParaLLEl core harness used the pause menu to save at 9.967929 stage seconds. A fresh process loaded the 12,816-byte note (51 pages, generation 1, CRC `87878e0e`) through the title. After analog input, a second Start press paused at 11.455910 seconds. The output between loading and pausing contained 55,458 stereo frames with nonzero energy in both channels and no clipped samples. The stored note passed the directory, allocation and CRC checks.

Two more cold processes loaded copies of the earlier desktop note with CRC `f9780a98`. The handed-off compatibility demo and the new model residency build both restored 10.703919 seconds and paused again at 12.159901 seconds. Across the two builds, all nine captured images and the 55,458 stereo frames were byte-identical. Both input save files retained their original contents. Physical speaker output and a full demo playthrough on Android remain open.

The FZ cached interpreter repeated the private graphics initialization probe with its own ParaLLEl RSP plugin. It reached the same queue timeout as CXD4 and produced zero game frames in the eight observations.

### Touch movement, jump and save in the stock frontend

In the unmodified Android 15 arm64 RetroArch app, the portrait overlay
entered the full campaign, paused and resumed in NGCAVE, then switched
to the analog stick. Dragging the stick forward moved Max from z 177.05
to 168.96. Tapping A produced the player's jump sound at tick 968. Touch
Start reopened Pause, and L wrote slot A at 17.567924 stage seconds
(12,833 bytes, 51 pages, generation 1, CRC dccfa8c8). This run ended by
force-stopping the app. The frontend save directory was empty afterward.
A cold load of this exact full-campaign note remains pending.

### First-person Temple opening on the Android core

The experimental standalone compatibility ROM booted from its title, rendered
the animated boots and trousers on the way down and reached Pause in NGCAVE
at 9.999928 seconds on the Android 15 arm64 ParaLLEl core harness. In the
original standalone cartridge the foreground showed the scenery alone. At
core frame 400 the two captures had matching upper thirds within 14 color
levels per channel after scaling to 320 × 240. The change covered 18.49
percent of the bottom half. Frame 550 showed the other boot extended.
These are two distinct falling poses. An exact phase and silhouette comparison
against native retail is still open. The campaign, Kishi and physical-phone
coverage of this renderer remains pending.

### Cold loading a full-campaign save through the stock touch frontend

The Android 15 arm64 virtual device ran the stock RetroArch 1.22.2 frontend
with the N64 overlay and the full campaign. The frontend used an isolated
writable SaveRAM directory, a one-second SaveRAM autosave interval and no
automatic save states. After walking, jumping and saving with L in Pause,
the cartridge reported generation 1, slot A, 12,833 bytes and CRC
`1d6f1dfb` at 17.743933 stage seconds. The frontend wrote a 296,960-byte
SaveRAM file before shutdown. The SDK Pak checker found no errors in a copy
of its first controller card and listed the 12,833-byte TEMPLE.A note.

After force-stopping and relaunching the app, touchscreen Start and the
directional pad opened Load Game and selected the Temple slot. The cartridge
loaded the same generation, size and CRC at exactly 17.743933 seconds. Play
advanced and touchscreen Start paused it again at 19.952036 seconds.

### FZ pure-interpreter startup and graphics queue

The Android 15 arm64 core opened the current strafe campaign transfer
ROM with 8 MiB and the ParaLLEl RSP plugin. With the CPU set to Pure
Interpreter the production image remained at zero game frames across
eight one-second observations. The frame counter was located from this
build's ELF. The private 32-bit cartridge-read build reached the guest
entry point on the same interpreter and timed out during its first
graphics queue wait. These tests used dummy video, audio and controls.

On a separate cached-interpreter run, the observer read the SDK counters
at the guest's timeout. The CPU had submitted one syncpoint and received
zero completions. The CPU write cursor and RSP queue position both pointed
eight bytes into the queue, just beyond the two-word syncpoint command.
This narrows the failure to completion of the first synchronization
request. It has yet to establish why the notification was lost or how to
make FZ present the title. No FZ-specific loader or queue changes are in
the downloadable trial.

### Separating the FZ signal-processor and display-processor failures

A private Android arm64 test ran the earlier 32-bit cartridge-read campaign
with the FZ cached interpreter, ParaLLEl RSP and the FZ project's Angrylion
Plus rasterizer. A file output adapter captured software video frames
without an Android window. With the original core, eight one-second
observations still showed zero game frames. The first SDK synchronization
request timed out with one submitted and zero completed.

At the second RSP task return, the signal processor reported status
`0x3200` and MI interrupts `0x21`. That includes both the SDK's syncpoint
signal (bit 9) and the SP interrupt. The FZ core also uses bit 9 as
its legacy task-done flag and clears it as the plugin returns. A private
core variant preserved that signal and delivered the interrupt requested
by the running task. The game passed the first synchronization wait, then
reported an unexpected DP interrupt during graphics initialization. It did
so with both dummy video and the software rasterizer.

In a second private core change, CPU writes to the display-list end
register raised an interrupt only if the graphics plugin had requested
one. The same campaign now loaded CANNY, initialized music and effects,
and incremented its game frame counter once. The software renderer then
reported an invalid fill state. All five independently captured video
images were black. A separately linked experimental Temple compatibility
ROM also failed to reach a visible title in repeated trials. These are
private diagnostic core and ROM builds. The installed FZ app and the
downloadable ParaLLEl cartridges received no changes from this experiment.

### Cold upgrading standalone Temple and campaign stage saves

The little-endian cave pacing playtest restored three earlier notes on
virtual Android 15 with ParaLLEl-N64. Each launch opened a private copy
through the title menu. The standalone demo loaded its note directly.
The assembled ROM displayed the stage list before loading the selected
stage.

| Original note | Selected stage | Restored stage seconds | Next pause |
| --- | --- | ---: | ---: |
| Previous standalone turn-release build | Temple | 15.647856 | 17.263910 |
| Earlier stock RetroArch touch campaign | Temple | 17.743933 | 19.296005 |
| Earned Cat Caves note from ares | Cat Caves | 694.648071 | 696.455078 |

The standalone restored right-foot frame 4.800000191 and the 12,816-byte
note's CRC `b2829a13`. The stock frontend's 12,833-byte campaign note
restored with CRC `1d6f1dfb`. Both runs resumed for 55,458 stereo frames.

For Cat Caves, the original 32 KiB ares card was copied into the port-one
region of a separate ParaLLEl SaveRAM container. Selecting Cat Caves loaded
generation one from slot A in NEWJAG, with 13,000 bytes and CRC
`ecae7dab`. After play resumed, Pause → Save Game wrote generation two
in slot B at 696.455078 seconds with 13,017 bytes and CRC `c292a82e`.
Both notes occupied 51 pages. The complete original slot A page chain and
its contents matched byte for byte, as did all container bytes outside
port one.

A fresh process selected slot B and resumed with 55,398 stereo frames.
Flipping a single payload bit in slot B of a **separate test copy** made
the next launch fall back to the intact slot A. It restored 694.648071
seconds and resumed with 55,458 stereo frames. These restore and fallback
runs used the Android core harness. The earlier campaign Temple save was
created through the stock RetroArch touch frontend.

The stock RetroArch 1.22.2 frontend on the Android 15 arm64 virtual
device independently opened the current full-campaign ROM with its
per-game ParaLLEl profile. Touch Start, Load Game and the Temple slot
restored the earlier touch save at 17.743933 seconds, with the same
12,833 bytes and CRC `1d6f1dfb`. Dragging the virtual stick moved Max
forward. Tapping A produced the jump input and JUMP2.WAV, and touch
Start paused at 22.928175 seconds. The app used a private save copy.

## Playing the corrected slide and restoring the previous Android campaign

On virtual Android 15, the standalone Temple cartridge reached NGCAVE through New Game and the ordinary slide. A fresh ParaLLEl N64 process loaded its 51-page Controller Pak note at 15.631856 seconds with the right resting foot at frame 5.760000229. Decoding the saved player state showed full health. The previous build's note from the same input sequence held 0.8938 health. The updated note's CRC was `0b12e59e`.

The interactive nine-stage cartridge reached the cave from New Game, walked forward and backward while looking down, and paused. The Android core driver recorded 1,139 changed sampled images over 2,883 callbacks and 1,505,875 stereo frames. A separate fresh process loaded a copy of the earlier touchscreen campaign note with CRC `1d6f1dfb` at 17.743933 seconds. Resumed audio produced 55,458 stereo frames with left and right peaks of 2,012 and 2,068.

The stock RetroArch frontend on the virtual device loaded the same private copy through its touch overlay. Max walked forward, jumped and paused at 23.504202 seconds. Comparing the 1,055 × 810 game area with the preceding Android build yielded zero changed pixels on each of the title, main menu and Temple save-slot screens. These three captures measure frontend consistency. Physical Android and Kishi play and a full Android campaign clear remain open.

### Original Android Kishi controller profile

On the Android 15 virtual device, a virtual USB input device named Razer Kishi reported vendor 27f8 and product 0bbf. Android selected its installed model-specific key layout, and the unmodified RetroArch frontend logged that it configured the Kishi in port one. A small input-reader core sampled the frontend's controls with the overlay disabled. No physical controller was attached.

| Kishi label | Observed RetroPad input | Expected ParaLLEl N64 action in this game |
| --- | --- | --- |
| Function Right | Start | Start, pause or resume |
| A | B | N64 A, jump |
| X | Y | N64 B, kick |
| L2 | L2 | N64 Z, punch |
| L1 | L | N64 L, save while paused |
| Left stick | Left analog X and Y | Walk and turn |

The reader also observed B and Y as RetroPad A and X, the right stick as right analog X and Y, and the hat as D-pad inputs. The face-button masks for A and X were 0x0001 and 0x0002. L2 produced 0x1000 and Function Right produced 0x0008. Earlier Android cartridge tests exercised the corresponding RetroPad gameplay inputs. This test covers Android device recognition and stock RetroArch input translation. Physical USB behavior, other Kishi versions, custom mappings and a physical-phone playthrough remain open.

A second input-reader session exercised 21 individual inputs. Both directions on all four stick axes reached full scale on the intended axis, all four D-pad directions produced their individual bits, and all five reported fields returned to neutral after every release.

The downloaded playtest ZIP reproduced byte for byte from the two builds used by the earlier Android compatibility test. The little-endian standalone ROM SHA-256 is `37ada7a4aeaa5c2f3e6288cc6b9fad3efe71852a1d174af4eb9773dc44275a4e`. The campaign ROM SHA-256 is `65378246aa360346479a3dcf44e217460793cb3906b15c2cfafc949faf840204`. The controller-guide revision uses the same two ROMs and per-game options.

### Isolating framebuffer output from FZ cartridge startup

The CPU control cartridge can now draw four solid vertical bars directly into a 320 × 240 RGBA32 framebuffer and enable NTSC video output. It then writes the existing entry marker and advances its counter. The cartridge uses neither RSP microcode nor RDP commands. Build it with `bash scripts/n64/boot_entry.sh --video [IPL3-header]`. The stock-loader and private fallback-loader builds each reproduced the corresponding queued ROM byte for byte. The ELF SHA-256 is `29efba0b3cd82a41178e33a9f480c61c539a21746fdceae0886a8f1f2776d7de`. The existing CPU-only control still builds its original ELF.

A host component check exercised the FZ project's Angrylion Plus renderer with the same VI registers and file-output adapter. One input wrote the four colors directly into memory. The other submitted four RDP fill rectangles followed by a full sync. Both paths produced the same 76,800 source pixels and identical 640 × 240 output files. The RDP path delivered one DP interrupt. All 196 sampled output pixels had the exact expected colors. The capture checker passed both images and rejected all five retained black Android campaign images. Use `python3 n64/tools/check_vi_bars.py CAPTURE.ppm` to check the band centers.

This isolates the host rasterizer and file adapter. A separate check against the exact Android graphics library and full startup tests of both control cartridges are queued on the single virtual device. FZ startup on the reported phone remains unresolved.

On virtual Android 15 the stock-loader color-bar cartridge failed before the
CPU wrote its entry marker. The FZ cached interpreter initialized 8 MB, then
reported that IPL3 had detected 64 MB. All eight samples had a zero entry
marker and counter. The first sample had EPC and bad virtual address
`7ffff810`. The video adapter captured zero frames. This reproduces a
startup failure with a 16 KiB cartridge independent of the campaign assets,
audio engine and game renderer. The same symptom on a physical phone still
requires a device log to identify its cause.

The component check also passed on virtual Android with the FZ graphics
library. Both the direct CPU framebuffer and the RDP fill rectangles produced
a 640 × 240 image. All 196 band samples were exact and the RDP path raised
one DP interrupt. Both Android files and both desktop files have identical
SHA-256 `7c6413658625a5d69d56174f5b374ffa6593611dcc9efffb68a1a67f8004ef52`.
This verifies the graphics library and capture adapter when supplied known
video registers and pixel or draw data. Startup of the full app remains open.

The private fallback loader reached the entry marker and advanced its counter
on the FZ CPU color-bar cartridge. Five captured frames each contained the
expected four colored bars. Together with the zero-frame stock loader, this
isolates one startup difference in the minimal cartridge. The campaign also
requires working RSP and RDP command delivery before it can display gameplay.

### Locating the display interrupt failure in a private FZ run

The private campaign image with MD5 `6b2a1ff47d1bddb1aab35e9db3d3c5dc`
stopped during a command-history run with the FZ cached interpreter.
The saved exception cause was `1000002c` (coprocessor 1 unusable) and the
saved PC was `80078020`. The matching ELF places that instruction at the
first floating-point load in the SDK's video interrupt callback,
`__display_callback`. The later unimplemented instruction at `8007e39c`
is a read of BadVAddr inside `__get_exception_name`, while reporting the
original exception. The SDK normally enables the floating-point unit on
demand during interrupts. This run does not establish why recovery failed.
The stock-loader startup failure occurs earlier.

Two game-data-free SDK control ROMs use the same CPU-drawn color bars and
vertical interrupt. One increments an integer in the callback and the other
increments a volatile float. Their compiled callbacks start with `lw` and
`lwc1` respectively. Each tests the sum against the observed callback count
after 120 interrupts. Build them using `bash scripts/n64/boot_entry.sh
--vi-callback integer` or `--vi-callback float`, optionally followed by
a private IPL3 header. The fallback-loader builds reproduced byte for byte,
as did the preceding freestanding color-bar control. The callback results on
the virtual device are pending.

### Android results for the two vertical interrupt controls

Both 128 KiB controls stopped before their first callback report or captured
picture on the FZ cached interpreter. The saved exception cause was 0x08
(TLB load) and BadVAddr was 0x10001000 in both runs. The saved PCs were
0x80014ac0 for the integer control and 0x80014b40 for the float control.
In each matching ELF, the PC resolves to the same load in
`sys_vaddr_read32`, inlined into the SDK's `io_read`. This matches the
earlier failure reading the cartridge table of contents. The subsequent
unsupported instruction occurred inside exception reporting.

These two runs ended too early to compare integer and floating-point
callbacks. A second pair is queued using the existing private SDK DMA object
with the 32-bit uncached mapping for cartridge addresses. The link maps
confirm both controls used that object. Their loader bytes from 0x40 through
0xfff match the first pair. Stock FZ compatibility on the phone remains open.

Using the mapped SDK DMA object, both callback controls advanced to the
optional emulator feature query in the SDK inspector constructor. FZ stopped
on the same reserved opcode in the integer and float ROMs. Disabling that
optional feature query in the private inspector and debug objects exposed
another unsupported instruction, this time in the SDK entropy initializer.
Neither pair produced the callback report. The next pair uses the previously
tested entropy object with the same private loader and DMA mapping.

### Playing both downloaded ROMs from Android Files

The stock Android 15 Files app copied the private 230a198 Temple and campaign
ROMs and their matching profiles into RetroArch's document provider.
Readback through that provider reproduced all four package checksums.
The installed RetroArch frontend loaded each game-specific profile and
accepted ordinary overlay input through New Game, Temple, jump, pause and
save. The standalone note saved at 18.879986 seconds, generation 1,
CRC c9ec8209. The campaign note saved at 18.047947, generation 1,
CRC f5dec94d. Each run produced a 296,960-byte SaveRAM file on disk.

Fresh frontend processes using copies of those SaveRAM files restored the
same stage time, slot, generation, size and CRC through the touch menus.
The standalone resumed from its title's Load Game item. The campaign
resumed from its Temple slot. The game then accepted touch movement,
jump and pause. The two pauses occurred at 25.248283 and 24.688257 seconds.
These runs used the virtual device's touchscreen and its installed
ParaLLEl-N64 core. Physical phone and Kishi verification remains open.

With the entropy replacement, both private controls advanced to the SDK
random-number initializer. FZ's cached interpreter stopped on the same
`lld` instruction (`d0820000`) in `__xorshift64`, at 80016ea0 in the
integer build and 80016f20 in the floating-point build. Both stopped
before reporting 120 callbacks. The follow-up controls link the SDK
random-number object compiled without load-linked/store-conditional
instructions. They share the single virtual Android device with the
campaign audio run. The phone playtest recommendation remains RetroArch
with ParaLLEl N64.

Both controls with the replacement random-number initializer reached
their video callbacks on the FZ cached interpreter. The integer and
floating-point variants each reported 120 callbacks and a sum of 120.
The four color bands passed in all ten captured frames (five per ROM).
A floating-point operation in a vertical interrupt can therefore succeed
with this core and private SDK setup. The private campaign still requires
a separate investigation of the exception in its display callback, and
the stock FZ game startup remains unresolved.

A repeat of the private mapped-campaign diagnostic reached one game frame.
The rasterizer reported a fill command with both depth comparison and depth
writes enabled. All five output captures were entirely black, including
capture 120. The earlier fatal coprocessor exception did not recur during
these eight seconds. The command recorder covered the single-worker branch
of Angrylion, and retained zero commands in this run. A follow-up sets the
plugin's Parallel option to false before opening the ROM so the recorder
can inspect the command sequence at the rendering fault.

## Stock M64Plus FZ: New Game, Temple control, save, exit and reload

On December 1, 2026 the publisher-signed **M64Plus FZ 3.0.335 (beta)-free**
APK (package `org.mupen64plusae.v3.fzurita`, signer CN=Francisco Zurita,
certificate SHA-256 `1bce027ba4e92935b22176468754e0ce7bf79490ac825507e395265c12f5316d`,
APK SHA-256 `896a2b1a07b949991f0bc86bcbd090b35cc0f83306c04ef7a0417e35e3a35623`)
ran unmodified on the private Android 15 arm64 virtual device.

**Reproduced failure.** The delivered `e02248a` campaign (SHA-256
`68b872e3…0b94`) with FZ's default GlideN64-Very-Accurate profile logged
`IPL3 detected 64 MB of RDRAM != 8 MB`, then `Compile at bogus memory
address: 80800000`, and returned to the gallery. That matches the owner's
report and upstream mupen64plus-core issue #1185.

**Passing build.** The FZ compatibility cartridge from this branch
(`bash scripts/n64/fz_campaign.sh LABEL STAGED`, candidate 12, SHA-256
`3232949696a48cccafa790feeefc6cbab2e41c9348c679d02958a6642376afb0`, 62,373,888
bytes) passed the owner's acceptance path in the stock app:

| Step | Result |
| --- | --- |
| Title | Illustrated title and PRESS START drawn by FZ's Angrylion Plus |
| Start → Start Temple | Temple slide, landing sounds, NGCAVE with HUD (3 hats, 0/84) |
| Control Max | Touch stick moved Max from z 176.49 to 174.63 with footsteps |
| Save | Pause → L: `pak saved slot=A generation=1 bytes=12833 pages=51 crc=936523c7` |
| Exit | FZ menu → Exit → OK; emulation process ended |
| Fresh launch → Load Game → The Temple | `pak loaded slot=A generation=1 crc=936523c7`, Max at z 174.632507, play resumed |

Required FZ settings: copy the built-in **Software-Renderer** emulation
profile (Angrylion Plus video, ParaLLEl RSP), set **R4300 emulator** to
**Cached interpreter** and turn **Threaded mode** off, then assign it to the
game. FZ's default GlideN64/HLE profile cannot run libdragon's own RSP
microcode, its dynamic recompiler mis-links the loader's code, and the
multithreaded Angrylion mode corrupted low RDRAM.

Pacing on the virtual device was 20–27 fps by the game's clock in the
cave. Physical phone speed, sound quality, rendering accuracy against the
Mac reference and Kishi input are not yet measured.

**This cartridge is emulator-only.** Its IPL3 is modified and unsigned, so a
real N64 will not boot it. Keep the RetroArch/ParaLLEl and console builds on
the standard SDK.

### Why stock FZ failed, layer by layer

Each item is a cartridge-side change in `scripts/n64/fz/libdragon-fz.patch`
(applied to the pinned libdragon `39d0d60` in a private SDK prefix; tiny3d
`49c2537` is rebuilt against it).

1. **RDRAM detection.** FZ's RDRAM model ends its current-calibration
   emulation on the broadcast MODE write, before libdragon's IPL3 calibrates,
   so `rdram_init()` reports zero memory. The FZ IPL3 falls back to the
   warm-boot memory probe.
2. **Loader execution.** FZ's dynarec crashed compiling the relocatable
   stage 2 (`bal`, reached through `new_recompile_block` →
   `set_jump_target`), and cannot run stage 3 from ROM. Stages 2 and 3 are
   linked at `0x807F8000` and use ordinary jumps; the reserved area is left
   uncleared. The dynarec still crashes on this loader, hence the cached
   interpreter.
3. **Unsupported instructions.** EMUX opcodes (inspector, debug, mixer,
   H.264) are assembled as NOPs; 64-bit atomics no longer use LLD/SCD;
   BadVAddr is read with `mfc0`; PI access uses KSEG1 instead of XKPHYS.
4. **Syncpoints.** FZ treats SP SIG2 as a task-done flag. Syncpoint IDs are
   now written to RDRAM by the RSP with WRITE_WORD + DMA.
5. **Interrupt FPU state.** Lazy FPU enabling in interrupts failed on FZ;
   the interrupt handler saves FPU registers eagerly.
6. **DP_END top byte.** libdragon's RDP write pointer carries the RSPQ
   command ID in its top byte. FZ's ParaLLEl RSP and Angrylion use it
   unmasked and walked about 150 MB past the list, decoding data as commands
   (`SET_OTHER_MODES afafafff`) until Angrylion reported `RDP crashed`.
   `RSPQCmd_RdpAppendBuffer` now clears the top byte.
7. **Lost wake-ups.** FZ ignores SP_STATUS writes while its own SP_INT
   event is pending and does not resume the RSP afterwards. Wait loops repeat
   the CLEAR_HALT/SET_SIG_MORE wake-up, and the compatibility renderer's RDP
   fence does the same in FZ builds.
8. **Spurious DP interrupts.** FZ raises a DP interrupt after every DP_END
   write; rdpq ignores those without SYNC_FULL.

The diagnostic observer in `scripts/n64/fz/observer` runs a ROM on the stock
APK's own core and ParaLLEl RSP libraries with a headless RDP stand-in that
mirrors Angrylion's command parsing. It reproduced items 6 and 7 before the
app tests.

### Reproduction

`fz_campaign.sh` rebuilt the SDK from the committed patch and relinked the
campaign. The executable section is identical to candidate 12 (disassembly
MD5 `5aae4c271fb7859ab4e06862242884a5`) and the IPL3 bytes match; the ROM
hash differs because absolute SDK paths are embedded in the symbol data.
Byte-identical reproduction needs a path map for the SDK prefix.


## Signed boot: one FZ cartridge for FZ, ares and RetroArch (candidate 13)

Candidate 12's unsigned IPL3 fails the boot checksum in ares
(`invalid IPL2 checksum`), so it could not be the one beta file. Candidate 13
puts the same FZ loader behind libdragon's pre-signed IPL3 trampoline. Bytes
0x40–0x1000 hold the signed trampoline, which copies the real IPL3 from ROM
0x1040 into DMEM and runs it. That IPL3 is the FZ build: its stage 1 runs in
DMEM, and stages 2 and 3 are linked at `0x807F8000`
(`scripts/n64/fz/ipl3_fz_trampoline.ld`). `scripts/n64/fz_campaign.sh` now
builds this header and passes it through `N64_ROM_HEADER`. The runtime
patch and the game data are unchanged.

Candidate 13 (SHA-256 `71a7b1bdf3d25ab45226a89dfcdc365e22a64c12ba6a8abb13a92fe28ceecf93`,
62,390,272 bytes, staged assets from `android-phone-e02248a`):

| Environment | Result |
| --- | --- |
| Stock M64Plus FZ 3.0.335, virtual Android 15, Software-Renderer-Cached profile | Passed the owner's acceptance path. Title → Start Temple (`menu screen=2`) → NGCAVE. The touch stick moved Max from z 176.51 to 175.06. Pause → L: `pak saved slot=A generation=1 bytes=12833 pages=51 crc=2c270f8f`. FZ Exit ended the emulation process. A fresh **Start** (cold boot, not Resume) → Load Game → The Temple gave `pak loaded slot=A generation=1 crc=2c270f8f`. Max was back at z 175.055511, and the stick moved him to 173.89. 21–27 fps |
| Stock FZ default profile (GlideN64, dynarec) | Still fails: `IPL3 detected 64 MB of RDRAM != 8 MB`, then a return to the gallery. Use the documented profile |
| ares (desktop) | Boots with no checksum warning. Prewarm, title and `ARRIBA.XMI` music at 31 fps; it was not played further |
| RetroArch ParaLLEl, desktop, shipped core options (Angrylion, CXD4, cached interpreter) | Booted to the title art with PRESS START at frame 1,500; it was not played further |

Rebuilding through the script (label `fz-tramp-e02248a-14`) gave the same
boot header, an identical `.text` (MD5 `f6afae68…fe0a`) and an identical
`campaign.dfs` (MD5 `a5a10088…d45d`). The filesystem starts 0x50 bytes
earlier because build metadata embeds paths, so the ROM hash differs
(`cb3b0a58…78d3`). Candidate 13 remains the tested file.

Console status: the trampoline is the one libdragon signs for consoles, but
the FZ loader and runtime changes have not run on a real N64. Label this
cartridge **emulator-tested; console playtest pending**.

### Candidate 13 beyond the title

The front-end test cartridge `n5_campaign_frontend.z64` drives the production
menus with scripted pad samples and does real Controller Pak round trips. It
was built two ways from the same staged `e02248a` assets: once with the FZ
SDK and signed-trampoline header used for candidate 13, and once with the
standard SDK.

| Emulator | FZ build | Standard build |
| --- | --- | --- |
| ares (desktop) | `MR64 DONE ok frontend navigation and Pak frames=367` | not run |
| Gopher64 v1.2.2 (local macOS build) | `ok frontend navigation and Pak frames=367` | `ok frontend navigation and Pak frames=367` |
| Desktop RetroArch ParaLLEl, shipped options (Angrylion, CXD4) | `RSP CRASH` in `rspq_syncpoint_wait` at the first menu | the same `RSP CRASH` |

Both builds fail the same way on desktop RetroArch with the CXD4 RSP. That
points to the desktop core's scripted-input timing, not to the FZ changes.
The production candidate 13 itself does pass in RetroArch on Android:

**Stock RetroArch 1.22.2, virtual Android 15, candidate 13 (`71a7b1bd…cf93`).**
RetroArch loaded the shipped `Full-Campaign.opt` per-game options and the
Harkinian Pad overlay, with fresh save folders. Every step used ordinary touch:

| Step | Guest result |
| --- | --- |
| ▶, ▶ | `menu screen=1`, then `menu screen=2`, then NGCAVE |
| Stick | z 176.51 → 170.60 |
| ▶, L | `pak saved slot=A generation=1 bytes=12833 pages=51 crc=6e04b652`; 296,960-byte `.srm` written |
| Force-stop RetroArch, fresh launch | new process, fresh log |
| ▶, D-pad down, A, A | Load Game, then `pak loaded slot=A generation=1 bytes=12833 crc=6e04b652`, NGCAVE, Max at z 170.597321 (the saved position), play resumed at 30 fps |

Candidate 13 has now passed stock FZ and stock RetroArch on Android, and it
boots in ares and desktop RetroArch. The same toolchain's front-end test
passed in ares and Gopher64.

## Harkinian Pad style touch overlay in stock RetroArch

`scripts/n64/overlay/harkinian_overlay.py` writes a RetroArch overlay that
follows the owner's [Harkinian Pad](https://github.com/chrissotraidis/harkinianpad)
N64 touch controls (`2a0525a`). The buttons are translucent dark circles
with two-point white rims, a blue A, green B, red Start and amber C buttons,
and a stick with a blue knob. The landscape layout uses Harkinian Pad's
accepted iPhone positions. L, R and Start sit on the top rail because N64 L
and R save and load in Pause. Portrait uses the same groups below the
picture. The art is drawn from code, including the letters, so no game data
or system font is involved. Two runs wrote identical files.
`scripts/n64/package_android.py` now adds it to the Android ZIP as
`Touch Overlay/`, and the play guide explains how to select it.

Inputs follow ParaLLEl N64's RetroPad mapping: RetroPad B is N64 A, Y is
N64 B, L2 is Z, L and R are L and R, and the right analog half-axes are the
C buttons. A tiny imageless `overlay_next` target in the top corner links the
two layouts so that RetroArch's Auto-Rotate Overlay can switch between them.

On the Android 15 arm64 virtual device, the unmodified RetroArch 1.22.2 app
loaded the overlay from a private copy of the earlier review configuration.
That copy had its own save and state directories, overlay opacity 1.0 and
auto-rotate on. It ran the same private full-campaign ROM with the ParaLLEl
core, and every action below used ordinary touch events:

| Step | Guest result |
|---|---|
| Portrait overlay selected automatically | Harkinian layout under the picture |
| ▶ on the title, then on the main menu | `menu screen=1`, then `menu screen=2` (New Game) |
| Temple loads | `residency set room=NGCAVE` |
| Stick dragged up | Position z 177.05 → 174.18 |
| C-right held | Position x −15.58 → −15.14 (strafe) |
| A tapped | `sfx reason=jump sample=JUMP2.WAV` |
| ▶ (Pause), then L | `menu screen=3`, then `pak saved slot=A generation=1 bytes=12833 pages=51 crc=c7a9c6af` |
| Phone rotated to landscape | Landscape grip selected automatically |
| R in Pause, then ▶ | `menu screen=7` (Load Game), then back to `menu screen=3` |

Pacing in this run was 23–31 fps. Screenshots are private under
`build/n64/worktrees/harkinian-retroarch/build/n64/overlay-shots`. The run
did not test choosing the overlay through RetroArch's file browser from
Downloads, an M64Plus FZ skin, a physical phone or a Kishi. The device's
rotation settings were restored afterward.

### FZ release candidate 15 from `1b59f2f`

`bash scripts/n64/fz_campaign.sh fz-release-15 STAGED` rebuilt the FZ
cartridge after the render-queue line change. It uses the same staged
`e02248a` data and the signed-trampoline header. SHA-256
`fabc3289b4501f9cf4f38dc7218527db9256ffa2df411c1391413cbe16009f0c`.

In stock FZ 3.0.335 on virtual Android 15 with the Software-Renderer-Cached
profile:

| Step | Result |
| --- | --- |
| Start → Start Temple | `menu screen=1`, `menu screen=2`, NGCAVE |
| Touch stick | z 176.51 → 175.57 |
| Pause → L | `pak saved slot=A generation=1 bytes=12833 pages=51 crc=b9ad7630` |
| FZ Exit | emulation process ended |
| Fresh **Start** → Load Game → The Temple | `pak loaded slot=A generation=1 bytes=12833 crc=b9ad7630`, NGCAVE at the saved stage time 28.48 s, play resumed at 28–30 fps |

Candidate 15 is the FZ release file.

