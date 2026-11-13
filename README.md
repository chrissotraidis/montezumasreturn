# Montezuma's Return! for Apple Silicon

<p align="center">
  <strong>The original 3D platformer, running natively on Apple Silicon.</strong><br>
  Explore the original campaign on Mac, or try the iPhone and iPad Simulator preview.
</p>

<p align="center">
  <img alt="Apple Silicon ARM64" src="https://img.shields.io/badge/Apple%20Silicon-ARM64-433458?logo=apple&amp;logoColor=white">
  <img alt="macOS campaign verified" src="https://img.shields.io/badge/macOS-campaign%20verified-356553">
  <img alt="iPhone and iPad Simulator preview" src="https://img.shields.io/badge/iPhone%20%2F%20iPad-Simulator%20preview-68507B">
  <img alt="Ahead-of-time recompilation" src="https://img.shields.io/badge/x86-ahead--of--time%20recompilation-976025">
  <img alt="Original disc required" src="https://img.shields.io/badge/game%20disc-required-79443C">
</p>

<p align="center">
  <img src="port/ios/art/temple-entrance.jpg" alt="Illustration of an ancient stepped temple with an amber doorway at dusk" width="800">
  <br>
  <sub>Original artwork from the mobile launcher.</sub>
</p>

<p align="center">
  <a href="#play-on-mac">Play on Mac</a> ·
  <a href="#try-iphone-or-ipad-simulator">Try the Simulator</a> ·
  <a href="docs/STATUS.md">Project Status</a> ·
  <a href="docs/PORT_ARCHITECTURE.md">How It Works</a>
</p>

> [!IMPORTANT]
> **Build from source using your own U.S. English Windows retail V1.29W disc.**
> This repository contains the port source and build tools. Game data, generated
> game code, and app downloads are kept out of the repository.

## What works today

| Platform | Verified |
| --- | --- |
| **Apple Silicon Mac** | The [original campaign](docs/evidence/M7/campaign-chain/RESULT.md) finished all nine stages from a fresh profile and played the full finale. A [clean rebuild](docs/evidence/M6/current-clean-mac/RESULT.md) also verified Temple controls, restart, and saving and reloading. |
| **iPhone and iPad Simulator** | The [iPhone](docs/evidence/M11/ios-simulator-campaign/RESULT.md) and [iPad](docs/evidence/M11/ipad-simulator-campaign/RESULT.md) campaign replays matched all 313,548 original gameplay ticks and all nine saves from the Mac run. Touch, disc import, and the three-dot menu were [tested separately](docs/STATUS.md). |
| **Physical iPhone and iPad** | The unsigned ARM64 build passes with an iOS 17.0 deployment target. Signed installation, controls, and performance still need testing on hardware. |

## Play on Mac

Use an Apple Silicon Mac with Xcode, Python 3.11+, CMake, Ninja, Rust, Bison 3,
7-Zip, and Ghidra 11.1.2 with a compatible ARM64 JDK (17 recommended). Put the
[matching ISO](docs/INPUTS.md) at `ref/Montezuma's Return! (USA).iso`. If
Ghidra is outside `local/audit-tools/ghidra_11.1.2_PUBLIC`, set
`GHIDRA_HOME` to its installation directory.

```sh
./scripts/doctor.sh
./scripts/build_native.sh
./scripts/run_native.py
```

The first build fetches the pinned toolkit and translates the game locally.
The launcher runs `build/native/MontezumaReturn.app` with the disc mounted
read-only. Saves go to `local/native-profile/`.

At the campaign map, select the gold **Temple** icon, then **Level Start**.

| Action | Key |
| --- | --- |
| Move and turn | Arrow keys |
| Strafe | Z / X |
| Jump | Left Control |
| Kick / punch | Space / Left Shift |
| Pause | Escape |

## Try iPhone or iPad Simulator

Install the Rust Simulator target, build the app, and boot the iPhone or
iPad Simulator you want to use. Set `SIM_UDID` to its ID from
`xcrun simctl list devices booted`.

