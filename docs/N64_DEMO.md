# Build and play the N64 Temple demo

This repository contains two build paths: the original game's native Apple
port and a separate portable N64 implementation. The N64 demo opens with the retail title artwork and a controller-driven menu,
then starts Temple. It is not the full N64 campaign.
The original macOS build remains documented in the [README](BUILD_AND_PLAY.md#apple-silicon-mac).
Both builds read your own U.S. retail 1.29W disc; game data, generated original
translation, screenshots and playable binaries stay outside Git.

For a ready-to-play private review copy on another machine, use the
[review handoff](REVIEW_HANDOFF.md). It includes a portable launcher that generates
settings locally; the development build folder itself has machine-specific paths.

### Building both Temple renderers

Give each invocation of `scripts/n64/demo.sh` its own fresh label. The standard and RDP compatibility builds can run at the same time. Each invocation links, verifies and packages the cartridge inside its own output directory. Reusing an existing label stops before writing to that directory.

A simultaneous pair reproduced both earlier cartridges byte for byte in both ROM byte orders. Each contained the same 202 verified Temple files (4,722,547 payload bytes). The standard little-endian image had SHA-256 `9e7e9f312acc05c0c43a68a24a9790d855e861ec58ad20fdfcd6f2c668412322`. The RDP compatibility image had SHA-256 `e735c96d021cd6b61340a39c8f9791463e3866e92faeea56f389f28220ff948f`. Both are 5,292,032 bytes.

### Loading the ParaLLEl settings for one game

Compatibility builds include a RetroArch core options file beside the cartridge. In RetroArch, find the Config directory under Settings → Directory. Copy the `.opt` into its `ParaLLEl N64` subdirectory and enable automatic loading of content-specific core options. The ROM and the options file must have the same base name. For example, pair `Temple-Demo-ParaLLEl.n64` with `Temple-Demo-ParaLLEl.opt`. Open the ROM using the ParaLLEl-N64 core. The file selects Angrylion, CXD4, the cached interpreter, expansion memory and a port-one Memory Pak. These are the same settings used for the Android arm64 campaign entry test. [RetroArch game-specific options](https://docs.libretro.com/guides/overrides/)

### Transferring both builds to Android

From the repository root with the SDK and private retail inputs installed, these commands build the standalone Temple and the full campaign with the first-person player visible, then package both for RetroArch on Android. The campaign build includes the alternate boss starts, bonus stages and ending. Choose a fresh label and ZIP path for each build.

```sh
MR64_PLAYER_OPENING=1 bash scripts/n64/demo.sh android-playtest rdp-compat
MR64_PLAYER_OPENING=1 bash scripts/n64/campaign_assets.sh android-playtest boss-starts rdp-compat
python3 scripts/n64/package_android.py build/n64/demo/android-playtest build/n64/campaign-assets/android-playtest build/n64/Montezuma-Android.zip
```

If both cartridges already exist, run the last command with their build directory names. The private ZIP includes the matching per-game options, runtime notices and [Android play guide](../n64/ANDROID_PLAY_GUIDE.txt). Copy the ZIP to the phone and extract it. In RetroArch, the first menu entry reads **Start Campaign** on the full cartridge and **Play Temple** on the standalone cartridge. The N64 overlay offers a stick icon to switch its on-screen directional pad to an analog stick for gameplay. [Android app and touch check](evidence/N64_DEMO/android-mupen/RESULT.md#retroarch-app-touch-entry-on-android-15)

#### Copying on the phone with Android Files

If RetroArch cannot browse the ROMs in Downloads, extract the private ZIP in the system **Files** app. Select the two `.n64` files, open **More options → Copy to…**, and open the destination sidebar. Where **RetroArch (AArch64)** is listed, choose it, open **files**, create **Montezuma**, and tap **Copy**. The ROMs are then in RetroArch’s own storage. In RetroArch, open **Load Content**, browse to that `files/Montezuma` folder and choose the game.

Copy the two `.opt` files to the **ParaLLEl N64** subfolder of the Config directory shown by RetroArch under **Settings → Directory**. Keep the ROM and profile basenames as supplied. If the file manager does not list a RetroArch destination, use the shared-storage or USB instructions for your device.

On virtual Android 15, the stock Files app copied both ROMs and both profiles into the installed RetroArch document provider. The provider returned all four files with the playtest ZIP’s original SHA-256 values. For this isolated check, RetroArch’s test Config directory was `files/Montezuma` and its profiles went in `files/Montezuma/ParaLLEl N64`. Both copies subsequently booted in the stock frontend, accepted touch jump and save, and restored their notes in fresh processes. [Touch and cold-load results](evidence/N64_DEMO/android-mupen/RESULT.md#playing-both-downloaded-roms-from-android-files)

#### Copying over USB

With USB debugging enabled and Android platform-tools installed, you can transfer the private ZIP from your computer in one command. Use the serial printed by `adb devices` and the Config path shown in RetroArch under **Settings → Directory**. The path below is an example on shared storage.

```sh
python3 scripts/n64/install_android.py "Montezuma N64 - Temple and Campaign 230a198.zip" \
  --serial DEVICE_SERIAL --config-dir /sdcard/RetroArch/config
```

The helper verifies the ROMs under `Download/Montezuma` and the profiles under `ParaLLEl N64` inside that Config directory. Repeating the command rechecks existing files. A conflicting profile or ROM stops the transfer and identifies its path. In RetroArch select **Load Content**, open either ROM with **ParaLLEl N64**, and press Start at the title. On the Android 15 virtual device, the transfer and repeat check passed for the private playtest ZIP. A separate conflicting-profile trial preserved both the profile and a test save.

For the original Android Razer Kishi, the expected controls are A to jump, X to kick, L2 to punch and Function Right for Start. A virtual controller using the original USB identity exercised the stock Android profile. [Controller test and full mapping](evidence/N64_DEMO/android-mupen/RESULT.md#original-android-kishi-controller-profile)

## Build on macOS

The supported development setup is an Apple Silicon Mac with Xcode command-line
tools and Homebrew. Dependency versions and hashes are in
[`third_party/deps.lock.json`](../third_party/deps.lock.json).

1. Place your supported ISO at `ref/Montezuma's Return! (USA).iso`.
   [Input hashes](INPUTS.md) identify the tested release.
2. Install Python, the LLVM source-line resolver and the verified emulator, then restore pinned sources:

   ```sh
   brew install python@3.13 llvm@20
   brew install --cask ares-emulator
   bash scripts/n64/setup_demo.sh
   export PATH="$PWD/local/n64/venv/bin:$PATH"
   export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
   python3 scripts/inventory_inputs.py --extract local/retail-us
   ```

   The production build uses LLVM’s `llvm-addr2line` when packing libdragon crash diagnostics. Set `MR64_LLVM_ADDR2LINE` to an existing executable if it is installed elsewhere. LLVM 20.1.8 is the reference build tool.

3. Install the N64 SDK once. This compiles the cross compiler and can take a
   while. libdragon's installer also installs its Homebrew prerequisites.

   ```sh
   # Run this block in Bash (the env script uses BASH_SOURCE).
   bash
   source scripts/n64/env.sh
   mkdir -p build/n64/toolchain-build
   BUILD_PATH="$PWD/build/n64/toolchain-build" bash ref/libdragon/tools/build-toolchain.sh
   make -C ref/libdragon -j8 install tools-install
   make -C ref/tiny3d -j8 install
   bash scripts/n64/doctor.sh
   ```

4. Build the interactive demo into a fresh directory:

   ```sh
   bash scripts/n64/demo.sh my-temple-demo
   open 'build/n64/demo/my-temple-demo/Launch Temple.command'
   ```

Use a new label for another build to preserve existing demos and saves. The same command works from an extracted source ZIP. In a checkout the manifest records the commit and source hashes. In an archive it records a SHA-256 fingerprint of the source files, including when the archive is unpacked inside another Git repository.
The output contains `Temple-Demo.z64` (big-endian) and `Temple-Demo.n64` (little-endian). Both contain the complete standalone Temple cartridge. The folder also holds the launcher, isolated emulator settings
and saves, `Play Guide.txt`, `Verification.md`, build logs and a SHA-256 manifest.
The demo conversion does not need native reference traces, developer test
recordings, a private handoff archive, Ghidra, or the full native build. The
pinned toolkit supplies only the offline music renderer and SoundFont here.

## Play

Load the ROM with **8 MiB RAM / Expansion Pak** enabled. On a 4 MiB configuration, the current source displays an Expansion Pak requirement screen before loading Temple. ares v148 is the current
verification target. The generated macOS launcher sets this up automatically.
For another emulator or a gamepad, assign controller port 1 yourself. Broad
emulator compatibility and physical N64 hardware remain open. Gopher64 v1.2.2 on Apple Silicon also passed the title, Temple opening and a fresh-process Controller Pak load using the stock app. Open the ROM with the app in Finder and close the gameplay window normally to flush the Pak. For a flash cartridge, use the byte order its firmware supports. See the [cartridge evidence](evidence/N64_DEMO/cartridge/RESULT.md).

| Keyboard in generated ares profile | N64 control | Action |
| --- | --- | --- |
| Arrow keys | Analog stick | Forward/back, turn; climb a rope |
| A / D | C left/right | Strafe |
| W / S | C up/down | Look; release restores automatic view |
| Space | A | Jump / release rope |
| Z / X | Z / B | Punch / kick |
| Enter | Start | Pause / resume |
| Up / Down in menus | Stick / D-pad | Select an item |
| Space in menus | A | Confirm |
| X in menus | B | Back; resume from Pause |
| Q / E while paused | L / R | Save / open load confirmation |
| Space after completion/game over | A | Choose Play Again or Title Screen |

Press Enter at the title, then choose Play Temple with Space or Enter. Restart,
return-to-title and loading during play have confirmations that default to Go Back.
Controls has Nintendo 64 and default-keyboard pages, switched with Q/E.

The opening drops through CANNY/FUNNEL into NGCAVE over roughly nine seconds.
Click the game window first. Quit normally to flush saves; keep the output's
`saves` folder between sessions. A missing/full Pak is reported in the pause
menu and is not automatically formatted. See [Pak details](INPUTS.md#n64-temple-controls).

## Verification and limitations

Both production build scripts follow libdragon’s aligned boot-table search and
select its first `.dfs` entry. They verify the selected range against the built
filesystem, then read its lookup table and compare every file with staging.
The private `cartridge-files.json` records the offset, file count and payload
size. For the landing-camera build this covered 202 Temple files at ROM offset
0x87230 and 2,725 full-campaign files at 0xA2330. In separate copies of each
ROM, shifting just the startup pointer by 16 bytes caused verification to fail.

The current renderer/gameplay source has completed the Temple controller route
on N64 emulation with 26,526 matching host/ROM states, native event-order checks,
audio and memory checks. That is scripted evidence, separate from manual play.
The earlier package had two byte-identical isolated builds. The updated frontend
was also built into a fresh isolated output and booted in ares v148. A normal-route tour and a separate camera-only sweep retain
exact gameplay parity, with 63 target images individually inspected across seven
rooms. Live-loop synthetic controller probes pass movement/view, pause/resume,
restart and Pak save/load. The frontend follow-up passes all ten menu states,
real Pak writes and two exact restores in emulation, plus 179 host tests and the
legacy HUD pixel-equivalence probe. The owner confirmed physical Enter opens
Pause. Full manual keyboard/gamepad play remains distinct from synthetic tests. The
[demo evidence](evidence/N64_DEMO/RESULT.md) and delivered folder's
`Verification.md` separate those checks and limitations.

Remaining hard work is rendering fidelity at seams and changing views, brief
frame stalls, and compatibility beyond the tested emulator. The target is a
usable first-level demo; perfect native pixels, a locked frame rate everywhere,
all nine levels/bonuses and the assembled campaign are subsequent milestones.
The [fixed six-hour goal loop](N64_DEMO_GOAL_LOOP.md) records the delivery scope.


## Menu artwork and fonts

The converter reads `TITLEB.BMP` and `BACKTILE.BMP` from the owner's `main.wpr`.
It scales the illustration for the 320x240 screen and derives the darker stone
skin locally. No retail artwork is committed. Menu typography uses Lato
(Łukasz Dziedzic, SIL OFL 1.1) and Abaddon (Nathan Scott, CC0), from the pinned
libdragon font gallery. Font metadata is in the dependency lock file.

### Building the experimental Temple slide through the normal entry points

From a configured private checkout, use a fresh label for each build.

```sh
MR64_PLAYER_OPENING=1 MR64_TEMPLE_AUTHORED_CONTACTS=1 bash scripts/n64/demo.sh authored-temple rdp-compat
MR64_PLAYER_OPENING=1 MR64_TEMPLE_AUTHORED_CONTACTS=1 bash scripts/n64/campaign_assets.sh authored-campaign boss-starts rdp-compat
```

The converter marks normal T1 with its authored collision model. The player reads that choice when loading the stage, including on a campaign transition. The other stages, bonuses and alternate entrances use their existing movement model. The standalone output is `build/n64/demo/authored-temple/Temple-Demo.n64`. The campaign output is `build/n64/campaign-assets/authored-campaign/Campaign-Entry.n64`.

The host reproduced every recorded state of the 65,336-input Temple route, including 84 treasures and the 61,450-point exit. It also cold-loaded the two opening slide saves through the production Pak reader. The assembled filesystem check covered 2,736 files. Against the prior assembled release, only `t1/level.bin` changed among those files. Normal Temple retained its existing save identity. The compiled game code changed in both ROMs.
