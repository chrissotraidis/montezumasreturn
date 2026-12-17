<h1 align="center">Montezuma's Return!</h1>

<p align="center">
  <strong>A source beta of the 1998 Windows game for Apple Silicon Mac, iPhone, iPad and Nintendo 64.</strong><br>
  Build all nine stages from your own U.S. Windows disc. The N64 port has been tested in emulators only.
</p>

<p align="center">
  <img alt="Apple Silicon arm64" src="https://img.shields.io/badge/Apple%20Silicon-arm64-0A84FF?logo=apple">
  <img alt="iOS and iPadOS 17 or later" src="https://img.shields.io/badge/iOS%20%2F%20iPadOS-17%2B-0A84FF?logo=apple">
  <img alt="x86 static recompilation" src="https://img.shields.io/badge/x86-static%20recompilation-FF9F0A">
  <img alt="Nintendo 64 port built with libdragon" src="https://img.shields.io/badge/N64-libdragon%20port-BF5AF2">
  <img alt="Physical iPad tested" src="https://img.shields.io/badge/physical%20iPad-tested-30D158">
  <img alt="N64 ROM verified in emulators" src="https://img.shields.io/badge/N64-emulator%20tested-FF9F0A">
  <img alt="Game data not included" src="https://img.shields.io/badge/game%20data-not%20included-FF453A">
  <a href="https://discord.gg/xwHfUD2bxW"><img alt="Join the Kahris Discord community" src="https://img.shields.io/badge/Discord-Join%20the%20community-5865F2?logo=discord&amp;logoColor=white"></a>
  <a href="docs/PADMINT.md#build-with-padmint"><img alt="PadMint recipe" src="https://img.shields.io/badge/PadMint-build%20guide-3EB489"></a>
</p>

<p align="center">
  <img src="port/ios/art/temple-entrance.jpg" width="880" alt="Illustration of an ancient stepped temple with an amber doorway at dusk">
</p>
<p align="center"><em>Original artwork from the iPhone and iPad launcher.</em></p>

<p align="center">
  <a href="#get-montezumas-return">Build and play</a> ·
  <a href="#nintendo-64">Nintendo 64</a> ·
  <a href="docs/BUILD_AND_PLAY.md#controls-and-the-three-dot-menu">Controls</a> ·
  <a href="docs/BETA_RELEASE_RECORD.md">Test results</a> ·
  <a href="https://discord.gg/xwHfUD2bxW">Discord</a>
</p>

## Get Montezuma's Return!

You’ll need an **Apple Silicon Mac**, about **15 GB of free space** and a complete ISO of your own **U.S. English Windows retail disc (WizardWorks, V1.29W)**. [Check your disc](docs/BUILD_AND_PLAY.md#required-disc) before installing the tools. Other editions and demos won’t work.

This is a [**source-only beta**](https://github.com/chrissotraidis/montezumasreturn/releases/tag/v0.1.0-beta.1). The release files are a PadMint recipe and its checksum. Your Mac builds the game locally. Keep the resulting apps and ROMs private.

1. Install the [Apple build tools](docs/BUILD_AND_PLAY.md#get-montezumas-return) or [N64 build tools](docs/BUILD_AND_PLAY.md#build-the-n64-roms).
2. [Download PadMint for Mac](https://github.com/chrissotraidis/padmint/releases/latest/download/PadMint-macos.zip), unzip it and open **PadMint.command**. Choose **Montezuma’s Return!**, select your platform and pick your ISO. [PadMint setup](docs/PADMINT.md#build-with-padmint)
3. Open your build and follow the steps for your platform.

| Platform | What you get | First launch |
| --- | --- | --- |
| [Mac](docs/BUILD_AND_PLAY.md#apple-silicon-mac) | ZIP with a native Apple Silicon app | Unzip, open **MontezumaReturn.app** and select your ISO. Keep the ISO on your Mac. |
| [iPhone and iPad](docs/BUILD_AND_PLAY.md#iphone-or-ipad) | Unsigned IPA for iOS and iPadOS 17+ | Sign and install the app. Choose the same ISO in Files, verify it and tap **Start Game**. |
| [Nintendo 64](docs/BUILD_AND_PLAY.md#build-the-n64-roms) | ZIP with Full Campaign and standalone Temple, each in two emulator versions | In ares, enable 8 MiB of memory, open `Full-Campaign-ParaLLEl.n64` and choose **Start Campaign**. |

## The Apple port

The build uses Ghidra and Recomp Toolkit to translate the Windows executable on your disc into native ARM64 code. The game draws each frame with its original 8-bit software renderer. Metal displays the result. [How the port works](docs/PORT_ARCHITECTURE.md)

On Mac, use a keyboard and mouse or a controller. On iPhone and iPad, use touch controls or a controller. Open **•••** to adjust the view, resolution, controls and sound. Mac and iPad default to 800 × 600, iPhone to 640 × 480. [Controls and display](docs/BUILD_AND_PLAY.md#controls-and-the-three-dot-menu)

The full campaign and ending passed on Mac and in the iPhone and iPad Simulators. A physical iPad Pro passed disc import, touch controls and Temple gameplay. A full playthrough on physical iOS devices remains unverified.

## Nintendo 64

**This port has not been tested on Nintendo 64 hardware.** The separate libdragon engine reads levels, models, music and effects converted from your PC disc. In ares, one New Game cleared all nine stages and all nine bonus rounds. A cold boot restored all nine perfect bonus scores. Some rooms run below 30 fps. [Test results](docs/BETA_RELEASE_RECORD.md) · [Known limits](docs/BUILD_AND_PLAY.md#known-n64-limits)

For a shorter run, open `Temple-Demo-ParaLLEl.n64` and choose **Play Temple**. With a Controller Pak enabled, press **Start** to pause, then **L** to save or **R** to load. For Android, use the included RetroArch profiles or the FZ files with **Software-Renderer**. The campaign also passed a Temple touch playtest on a Pixel 9 Pro XL with M64Plus FZ Pro.

[Emulator settings](docs/BUILD_AND_PLAY.md#which-file-for-which-emulator) · [Android setup](docs/BUILD_AND_PLAY.md#play-on-android) · [N64 controls](docs/BUILD_AND_PLAY.md#n64-and-razer-kishi-controls) · [Experimental console setup](docs/BUILD_AND_PLAY.md#physical-n64-playtest)

## Reporting a problem

[Open an issue](https://github.com/chrissotraidis/montezumasreturn/issues/new) with the release or commit, device and OS, steps to reproduce and what happened. For N64, include the ROM filename, emulator and settings or your console and flash cartridge details. Please leave out disc files, generated code, apps and ROMs.

## Credits

Montezuma’s Return! was developed by Utopia Technologies. This unofficial port uses Recomp Toolkit, Ghidra, SDL and FFmpeg on Apple platforms, and libdragon and Tiny3D on Nintendo 64. The project uses substantial AI assistance for development, testing and documentation. Players supply their own disc and keep their generated apps and ROMs private. [Credits and release boundaries](docs/LEGAL_AND_RELEASE.md) · [N64 runtime and font notices](n64/REVIEW_NOTICES.txt)
