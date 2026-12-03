<p align="center">
  <img src="port/apple/AppIcon/app-icon-1024.png" alt="Montezuma's Return! app icon: a glowing stone temple guardian" width="144">
</p>

<h1 align="center">Montezuma's Return!</h1>

<p align="center">
  <strong>The 1998 3D temple platformer, native on Apple Silicon Mac, iPhone and iPad, and rebuilt for Nintendo 64.</strong><br>
  Ahead-of-time translated game code, the original software renderer, Harkinian Pad touch controls,
  game controllers, and a portable N64 port with a standalone Temple and the full campaign.
</p>

<p align="center">
  <img alt="Apple Silicon arm64" src="https://img.shields.io/badge/Apple%20Silicon-arm64-0A84FF?logo=apple">
  <img alt="iOS and iPadOS 17 or later" src="https://img.shields.io/badge/iOS%20%2F%20iPadOS-17%2B-0A84FF?logo=apple">
  <img alt="x86 static recompilation" src="https://img.shields.io/badge/x86-static%20recompilation-FF9F0A">
  <img alt="Nintendo 64 port built with libdragon" src="https://img.shields.io/badge/N64-libdragon%20port-BF5AF2">
  <img alt="Physical iPad tested" src="https://img.shields.io/badge/physical%20iPad-tested-30D158">
  <img alt="N64 tested in emulators only" src="https://img.shields.io/badge/N64-emulator%20tested-FF9F0A">
  <img alt="Game data not included" src="https://img.shields.io/badge/game%20data-not%20included-FF453A">
  <a href="https://github.com/chrissotraidis/padmint"><img alt="PadMint recipe" src="https://img.shields.io/badge/PadMint-recipe%20ready-3EB489"></a>
</p>

<p align="center">
  <img src="port/ios/art/temple-entrance.jpg" width="880" alt="Illustration of an ancient stepped temple with an amber doorway at dusk">
</p>
<p align="center"><em>Original artwork from the iPhone and iPad launcher.</em></p>

<p align="center">
  <a href="#install-status">Install status</a> ·
  <a href="#get-montezumas-return">Build the Apple app</a> ·
  <a href="#nintendo-64">Nintendo 64</a> ·
  <a href="#controls-and-the-three-dot-menu">Controls</a> ·
  <a href="docs/STATUS.md">Status</a> ·
  <a href="docs/RESUME_HERE.md">Resume here</a>
</p>

This repository has two ports of Utopia Technologies' Montezuma's Return!:

- **The Apple app.** The original Windows game code is translated ahead of time
  from your own U.S. V1.29W disc and runs natively on Mac, iPhone and iPad, with
  the game's own renderer at up to 800 × 600. No emulator, JIT or Wine.
- **The N64 port.** A portable reimplementation built with libdragon that
  turns the same disc's levels into N64 cartridges: a standalone Temple level
  and the nine-stage campaign with its ending. It runs in ares, Gopher64,
  RetroArch (ParaLLEl N64) and Mupen64Plus FZ on Android.

Neither port contains the game. Every build reads your disc, so built apps
and ROMs are personal copies and must stay private.

> [!NOTE]
> **AI disclosure:** this project uses substantial AI assistance for code,
> tests, documentation, debugging and maintenance. There is no audited
> percentage of AI-generated code. Build, test and device records describe
> what was actually checked, on which build and platform.

## Install status

