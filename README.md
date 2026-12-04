# Montezuma’s Return!

Explore nine stages of traps, puzzles and hidden treasure in the 1998 first-person platformer. Build the original game for Apple Silicon Mac, iPhone or iPad, or play the campaign on a Nintendo 64 emulator.

[Join the Kahris Discord](https://discord.gg/xwHfUD2bxW) · [Build and play](docs/BUILD_AND_PLAY.md) · [Test results](docs/BETA_RELEASE_RECORD.md)

## Get Montezuma’s Return

Bring your own **U.S. English Windows retail disc (V1.29W)** as a complete ISO and build on an **Apple Silicon Mac**. With access to this private repository, you can use PadMint now or follow the source guides below. Each build produces a personal copy. [Verify your ISO](docs/BUILD_AND_PLAY.md#required-disc) · [Build with PadMint](docs/PADMINT.md#test-the-private-recipe)

| Where to play | What you get | Start here |
| --- | --- | --- |
| **Mac** | A native app. The full campaign and ending have been verified on Apple Silicon. | [Build and launch](docs/BUILD_AND_PLAY.md#apple-silicon-mac) |
| **iPhone or iPad** | A touch-enabled app for iOS 17+. The campaign passed in Simulator, with import, touch and Temple tested on a physical iPad Pro. | [Build and sign](docs/BUILD_AND_PLAY.md#iphone-or-ipad) |
| **N64 emulator** | The full campaign and standalone Temple. One ares playthrough earned and cleared all nine bonus rounds. | [Build the cartridge ZIP](docs/BUILD_AND_PLAY.md#build-the-n64-roms) |

## Nintendo 64

![Illustration of the N64 campaign title menu with Start Campaign selected above Load Game, Controls and Players](docs/images/n64-campaign-menu.svg)

*Illustrated guide to the campaign menu. The standalone cartridge opens with **Play Temple**.*

Extract your ZIP, open the full campaign, and choose **Start Campaign**.

| Emulator | Cartridge | Setting |
| --- | --- | --- |
| M64Plus FZ on Android | `FZ/Campaign-FZ.z64` | **Software-Renderer** |
| RetroArch | `Full-Campaign-ParaLLEl.n64` | **ParaLLEl N64** core and the included `.opt` file |

Press **Start** to pause and **L** to save to the Controller Pak. [Emulator settings and controls](docs/BUILD_AND_PLAY.md#which-file-for-which-emulator)

The N64 build is an **emulator-tested beta**. Ares verified 329 room samples, with nine below 30 fps. Physical N64, Android phone and Kishi playtests are still open. [Room timings](docs/evidence/N5/campaign-room-pacing/RESULT.md) · [Campaign verification](docs/evidence/N5/live-campaign-chain/RESULT.md#all-nine-bonuses-earned-in-one-new-game-in-ares)

![N64 campaign route showing the nine stages and how many treasures earn each bonus round](docs/images/n64-campaign-route.svg)

## Project notes

This unofficial port uses substantial AI assistance. Keep your disc, generated apps and ROMs private. [Credits and release boundaries](docs/LEGAL_AND_RELEASE.md) · [Runtime and font notices](n64/REVIEW_NOTICES.txt)
