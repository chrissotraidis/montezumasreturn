<p align="center">
  <img src="port/apple/AppIcon/app-icon-1024.png" alt="Montezuma's Return! app icon: a glowing stone temple guardian" width="160">
</p>

<h1 align="center">Montezuma's Return!</h1>

<p align="center">
  The 1998 first-person platformer, ported to Apple Silicon Mac, iPhone and iPad.<br>
  A separate Nintendo 64 port includes a standalone Temple demo and the full campaign.
</p>

<p align="center">
  <img src="port/ios/art/temple-entrance.jpg" alt="Illustration of an ancient stepped temple with an amber doorway at dusk" width="800">
  <br>
  <sub>Original artwork from the iPhone and iPad launcher.</sub>
</p>

## Where to play

| Platform | What works | Start here |
| --- | --- | --- |
| Apple Silicon Mac | The original game code runs natively. All nine stages and the finale have been played through. | [Build the Mac app](#apple-silicon-mac) |
| iPhone and iPad | Touch and controller support. Temple has been played on iPad Pro, and the full campaign passed in Simulator. | [Build and sign the app](#iphone-or-ipad) |
| Desktop N64 emulator | Standalone Temple and the nine-stage campaign. The campaign reaches the ending, and all nine bonuses have separate clears. | [N64 build guide](docs/N64_DEMO.md) |
| Android N64 emulator | RetroArch with **ParaLLEl N64**. Both ROMs passed touch, save and load checks on virtual Android 15. Separate emulator-only Temple and campaign builds play in stock **M64Plus FZ** (virtual Android 15), with a Harkinian Pad touch skin. | [Android setup and controls](#n64-temple-demo-and-campaign-preview) |

To build a personal copy, start with your own English U.S. Windows retail disc, version 1.29W. This repository supplies the source, patches and build tools. [Disc requirements](#required-disc) · [Apple controls](#controls-and-the-three-dot-menu) · [Project status](docs/STATUS.md) · [Resume here: what's done and what's left](docs/RESUME_HERE.md)

## N64 Temple demo and campaign preview

Choose **Temple** for a single level with 84 treasures and a scorecard, or **Full Campaign** to start at Temple and continue through the stage map to the ending. Start opens the pause menu, where you can save, load or resume.

![Illustrated N64 HUD layout with hats and health on the left and score and treasure on the right](docs/images/n64-gameplay-layout.svg)

### Play on Android

1. Extract the private beta ZIP, `Montezuma-N64-Android-Beta-bc2143d.zip`. It holds `Temple-Demo-ParaLLEl.n64`, `Full-Campaign-ParaLLEl.n64` and their `.opt` files for RetroArch, `FZ/Campaign-FZ.z64` for M64Plus FZ, the **Touch Overlay** folder and an **Android Play Guide**.
2. **RetroArch:** in **Settings → Directory → Config**, copy the `.opt` file into the **ParaLLEl N64** subdirectory, keep its filename and enable automatic loading of game-specific core options. Load the `.n64` with the **ParaLLEl N64** core (Angrylion graphics, CXD4, cached interpreter, expansion memory, Controller Pak in port one). For touch, choose `Touch Overlay/montezuma-harkinian-n64.cfg` as the overlay preset. It follows the owner's Harkinian Pad layout and switches between portrait and landscape by itself.
3. **M64Plus FZ:** use the FZ cartridges, not the RetroArch files: `Temple-FZ.z64` and `Campaign-FZ.z64` from the private **Temple for Mupen64 FZ (a477c07)** folder. In the game's **Settings → Emulation profile**, choose FZ's built-in **Software-Renderer**; nothing needs editing. Use **Start** (not Resume) to begin or continue, and Load Game from the title. FZ's GlideN64, Glide64, Gln64 and Rice profiles cannot run this game, like most new N64 homebrew: they only understand the graphics code in Nintendo's own games.
4. **FZ touch skin:** in FZ, **Settings → Touchscreen → Import Touchscreen Graphics**, pick `Harkinian Pad FZ Skin.zip` (keep it zipped), then set **Button style** to **Custom** and **Button opacity** to 100%. FZ's in-game menu (Exit, save states) opens with Android Back; FZ skins cannot add Harkinian Pad's ••• button.

On virtual Android 15 the campaign passed New Game → Temple → touch control → save → exit → cold launch → load in stock RetroArch 1.22.2 and in stock FZ 3.0.335. Since December 2 (`a477c07`), both FZ cartridges pass that path on FZ's unedited built-in Software-Renderer profile; earlier FZ builds crashed on every built-in profile and needed an edited copy. The Temple cartridge also passed with the Harkinian Pad skin. Physical phones, a Kishi and a real N64 have not been tested. The FZ files are built for emulators. [Release record](docs/BETA_RELEASE_RECORD.md) · [Temple FZ results](https://github.com/chrissotraidis/montezumasreturn/blob/a477c07/docs/evidence/BETA/temple-fz/RESULT.md) · [Android and FZ results](https://github.com/chrissotraidis/montezumasreturn/blob/371ec24/docs/evidence/N64_DEMO/android-mupen/RESULT.md) · [Phone-only file setup](https://github.com/chrissotraidis/montezumasreturn/blob/590c5df/docs/N64_DEMO.md#copying-on-the-phone-with-android-files)

### N64 and Razer Kishi controls

| Action | N64 controller | Original Android Kishi in RetroArch |
| --- | --- | --- |
| Walk forward or backward, turn left or right | Analog stick | Left stick |
| Strafe left or right | C-left / C-right | Right stick left / right |
| Look up or down | C-up / C-down | Right stick up / down |
| Jump | A | A |
| Kick | B | X |
| Punch | Z trigger | L2 |
| Start, pause or resume | Start | Function Right (right triangle) |

The right stick acts as four digital C-buttons. To turn Max around, use the left stick. RetroArch recognized both sticks on a simulated original Kishi. If you use another model or a custom remap, check **Quick Menu → Controls → Port 1 Controls**. [Controller test](https://github.com/chrissotraidis/montezumasreturn/blob/f9d2228/docs/evidence/N64_DEMO/android-mupen/RESULT.md#original-android-kishi-controller-profile) · [ParaLLEl N64 input mapping](https://github.com/libretro/parallel-n64/blob/fa16be83e5147d2d1b37ce5d1960291e785f32f8/mupen64plus-core/src/plugin/emulate_game_controller_via_libretro.c)

### Builds and playtest results

To build the tested beta, start in a fresh clone of this repository on an Apple Silicon Mac. Run `git switch --detach a477c07` (the head of the [N64 development branch](https://github.com/chrissotraidis/montezumasreturn/tree/codex/n64-temple-slide); the N64 source is not on `main` yet), then follow the [one-time SDK and retail disc setup](https://github.com/chrissotraidis/montezumasreturn/blob/a477c07/docs/N64_DEMO.md#build-on-macos). Use a fresh label and ZIP filename for each build.

```sh
export MR64_PLAYER_OPENING=1 MR64_TEMPLE_AUTHORED_CONTACTS=1
bash scripts/n64/demo.sh my-beta rdp-compat
bash scripts/n64/campaign_assets.sh my-beta boss-starts rdp-compat
bash scripts/n64/fz_campaign.sh my-beta-fz build/n64/campaign-assets/my-beta/staged
python3 scripts/n64/package_android.py build/n64/demo/my-beta build/n64/campaign-assets/my-beta build/n64/my-beta-android.zip --fz build/n64/campaign-assets/my-beta-fz
bash scripts/n64/fz_temple.sh my-beta-temple-fz build/n64/demo/my-beta
local/n64/venv/bin/python3 scripts/n64/package_fz_temple.py build/n64/demo/my-beta-temple-fz build/n64/my-beta-temple-fz.zip
```

From the same retail disc, `campaign_assets.sh` reproduces the delivered campaign byte for byte (`Full-Campaign-ParaLLEl.n64` SHA-256 `68b872e3…0b94`, with an identical `.opt`). The Temple and FZ files build with their own hashes. On desktop, open `Temple-Demo.z64` or `n5_campaign_play.z64` in ares with 8 MiB of memory.

**Results on this source (December 1):** standalone Temple 84/84 from New Game in ares, with clean audio and 30.1 fps on average; FLEX and AC dip below 30. In Gopher64 every control, pause, save, quit and cold-load worked, and an earlier delivered save restored from a copy. The full campaign from New Game through all nine stages, the 1,530-picture ending and back to the map matched the host at all 1,755 sampled states with zero underruns, on the delivered game data. [Temple results](https://github.com/chrissotraidis/montezumasreturn/blob/371ec24/docs/evidence/BETA/temple-8dd5052/RESULT.md) · [Campaign results](https://github.com/chrissotraidis/montezumasreturn/blob/371ec24/docs/evidence/BETA/campaign-8dd5052/RESULT.md) · [Release record](docs/BETA_RELEASE_RECORD.md)

## Highlights

- The complete original campaign: all nine stages and the finale played through
  natively on Mac, and replayed tick for tick on iPhone and iPad Simulator.
- **Resolution** from the original software renderer: 320 × 200 as shipped,
  640 × 480, or 800 × 600 (the default on Mac and iPad). These are the game's own
  modes, drawn by its own renderer, and a sharp-pixel filter keeps the enlarged
  image crisp at any window size.
- A native **three-dot menu** on every platform for display, controls, audio and
  help. On Mac it opens from the corner of the game window and from the **Game**
  menu in the menu bar.
- Xbox-style controller support on Mac, iPhone, and iPad, with the same mapping
  everywhere and hot-plugging. The right stick holds the view where you leave it,
  and the left stick drives the cursor in the original menus.
- Keyboard and mouse on Mac, and on iPad or iPhone with a hardware keyboard and
  pointer: WASD movement and captured-mouse look.
- [Harkinian Pad](https://github.com/chrissotraidis/harkinianpad) N64 touch controls
  on iPhone and iPad: a stick, D-pad, A/B/Z, yellow C buttons, a red Start, an
  editable layout, and the original menus answer direct taps.
- Files import on iPhone and iPad that checks all 154 disc files, repairs a damaged
  copy, and keeps your player profiles when the disc changes.
- A **Balanced** game view on phones and tablets that enlarges the 3D scene and
  keeps the original stone HUD panels for health, air, treasure, score, and lives.
- A brief **✓ Saved** notice whenever the game writes your save.

## Install status

| Target | Current status | Best path today |
|---|---|---|
| **N64 emulator** | **Temple verified in ares v148 and Gopher64 v1.2.2** | [Current cartridge and controls](docs/REVIEW_HANDOFF.md) or [build from your disc](docs/N64_DEMO.md). The assembled nine-stage preview completed an uninterrupted Gopher64 run. |
| **Apple Silicon Mac** | **Campaign verified on `d0faba1`** | [Build from source](#apple-silicon-mac). A clean build of `d0faba1` passed the Temple and profile checks and live play from a fresh play folder (create player, Temple, pause, quit, relaunch and restore). It also replayed all nine stages tick for tick against the verified campaign, with every save identical. [Results](docs/evidence/M11/mac-candidate-d0faba1/RESULT.md) |
| **iPhone and iPad** | **Runs on iPad Pro; Simulator campaign verified** | [Build and sign your own copy](#iphone-or-ipad). On an iPad Pro the app imported the ISO, created a player, and played Temple at 800 × 600 with the original HUD panels, a Look stick that holds the view, and the original Pause menu by touch. iPhone hardware, a physical controller on iPad, and long sessions are still to be tested. |
| **iPhone and iPad Simulator** | **Available for development** | [Simulator build](#iphone-or-ipad-simulator). Simulator results are not physical-device proof. |
| **PadMint** | **Apple recipe tested locally on Nov 15; needs a re-check on current `main`; no N64 target; not listed** | [`padmint.json`](padmint.json) builds the iPhone and iPad IPA or the Mac app from your disc. N64 builds use the scripts above. [PadMint status and publishing steps](docs/PADMINT.md) |
| **App Store / TestFlight** | **Not planned** | Every copy is a personal build from your own disc. |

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

No. Every copy is built from your own disc. The repository's PadMint recipe
will let PadMint run the same build from its window once the game is listed.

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
  offline analysis, which never ships in the app.

The [release boundaries](docs/LEGAL_AND_RELEASE.md) list every bundled component
and its license.

Montezuma's Return! for Apple Silicon is an unofficial project and is not
affiliated with or endorsed by Utopia Technologies, WizardWorks, Take-Two
Interactive, or any rights holder. Montezuma's Return! and related names and
artwork belong to their respective owners.