| Target | Status | What to do |
|---|---|---|
| **Apple Silicon Mac** | **Campaign verified** | [Build from source](#apple-silicon-mac). A clean build of `d0faba1` passed live play, save and relaunch, and replayed all nine stages tick for tick against the verified campaign. [Results](docs/evidence/M11/mac-candidate-d0faba1/RESULT.md) |
| **iPhone and iPad** | **Runs on iPad Pro; Simulator campaign verified** | [Build and sign your own copy](#iphone-or-ipad). Harkinian Pad touch controls and the ••• menu passed on the iPhone 17 Pro and iPad Pro 13 Simulators. An earlier build played Temple on a physical iPad Pro. Physical iPhone is untested. |
| **N64: desktop emulators** | **Temple and campaign verified in ares and Gopher64** | [Build the ROMs](#build-the-n64-roms). Temple 84/84, Cat Caves 88/88, Dragonfly 60/60 and Rat Race 84/84 each opened their bonus from New Game in ares. All 69,437 Cat Caves states matched the standalone cartridge replay. The campaign clears all nine stages and the ending. The fixed 16 ms host now clears all nine normal stages with every treasure, including Lair at 129/129. [Route evidence](docs/evidence/N5/live-campaign-chain/RESULT.md#perfect-lair-and-trap) |
| **N64: Android RetroArch** | **Passed on virtual Android 15** | ParaLLEl N64 core with the included `.opt` profiles and the Harkinian Pad overlay. [Play on Android](#play-on-android) |
| **N64: Android Mupen64Plus FZ** | **Passed on virtual Android 15** | Use the FZ cartridges with FZ's built-in **Software-Renderer** profile. Both FZ cartridges from `137475f5` saved and cold-loaded in Temple. Campaign-FZ also passed in Cat Caves. [Play on Android](#play-on-android) |
| **N64: real console** | **Untested** | Needs an N64 with a flash cartridge and Controller Pak. |
| **PadMint** | **Apple and N64 recipes passed player-check (Dec 2); private** | [`padmint.json`](padmint.json) builds the IPA, Mac app or private N64 cartridge ZIP from your disc. [PadMint status](docs/PADMINT.md) |
| **App Store / TestFlight** | **Not planned** | Every copy is a personal build from your own disc. |

Physical Android phones, the Razer Kishi and N64 hardware have not been tested
yet; every Android and N64 result above comes from emulators or virtual devices.
The [release record](docs/BETA_RELEASE_RECORD.md) lists the exact build, hash and
environment for each result.

## Highlights

- The complete original campaign: all nine stages and the finale played through
  natively on Mac, and replayed tick for tick on iPhone and iPad Simulator.
- **Resolution** from the original software renderer: 320 × 200 as shipped,
  640 × 480, or 800 × 600 (the default on Mac and iPad), with a sharp-pixel filter.
- A native **three-dot menu** on every Apple platform for display, controls, audio
  and help. On Mac it also appears as **Game** in the menu bar.
- [Harkinian Pad](https://github.com/chrissotraidis/harkinianpad) N64 touch controls
  on iPhone and iPad, and matching touch layouts for RetroArch and Mupen64Plus FZ.
- Xbox-style controllers, keyboard and mouse on every Apple platform, with hot-plugging.
- Files import on iPhone and iPad that checks all 154 disc files and keeps your
  player profiles when the disc changes.
- On N64: Controller Pak saves, the original music and effects, the 1,530-picture
  ending, Boss Start checkpoints and all nine bonus stages.


## Get Montezuma's Return!

Every copy is a personal build. The build reads your disc to translate the game's
code for ARM64, so no download can contain a playable app.

You need:

- a Mac with Apple Silicon (M1 or newer);
- [Xcode](https://apps.apple.com/app/xcode/id497799835), opened once, with its
  iOS platform added if you want the iPhone and iPad app;
- Homebrew tools: `brew install cmake ninja bison sevenzip openjdk@17 python@3.13 rustup`,
  then `rustup-init`;
- your own U.S. retail V1.29W disc image (see below).

The first build downloads the pinned Recomp Toolkit and the Ghidra 11.1.2
analyzer it uses, then translates the game. Expect it to take a while and to
use about 15 GB of disk.

### Required disc

Use the English U.S. Windows retail release (WizardWorks, 1998), version 1.29W,
as a complete ISO:

| File | SHA-256 |
|---|---|
| `Montezuma's Return! (USA).iso` (255,111,168 bytes) | `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af` |
| `DATA/wmonte.exe` | `14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b` |

Other regions, the European release, demos, and the 3Dfx executable are not
supported yet. See [Inputs](docs/INPUTS.md) and the [region notes](docs/REGION_MATRIX.md).

## Build from source

Put the ISO at `ref/Montezuma's Return! (USA).iso`, then check the tools:

```sh
git clone https://github.com/chrissotraidis/montezumasreturn.git
cd montezumasreturn
./scripts/doctor.sh
```

### Apple Silicon Mac

```sh
./scripts/build_native.sh
open build/native/MontezumaReturn.app
```

The first time it opens, the app asks for your ISO and checks it. After that it
remembers the file and mounts it read-only as the game's CD each time you play.
You can move `MontezumaReturn.app` to Applications. To choose a different
image, use **••• → Help → Choose Another Disc…**. For development,
`./scripts/run_native.py` launches the same app with the repository's ISO and
keeps saves in `local/native-profile/`. At the campaign map, select the gold
**Temple** icon, then **Level Start**.

### iPhone or iPad

The same app supports iPhone and iPad. Connect the device, then build with your
own Apple development team:

```sh
rustup target add aarch64-apple-ios
RECOMP_IOS_TEAM=YOUR_TEAM_ID ./scripts/build_ios.sh --device
xcrun devicectl device install app --device YOUR_DEVICE_ID   build/mobile/device/ios/Release/MontezumaReturn.app
```

For an unsigned package to sign with another tool, use
`./scripts/build_ios.sh --unsigned-device --xcode`. The app does not contain the
ISO, the Windows executable, or the level files; it asks for your disc on first
launch. Its native executable does contain code translated from the game, so keep
your build private. The [mobile guide](port/ios/README.md) covers disc repair,
saves, and signing.

### iPhone or iPad Simulator

```sh
rustup target add aarch64-apple-ios-sim
./scripts/build_ios.sh --simulator
xcrun simctl install "$SIM_UDID" build/mobile/simulator/ios/MontezumaReturn.app
```

Boot one Simulator and set `SIM_UDID` from `xcrun simctl list devices booted`.

## First launch on iPhone and iPad

1. Open **Montezuma's Return!** and tap **Choose ISO in Files**. If exactly one
   ISO is already in the app's Files folder, its name appears with
   **Verify & Import ISO**.
2. When the launcher says **Disc verified**, tap **Start Game**.
3. Tap the original menus directly. The touch keypad opens at the name prompt
   when no hardware keyboard is connected.

The import copies the disc into the app's private storage and checks every file.
A failed or cancelled import keeps the previous disc. **Manage** on the launcher
exports and restores saves through Files.

## Controls and the three-dot menu

| Input | Move and look | Actions |
|---|---|---|
| **Keyboard and mouse** | **WASD** moves and strafes. Click the game to capture the mouse, then move it to look. The original arrow keys still work. | **J** jumps, **K** kicks, **L** punches. Left click punches, right click kicks, middle click jumps. **Esc** opens Pause and releases the pointer. |
| **Xbox-style controller** | Left stick moves and strafes. Right stick looks, and the view stays where you leave it. In menus, the left stick moves the cursor and the D-pad steps through items. | **A / RB** jumps, **B / RT** kicks, **X** punches, **Y** levels the view, **LT** glances down, **Menu** pauses. In menus, **A** chooses and **B** goes back. |
| **Touch (iPhone and iPad)** | Uses the N64 layout from Harkinian Pad. The stick walks and turns. **C-left / C-right** strafe. **C-up** levels the view and **C-down** glances down. The D-pad sends the original arrow keys. | **A** jumps, **B** kicks, **Z** punches, and the red **▶** (Start) opens the original Pause menu. **•••** opens settings and Edit Layout. In menus, tap an item to choose it. |

Change keyboard bindings in the original **Controls** screen from Pause. With a
controller connected, the touch controls hide; touch the screen to bring them
back, and the next controller input hides them again. A hardware keyboard also
hides them. Choose **••• → Controls → Always Show** to keep them. In the original
menus you tap an item directly, so no on-screen button sits over them, and
**KEYS** appears only when the game asks for a player name. On iPad, Move and
Look sit near opposite lower corners.

The game saves by itself when you create a player, finish a level, reach a Boss
Start checkpoint, or change its Options, and **✓ Saved** appears each time.
Stopping in the middle of a level keeps your last save; the original game has no
manual save slot.

**On Mac**, the **•••** button sits in the bottom-right corner of the game window,
clear of the original HUD, and the same menu appears as **Game** in the menu bar.
Opening it during play pauses in the original Pause menu first. It holds:

- **Display:** Resolution, Smooth Scaling, and Full Screen.
- **Controls:** controller status and button and keyboard guides.
- **Help:** Choose Another Disc and About, then **Quit**.

**On iPhone and iPad**, **•••** holds the game while it is open. It holds:

- **Display:** Game View, Resolution, and Smooth Scaling.
- **Controls:** Edit Layout, Always Show, Auto-Hide, Touch Feedback, and the
  controller guide.
- **Audio:** master volume.
- **Help** and **Stop Game**.

**Start**, just below **•••**, opens the original Pause menu.

Before the game starts, the launcher's **•••** offers Start Game, Display (Game
View and Resolution), Audio, Game Data & Saves, and Help, in the same native style.

## Resolution and display

The original Windows autorun let players choose a resolution before the game
started, and the software renderer draws the whole game at that size. The port
offers the same three modes under **••• → Display → Resolution**, and on iPhone
and iPad from the launcher's **•••** too:

| Resolution | Size | Notes |
|---|---|---|
| Original | 320 × 200 | As shipped. The campaign verification ran here. |
| Sharp | 640 × 480 | Four times the pixels in the 3D view, menus, and HUD. Default on iPhone. |
| **Sharpest** | **800 × 600** | **Default on Mac and iPad.** The largest mode the game's own configuration accepts. |

The game reads the choice when it starts. Changing it during play offers to stop
the game so the new resolution applies on the next start. Saves are unaffected.

On iPhone and iPad, **Game View** changes immediately. **Balanced** enlarges the
3D view and lays the original HUD panels over it, **Original Frame** shows the
whole 1998 screen with its border, and on wide phones in landscape **Full Width**
crops closer to fill the screen. With Smooth Scaling off, the image uses sharp
pixels: each game pixel stays square, and only the seam between two pixels is
blended, so nothing shimmers at odd scales. Smooth Scaling blends everything for a
softer look.

## Nintendo 64

The N64 port is a separate, portable reimplementation of the game, built with
[libdragon](https://github.com/DragonMinded/libdragon) and
[tiny3d](https://github.com/HailToDodongo/tiny3d). Its build converts the
levels, models, textures, sounds and music from your disc into N64 cartridges:

| Cartridge | What it holds |
|---|---|
| **Temple** | The first level on its own, with all 84 treasures, a scorecard and Play Again |
| **Full Campaign** | Temple, then the stage map, all nine stages, Boss Starts, the nine bonus stages and the ending |

Start opens the pause menu, where you can save to the Controller Pak, load or
resume. In Pause, **L** saves and **R** opens Load Game.

![Illustrated N64 HUD layout with hats and health on the left and score and treasure on the right](docs/images/n64-gameplay-layout.svg)

### Which file for which emulator

| Emulator | Files | Setting |
|---|---|---|
| ares, Gopher64 (desktop) | `Temple-Demo.z64`, `n5_campaign_play.z64` | 8 MiB memory (Expansion Pak) |
| RetroArch, **ParaLLEl N64** core | `Temple-Demo-ParaLLEl.n64`, `Full-Campaign-ParaLLEl.n64` | Copy each `.opt` into RetroArch's config folder, **ParaLLEl N64** subfolder |
| **Mupen64Plus FZ** (Android) | `FZ/Temple-FZ.z64`, `FZ/Campaign-FZ.z64` | Game **Settings → Emulation profile → Software-Renderer** |
| Project64; FZ's GlideN64, Glide64, Gln64 or Rice profiles | — | **Not supported.** Their fast graphics modes only understand the code in Nintendo's own games, so most new N64 homebrew, including this, cannot draw. In FZ, the game then shows a message telling you to pick Software-Renderer |

### Play on Android

1. Extract the private Android ZIP on your phone. It holds the RetroArch
   cartridges and profiles, an `FZ` folder with the Mupen64Plus FZ cartridges
   and touch skin, a **Touch Overlay** folder for RetroArch and an
   **Android Play Guide**.
2. **RetroArch:** under **Settings → Directory → Config**, copy both `.opt`
   files into the **ParaLLEl N64** subfolder and enable automatic loading of
   content-specific core options. Load a `.n64` with the **ParaLLEl N64** core.
   For touch, choose `Touch Overlay/montezuma-harkinian-n64.cfg` as the overlay
   preset; it follows Harkinian Pad's layout and rotates with the phone.
3. **Mupen64Plus FZ:** add `FZ/Temple-FZ.z64` or `FZ/Campaign-FZ.z64` with
   **Refresh ROMs → Select File**. Tap the game → **Settings → Emulation
   profile** → **Software-Renderer**; nothing needs editing. Use **Start**, not
   Resume, and continue with Load Game on the title menu.
4. **FZ touch skin (optional):** **Settings → Touchscreen → Import Touchscreen
   Graphics**, pick `FZ/Harkinian Pad FZ Skin.zip` (keep it zipped), then set
   **Button style** to **Custom** and **Button opacity** to 100%. FZ's own menu
   (Exit, save states) opens with Android Back; FZ skins have no slot for
   Harkinian Pad's ••• button.

On virtual Android 15, both apps passed New Game → Temple → touch play → save
→ exit → cold launch → Load Game, in stock RetroArch 1.22.2 and stock FZ 3.0.335.
Physical phones are untested. [Android results](docs/evidence/N64_DEMO/android-mupen/RESULT.md) ·
[FZ results](docs/evidence/BETA/temple-fz/RESULT.md)

### N64 and Razer Kishi controls

| Action | N64 controller | Original Android Kishi in RetroArch |
| --- | --- | --- |
| Walk forward or backward, turn | Analog stick | Left stick |
| Strafe left or right | C-left / C-right | Right stick left / right |
| Look up or down | C-up / C-down | Right stick up / down |
| Jump | A | A |
| Kick | B | X |
| Punch | Z trigger | L2 |
| Pause, resume | Start | Function Right (right triangle) |

The Kishi mapping was checked with a simulated original Kishi in RetroArch; a
physical Kishi is untested. For other models, check **Quick Menu → Controls →
Port 1 Controls**.

### Build the N64 ROMs

Use an Apple Silicon Mac with the one-time libdragon SDK and disc setup from
[the N64 build guide](docs/N64_DEMO.md#build-on-macos). Then, from the repository
root, with a fresh label for each build:

```sh
export MR64_PLAYER_OPENING=1 MR64_TEMPLE_AUTHORED_CONTACTS=1
bash scripts/n64/demo.sh my-temple rdp-compat
bash scripts/n64/campaign_assets.sh my-camp boss-starts rdp-compat
bash scripts/n64/fz_campaign.sh my-camp-fz build/n64/campaign-assets/my-camp/staged
bash scripts/n64/fz_temple.sh my-temple-fz build/n64/demo/my-temple
local/n64/venv/bin/python3 scripts/n64/package_android.py \
  build/n64/demo/my-temple build/n64/campaign-assets/my-camp build/n64/my-android.zip \
  --fz build/n64/campaign-assets/my-camp-fz --fz-temple build/n64/demo/my-temple-fz
```

`demo.sh` builds Temple, `campaign_assets.sh` the full campaign (it reproduces
the tested campaign ROM byte for byte from the same disc), the two `fz_` scripts
build the Mupen64Plus FZ cartridges, and `package_android.py` writes the phone ZIP.

In ares, one New Game earned and cleared all nine bonus stages. A cold Controller Pak load restored all nine 100% bonus scores. [Campaign receipt](docs/evidence/N5/live-campaign-chain/RESULT.md#all-nine-bonuses-earned-in-one-new-game-in-ares)

The N64 main menu offers **Start Campaign** on the full game and **Play Temple** on the standalone cartridge. On Android, open `FZ/Campaign-FZ.z64` in M64Plus FZ or `Full-Campaign-ParaLLEl.n64` in RetroArch for the complete game. [Menu and release evidence](docs/evidence/BETA/temple-fz/RESULT.md#main-menu-and-android-release-at-137475f5)

### Known N64 limits

- Real N64 hardware, physical phones and the Kishi are untested.
- In ares on macOS, the menu-release gameplay checks measured 27.20 fps in Rat Race RBOSS, 29.25 in Temple FLEX and 29.94 in Spikes SKBROOM. The full campaign timing sweep covers 317 normal rooms and 12 bonus rooms. [Release measurements](docs/N64_PROFILING.md#main-menu-release-gameplay-checks) · [Room-by-room results](docs/evidence/N5/campaign-room-pacing/RESULT.md)


## What works

| Area | Current result |
|---|---|
| Campaign | All nine original stages and the 1,530-frame finale, from a fresh profile on Mac |
| iPhone and iPad | The Simulator replays matched all 313,548 gameplay ticks and all nine saves from the Mac run |
| Rendering | Original software renderer at 320 × 200, 640 × 480, and 800 × 600; Smacker movies decoded natively |
| Controls | Keyboard, mouse, Xbox-style controller, and touch, with original menus answering taps and the pointer |
| Saves | Original V1.29 saves in a private profile, with staged writes and Files export and import |
| Audio | Original music and effects through the native mixer |
| Lifecycle | Background and resume, Control Center, memory warnings, rotation, and controller hot-plugging on iPhone and iPad |
| Nintendo 64 | Temple 84/84 and the campaign through the ending in ares and Gopher64; RetroArch and Mupen64Plus FZ on virtual Android 15. Real N64 and physical phones untested |
| Physical devices | iPad Pro (12.9-inch, 6th generation): Files import, player creation, the campaign map, and live Temple with touch controls. iPhone hardware, long sessions, and physical controllers remain to be tested |

The [status page](docs/STATUS.md) and [test matrix](docs/TEST_MATRIX.md) record the
exact evidence for each result.

## How it works

Ghidra maps the original `wmonte.exe` once on your Mac. Recomp Toolkit then
translates every function into C that compiles for ARM64, with runtime translation
disabled. The host implements the Win32, DirectDraw, DirectInput, and audio calls
the game makes, presents the game's 8-bit frames through Metal, and keeps the
disc read-only while writes go to a private profile. Port-specific behavior, such
as input mapping, the mobile view, and the menus, lives in patches over a pinned
toolkit revision.

- [Architecture](docs/PORT_ARCHITECTURE.md) · [Original game behavior](docs/GAME_BEHAVIOR.md)
- [Decisions](docs/DECISIONS.md) · [Source and build boundaries](docs/LEGAL_AND_RELEASE.md)

## Frequently asked questions

<details>
<summary><strong>Is this emulation?</strong></summary>

No. The game's x86 code is translated ahead of time into native ARM64 code and
compiled with the host. There is no x86 interpreter, JIT, Wine, or Rosetta at run
time. The host supplies the Windows services the game calls.

</details>

<details>
<summary><strong>Is the game included?</strong></summary>

No. You need your own U.S. V1.29W disc image. The build translates the executable
on your Mac, and the iPhone and iPad app imports the rest of the disc on first
launch. Keep your built app private, because it contains translated game code.

</details>

<details>
<summary><strong>Is 640 × 480 an upscaler?</strong></summary>

No. It is one of the original game's own display modes. The software renderer
draws every pixel at that size, so walls, textures, and text gain real detail.
Smooth Scaling is a separate choice that only affects how the finished image is
stretched to your screen.

</details>

<details>
<summary><strong>Can I download a build?</strong></summary>

No. Every copy is built from your own disc, and built apps and N64 ROMs contain
game-derived code and data, so they are never published. The repository's PadMint
recipe will let PadMint run the Apple build from its window once the game is listed.

</details>

<details>
<summary><strong>Does the Simulator result prove it works on my device?</strong></summary>

No. Simulator runs prove the game logic and the iOS host, not device performance
or a particular controller. Physical-device results are listed separately in the
[status page](docs/STATUS.md).

</details>

<details>
<summary>Build and verification commands</summary>

- Force a fresh translation with `./scripts/build_native.sh --regenerate`.
- Test live Mac movement, jump, restart, timing, and shutdown with
  `./scripts/verify_temple.py build/native/temple-check`.
- For offscreen capture, run
  `./scripts/run_native.py --binary build/native/recomp/recomp_headless`.
  Set `RECOMP_FRAMES`, `RECOMP_MAX_FRAMES`, and `RECOMP_MAX_SECONDS` as needed.
- Check unsigned and Simulator packages with `./scripts/verify_ios_packages.py`.
- To force touch controls on in the Simulator, launch with
  `SIMCTL_CHILD_RECOMP_KEYPAD=1 xcrun simctl launch "$SIM_UDID" local.montezumas-return.native`.
- To replay the campaign in the Simulator, build with
  `./scripts/build_ios.sh --campaign-test` and run
  `./scripts/verify_ios_campaign.py "$SIM_UDID" build/mobile/campaign-check`.
- Regenerate the app icons from `port/apple/AppIcon/app-icon-1024.png` with
  `python3 scripts/make_app_icons.py`.

</details>

## Project map

| Path | Purpose |
|---|---|
| [`port/`](port/) | Game configuration, control layouts, native adapters, and patches over Recomp Toolkit |
| [`port/apple/`](port/apple/) | App icon, the Resolution setting, and the Mac three-dot menu |
| [`port/ios/`](port/ios/) | iPhone and iPad launcher, disc import, menu, framing, and HUD |
| [`n64/`](n64/) | The N64 port: engine, asset converters, cartridge tests and play guides |
| [`scripts/n64/`](scripts/n64/) | N64 build, Mupen64Plus FZ compatibility, packaging and touch-layout generators |
| [`scripts/`](scripts/) | Doctor, build, launch, audit, and verification commands |
| [`docs/`](docs/) | Status, evidence, architecture, formats, and release boundaries |
| [`third_party/deps.lock.json`](third_party/deps.lock.json) | Pinned toolkit and analyzer revisions |

Game data, generated code, builds, and captures stay in the ignored `ref/`,
`local/`, and `build/` folders.

## Legal and acknowledgements

This port builds on:

- [Recomp Toolkit](https://github.com/wraitii/recomp-toolkit) by Lancelot de
  Ferrière and contributors (MIT), the translator and Windows host;
- [SDL 3](https://github.com/libsdl-org/SDL) (zlib) for windows, input, and
  controllers;
- [FFmpeg](https://ffmpeg.org) (LGPL 2.1 or later) for Smacker movies;
- [Ghidra](https://github.com/NationalSecurityAgency/ghidra) (Apache 2.0) for
  offline analysis, which never ships in the app;
- [libdragon](https://github.com/DragonMinded/libdragon) (Unlicense) and
  [tiny3d](https://github.com/HailToDodongo/tiny3d) (MIT) for the N64 port.

The [release boundaries](docs/LEGAL_AND_RELEASE.md) list every bundled component
and its license.

Montezuma's Return! for Apple Silicon and N64 is an unofficial project and is not
affiliated with or endorsed by Utopia Technologies, WizardWorks, Take-Two
Interactive, or any rights holder. Montezuma's Return! and related names and
artwork belong to their respective owners.
