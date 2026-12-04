# Montezuma’s Return!

Play the 1998 first-person platformer on Apple Silicon Mac, iPhone and iPad, or build a Nintendo 64 cartridge from the same PC disc. The Apple port runs the original game code and software renderer natively. The N64 port rebuilds the adventure for a controller, complete with secret rooms, boss fights and all nine bonus stages.

[Join the Kahris Discord](https://discord.gg/xwHfUD2bxW) · [Build and play](docs/BUILD_AND_PLAY.md) · [Release evidence](docs/BETA_RELEASE_RECORD.md)

## Get Montezuma’s Return

You need an **Apple Silicon Mac** and your own **U.S. English Windows retail disc, version 1.29W**, as a complete ISO. PadMint uses it to build a personal copy locally. The recipe is under private testing ahead of a public catalog listing. [Check your disc](docs/INPUTS.md) · [PadMint setup and checks](docs/PADMINT.md)

| I want to play on… | What to build | What has been tested |
| --- | --- | --- |
| **Mac** | [Native macOS app](docs/BUILD_AND_PLAY.md#apple-silicon-mac) | Full retail campaign and ending on Apple Silicon |
| **iPhone or iPad** | [iOS app](docs/BUILD_AND_PLAY.md#iphone-or-ipad), signed for your device | Campaign in Simulator. Disc import, touch controls and Temple on a physical iPad Pro |
| **Nintendo 64 emulator** | [Full Campaign or standalone Temple](docs/BUILD_AND_PLAY.md#build-the-n64-roms) | All nine stages and earned bonuses in one ares playthrough. Touch and cold saves on virtual Android |

## Nintendo 64

![Illustration of the N64 campaign title menu with Start Campaign selected above Load Game, Controls and Players](docs/images/n64-campaign-menu.svg)

*Illustrated guide to the campaign menu. The standalone cartridge opens with **Play Temple**.*

For the full game, choose **Start Campaign**. In Android’s M64Plus FZ, open `FZ/Campaign-FZ.z64` with **Software-Renderer**. In RetroArch, open `Full-Campaign-ParaLLEl.n64` with the **ParaLLEl N64** core and its included options file. Press **Start** to pause and **L** to save to the Controller Pak. [Emulator settings and controls](docs/BUILD_AND_PLAY.md#which-file-for-which-emulator)

The N64 build is an **emulator-tested beta**. Ares verified 329 room samples, with nine below 30 fps. Physical N64, Android phone and Kishi playtests are still open. [Room timings](docs/evidence/N5/campaign-room-pacing/RESULT.md) · [Campaign verification](docs/evidence/N5/live-campaign-chain/RESULT.md#all-nine-bonuses-earned-in-one-new-game-in-ares)

![N64 campaign route showing the nine stages and how many treasures earn each bonus round](docs/images/n64-campaign-route.svg)

## Project notes

This unofficial port uses substantial AI assistance. Keep your disc, generated apps and ROMs private. [Credits and release boundaries](docs/LEGAL_AND_RELEASE.md) · [Runtime and font notices](n64/REVIEW_NOTICES.txt)
