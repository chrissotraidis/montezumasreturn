<p align="center">
  <img src="port/apple/AppIcon/app-icon-1024.png" alt="Montezuma's Return! app icon: a glowing stone temple guardian" width="144">
</p>

<h1 align="center">Montezuma's Return!</h1>

<p align="center">
  <strong>The 1998 Windows game, statically recompiled for Apple Silicon Mac, iPhone and iPad, and rebuilt as a Nintendo 64 cartridge.</strong><br>
  Play all nine stages with the original software renderer on Apple devices, or build the full campaign ROM for a Nintendo 64 flash cartridge.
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
  <a href="docs/PADMINT.md#test-the-private-recipe"><img alt="PadMint recipe" src="https://img.shields.io/badge/PadMint-recipe%20ready-3EB489"></a>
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

## The Apple port

This project’s first native Apple release brings Utopia Technologies’ *Montezuma’s Return!* to Apple Silicon Mac, iPhone and iPad as a native ARM64 game. At build time, Ghidra analyzes the original Windows executable on your disc. Recomp Toolkit translates its x86 game code into C, which compiles ahead of time for ARM64. The game still draws each frame with its own 8-bit software renderer, and the Apple port presents it through Metal. [How the port works](docs/PORT_ARCHITECTURE.md)

On Mac, play with a keyboard and mouse or a controller. On iPhone and iPad, use the Harkinian Pad touch layout or connect a controller. Open **•••** for display, controls and audio. Mac and iPad default to 800 × 600, the highest resolution the original software renderer accepts. iPhone defaults to 640 × 480. The full campaign and ending have been verified on Mac and in iOS Simulator. A physical iPad Pro has passed disc import, touch controls and Temple gameplay. [Controls and display](docs/BUILD_AND_PLAY.md#controls-and-the-three-dot-menu) · [Device results](docs/BETA_RELEASE_RECORD.md)

## Nintendo 64

The Nintendo 64 version is a separate libdragon port built for the console. It converts the levels, models, music and effects from the same PC disc into cartridge ROMs. Build the **full campaign** for all nine stages, their bonus rounds and the ending, or the **standalone Temple** to play the opening level. Both support Controller Pak saves.

**On a Nintendo 64**, use a compatible flash cartridge, an Expansion Pak (8 MiB), and a Controller Pak for saves. Choose **Start Campaign** on the title screen. Physical console testing is pending. In ares, a single campaign earned and cleared all nine bonus rounds and restored their scores after a cold boot. [Hardware playtest](docs/BUILD_AND_PLAY.md#physical-n64-playtest) · [Emulator setup](docs/BUILD_AND_PLAY.md#which-file-for-which-emulator)

## Get Montezuma's Return!

Build on an **Apple Silicon Mac** with your own **U.S. English Windows retail disc (V1.29W)** as a complete ISO. PadMint builds all three targets for people with private repository access. The game is awaiting public catalog release. [Check your disc](docs/BUILD_AND_PLAY.md#required-disc) · [Build with PadMint](docs/PADMINT.md#test-the-private-recipe)

| Target | Personal build | Setup |
| --- | --- | --- |
| Apple Silicon Mac | Native macOS app. Open it and choose your ISO. | [Build and launch](docs/BUILD_AND_PLAY.md#apple-silicon-mac) |
| iPhone and iPad | iOS 17+ app. Sign it, install it, then import your ISO in Files. | [Build and sign](docs/BUILD_AND_PLAY.md#iphone-or-ipad) |
| Nintendo 64 | Campaign and Temple ROMs for your flash cartridge or emulator. | [Build the ROMs](docs/BUILD_AND_PLAY.md#build-the-n64-roms) |

## Credits

Montezuma’s Return! was developed by Utopia Technologies. This unofficial port uses Recomp Toolkit, Ghidra, SDL and FFmpeg on Apple platforms, and libdragon and Tiny3D on Nintendo 64. The project uses substantial AI assistance for development, testing and documentation. Players supply their own disc and keep their generated apps and ROMs private. [Credits and release boundaries](docs/LEGAL_AND_RELEASE.md) · [N64 runtime and font notices](n64/REVIEW_NOTICES.txt)