```sh
rustup target add aarch64-apple-ios-sim
./scripts/build_ios.sh --simulator
xcrun simctl install "$SIM_UDID" build/mobile/simulator/ios/MontezumaReturn.app
```

1. Open **Montezuma's Return!**. Tap **Choose ISO in Files** to find your
   original disc image. If there’s already one ISO in the game’s Files
   folder, its name appears with a **Verify & Import ISO** button.
2. When the launcher says **Disc verified**, tap **Start Game**.
3. Tap the original menus directly. The touch keypad opens at the player name
   prompt if no hardware keyboard is connected. Tap **Start** below **•••**
   to open the original Pause menu. **•••** holds the game while you change
   display, touch, controller, or audio settings.

The mobile game defaults to **Balanced** in the original 320×200 mode. It
enlarges the 3D view while keeping more of the scene visible on wide phones.
A compact readout shows the game's health, air, treasure, score, lives,
and timer when applicable. Under **••• → Display**, choose **Full Width**
for a closer crop or **Original Frame** for the original borders and HUD.

| Input | Move and look | Actions |
| --- | --- | --- |
| Touch on iPhone and iPad | Left stick moves and strafes. The yellow stick looks. The D-pad sends the original arrow keys. | **A** jumps, **B** kicks, **X** punches, **Y** levels the view, **Z** glances down, and **Start** pauses. |
| Xbox-style controller | Left stick moves and strafes. Right stick looks. D-pad navigates original menus. | **A / RB** jumps, **B / RT** kicks, **X** punches, **Y** levels the view, **LT** glances down, and **Menu / Start** pauses. **A / Y** confirms in menus. |
| Keyboard and mouse | **WASD** moves and strafes. Click inside the game to capture the mouse, then move it to look. | **J** jumps, **K** kicks, **L** punches. Left click punches, right click kicks, middle click jumps. **Esc** pauses and releases the pointer. |

The original keyboard controls still work. For controller and touch together,
choose **••• → Controls → Always Show**. Use **Manage** on the launcher
to back up or restore saves. Changing the disc keeps your player profiles.
On iPad, Move and Look sit by opposite lower corners so you can use both
thumbs without reaching across the game.
The [mobile guide](port/ios/README.md) covers disc repair, saves, and signing
for a physical device.

## How it works

The build translates the original x86 executable into code compiled for
ARM64. The original game code still drives the campaign, physics, and
save format. The native host supplies Win32 services, DirectDraw
presentation, input, and audio. The same core runs on all three Apple
targets, with runtime translation disabled.

- [Architecture](docs/PORT_ARCHITECTURE.md) · [Original game behavior](docs/GAME_BEHAVIOR.md)
- [Test matrix](docs/TEST_MATRIX.md) · [Current status and evidence](docs/STATUS.md)
- [Inputs and disc fingerprints](docs/INPUTS.md) · [Source and build boundaries](docs/LEGAL_AND_RELEASE.md)

<details>
<summary>Build and verification commands</summary>

- Force a fresh translation with `./scripts/build_native.sh --regenerate`.
- Test live Mac movement, jump, restart, timing, and shutdown with
  `./scripts/verify_temple.py build/native/temple-check`.
- For offscreen capture, run
  `./scripts/run_native.py --binary build/native/recomp/recomp_headless`.
  Set `RECOMP_FRAMES`, `RECOMP_MAX_FRAMES`, and `RECOMP_MAX_SECONDS` as needed.
- For an unsigned device build, install `aarch64-apple-ios` with Rustup and run
  `./scripts/build_ios.sh --unsigned-device --xcode`. Use
  `./scripts/verify_ios_packages.py` with the Simulator and device app paths to
  check the packages.
- To force touch controls on for a Simulator test, launch with
  `SIMCTL_CHILD_RECOMP_KEYPAD=1 xcrun simctl launch "$SIM_UDID" local.montezumas-return.native`.
- To replay the campaign on Simulator, build with
  `./scripts/build_ios.sh --campaign-test`. With the disc imported and the
  private Mac input audit available, run
  `./scripts/verify_ios_campaign.py "$SIM_UDID" build/mobile/campaign-check`.

</details>
