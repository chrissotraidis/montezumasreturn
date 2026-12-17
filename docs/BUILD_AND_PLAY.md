# Build and play

[Apple prerequisites](#get-montezumas-return) · [Mac](#apple-silicon-mac) · [iPhone and iPad](#iphone-or-ipad) · [Nintendo 64](#build-the-n64-roms) · [Android setup](#play-on-android)

## Get Montezuma's Return!

The Apple build translates the retail executable for ARM64. The N64 build converts the disc’s assets for a separate engine. Keep the resulting apps and cartridges private.

For the **Apple apps**, you need:

- a Mac with Apple Silicon (M1 or newer);
- [Xcode](https://apps.apple.com/app/xcode/id497799835), opened once, with its
  iOS platform added if you want the iPhone and iPad app;
- Homebrew tools (`brew install cmake ninja bison sevenzip openjdk@17 python@3.13`) and a working [Rust toolchain installed with rustup](https://rustup.rs/). Open a new Terminal after installation and check `rustup which cargo`;
- your own U.S. retail V1.29W disc image (see below).

The first build downloads the pinned Recomp Toolkit and the Ghidra 11.1.2
analyzer it uses, then translates the game. Expect it to take a while and to
use about 15 GB of disk. For the N64 toolchain and cartridge build, jump to [Build the N64 ROMs](#build-the-n64-roms).

### Required disc

Use the English U.S. Windows retail release (WizardWorks, 1998), version 1.29W,
as a complete ISO:

| File | SHA-256 |
|---|---|
| `Montezuma's Return! (USA).iso` (255,111,168 bytes) | `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af` |
| `DATA/wmonte.exe` | `14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b` |

From the game checkout, verify your file before installing build tools. You can drag the ISO from Finder into Terminal to enter its path.

```sh
python3 scripts/inventory_inputs.py --iso "/path/to/your disc.iso"
```

Other regions, the European release, demos, and the 3Dfx executable are not
supported yet. See [Inputs](INPUTS.md) and the [region notes](REGION_MATRIX.md).

## Build from source

Clone the source, put your ISO at `ref/Montezuma's Return! (USA).iso` inside the new checkout, then check the tools:

```sh
git clone https://github.com/chrissotraidis/montezumasreturn.git
cd montezumasreturn
mkdir -p ref
# Place the supported ISO in ref/ before continuing.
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
./scripts/doctor.sh ios
rustup target add aarch64-apple-ios
RECOMP_IOS_TEAM=YOUR_TEAM_ID ./scripts/build_ios.sh --device
xcrun devicectl list devices
xcrun devicectl device install app --device YOUR_DEVICE_ID build/mobile/device/ios/Release/MontezumaReturn.app
```

For an unsigned package to sign with another tool, use
`./scripts/build_ios.sh --unsigned-device --xcode`. The app does not contain the
ISO, the Windows executable, or the level files; it asks for your disc on first
launch. Its native executable does contain code translated from the game, so keep
your build private. The [mobile guide](../port/ios/README.md) covers disc repair,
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
| **Mac keyboard and mouse** | **WASD** moves and strafes. Click the game to capture the mouse, then move it to look. The original arrow keys still work. | **Space** jumps. **Left Shift** or **left click** punches. **C** or **right click** kicks. **Esc** opens Pause and releases the pointer. |
| **Xbox-style controller** | Left stick moves and strafes. Right stick looks, and the view stays where you leave it. In menus, the left stick moves the cursor and the D-pad steps through items. | **A / RB** jumps, **B / RT** kicks, **X** punches, **Y** levels the view, **LT** glances down, **Menu** pauses. In menus, **A** chooses and **B** goes back. |
| **Touch (iPhone and iPad)** | Uses the N64 layout from Harkinian Pad. The stick walks and turns. **C-left / C-right** strafe. **C-up** levels the view and **C-down** glances down. The D-pad sends the original arrow keys. | **A** jumps, **B** kicks, **Z** punches, and the red **▶** (Start) opens the original Pause menu. **•••** opens settings and Edit Layout. In menus, tap an item to choose it. |

Change keyboard bindings in the original **Controls** screen from Pause. With a
controller connected, the touch controls hide; touch the screen to bring them
back, and the next controller input hides them again. A hardware keyboard also
hides them. Choose **••• → Controls → Always Show** to keep them. In the original
menus you tap an item directly, so no on-screen button sits over them, and
**KEYS** appears only when the game asks for a player name.

On iPad, open **••• → Controls → Edit Layout** during play. Drag any arrow
or the space between arrows to move the whole D-pad or C button group.
Pinch or use **Size −** and **Size +** to resize the selected group. Tap
**Done** to save or **Cancel** to discard your edits. Each arrow still works
independently during play. [Saved layouts and defaults](../port/ios/README.md)

The game saves by itself when you create a player, finish a level, reach a Boss
Start checkpoint, or change its Options, and **✓ Saved** appears each time.
Stopping in the middle of a level keeps your last save; the original game has no
manual save slot.

**On Mac**, the **•••** button sits in the upper-right safe area of the game window, and the same menu appears as **Game** in the menu bar.
Opening settings holds the game until you dismiss the menu or its dialog. Choose **Pause Game** to open the original Pause menu. The Mac menu includes:

- **Display:** Game View, Resolution, Smooth Scaling, and Full Screen.
- **Controls:** controller status and button and keyboard guides.
- **Audio:** Master Volume, from Muted to 100%, with the same steps as iPhone and iPad.
- **Help:** Choose Another Disc and About, then **Quit**.

**On iPhone and iPad**, **•••** stays in the upper-right safe area. iPhone supports both orientations, and iPad plays in landscape. In iPhone portrait the game image sits below the button, leaving the score visible. The menu pauses gameplay and includes:

- **Display:** Game View, Resolution, and Smooth Scaling.
- **Controls:** Edit Layout, Always Show, Auto-Hide, Touch Feedback, and the
  controller guide.
- **Audio:** master volume.
- **Help** and **Stop Game**.

The red **Start** button among the touch controls opens the original Pause menu.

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

Sharp pixel scaling is the default across Apple platforms. Turn on **Smooth Scaling** to blend neighboring pixels when the image is enlarged. An existing **Smooth Scaling** preference is remembered. The game reads its resolution when it starts. On Mac, quit and reopen the app after changing resolution. On iPhone and iPad you can choose **Stop Game** and restart from the launcher. Your saves carry over.

On Mac, iPhone and iPad, **Game View** changes immediately. Mac defaults to **Balanced** and remembers your choice. **Balanced** enlarges the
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

![Illustrated N64 HUD layout with hats and health on the left and score and treasure on the right](images/n64-gameplay-layout.svg)

### Which file for which emulator

| Emulator | Files | Setting |
|---|---|---|
| ares (desktop, PadMint ZIP) | `Temple-Demo-ParaLLEl.n64`, `Full-Campaign-ParaLLEl.n64` | 8 MiB memory (Expansion Pak) |
| ares, Gopher64 (separate desktop builds) | `Temple-Demo.z64`, `n5_campaign_play.z64` | 8 MiB memory (Expansion Pak) |
| RetroArch, **ParaLLEl N64** core | `Temple-Demo-ParaLLEl.n64`, `Full-Campaign-ParaLLEl.n64` | Copy each `.opt` into RetroArch's config folder, **ParaLLEl N64** subfolder |
| **Mupen64Plus FZ** (Android) | `FZ/Temple-FZ.z64`, `FZ/Campaign-FZ.z64` | Game **Settings → Emulation profile → Software-Renderer** |
| Project64; FZ's GlideN64, Glide64, Gln64 or Rice profiles | — | **Not supported.** Their fast graphics modes only understand the code in Nintendo's own games, so most new N64 homebrew, including this, cannot draw. In FZ, the game then shows a message telling you to pick Software-Renderer |

### Physical N64 playtest

Console compatibility is unverified. For the first console run, use the full campaign, an 8 MiB console with an Expansion Pak, a flash cartridge that accepts the image size and byte order, and a Controller Pak with free space. The ZIP supplies the campaign in little-endian `.n64` format. If your flash cartridge requires big-endian `.z64`, use the standard campaign build’s `n5_campaign_play.z64`. Check the SHA-256 of the copy on the card against the same file on the Mac.

1. Record the ROM hash, console region, flash cartridge and firmware, controller and Pak. Power on and choose **Start Campaign**.
2. Enter Temple. Check the display, music and effects, movement, looking, jumping and pausing.
3. In a recognizable room, pause and press **L** to save. Let the save finish. Follow the flash cartridge’s normal save-flush procedure, then power off and back on.
4. Choose **Load Game**. Record the room, whether control resumes, and any visible or audible problems. Keep console results separate from emulator runs.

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
   profile** → **Software-Renderer**. Choose **Start** in FZ to boot with
   this profile. Press **Start** on the title art and **A** on **Start Campaign**
   or **Play Temple**. For an existing save, choose **Load Game** in the game.
4. **FZ cover art (optional)** — Tap the game → **Settings → Change cover art**
   and select `FZ/Montezuma-Campaign-FZ.png`. New builds use your disc's title
   image. This works for both cartridges.
5. **Invisible buttons** — Tap the screen to bring back hidden buttons. If
   they stay hidden, check FZ's main **Settings → Touchscreen → Button opacity**.
   The Pixel test used 60% with the WiiU style. This setting affects all games.
6. **FZ touch skin (optional):** **Settings → Touchscreen → Import Touchscreen
   Graphics**, pick `FZ/Harkinian Pad FZ Skin.zip` (keep it zipped), then set
   **Button style** to **Custom** and **Button opacity** to 100%. FZ's own menu
   (Exit, save states) opens with Android Back; FZ skins have no slot for
   Harkinian Pad's ••• button.

**Dark wedges or holes in FZ** — Rebuild the FZ cartridge with the
[vertex color fix](evidence/BETA/temple-fz/RESULT.md#pixel-vertex-colors).
Keep the old ROM and saves until you verify your progress. Select the new
file, set Software-Renderer and choose **Start** for a fresh boot.

On virtual Android 15, both apps passed New Game → Temple → touch play → save
→ exit → cold launch → Load Game, in stock RetroArch 1.22.2 and stock FZ 3.0.335.
On a physical Pixel 9 Pro XL running Android 17, FZ Pro 3.0.332 loaded the
campaign and passed walking, turning, jumping, pause and resume in Temple.
[Pixel test](BETA_RELEASE_RECORD.md) · [Android results](evidence/N64_DEMO/android-mupen/RESULT.md) ·
[FZ results](evidence/BETA/temple-fz/RESULT.md)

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

On an Apple Silicon Mac, install Xcode Command Line Tools and Homebrew. Clone this repository into a path without spaces for the N64 makefiles. From the checkout, run:

```sh
brew install python@3.13 sevenzip llvm@20
bash scripts/n64/padmint_campaign.sh "/path/to/your disc.iso" "$PWD/build/Montezuma-N64.zip" 4
```

This is the same builder PadMint uses. It checks the ISO, sets up the pinned compiler and libraries on first use, builds all four cartridges, and writes the ZIP with controller profiles and a play guide. Choose a fresh ZIP name when rebuilding. The ISO and output paths can contain spaces. The first build took about 30 minutes on the release-test Mac. For a flash cartridge, follow the [physical N64 playtest](#physical-n64-playtest). For an emulator, use the [cartridge and settings table](#which-file-for-which-emulator).

For separate desktop cartridges, use the [libdragon setup and standalone build](N64_DEMO.md#build-on-macos). With that SDK and disc extraction in place, run `MR64_PLAYER_OPENING=1 MR64_TEMPLE_AUTHORED_CONTACTS=1 bash scripts/n64/campaign_assets.sh my-campaign boss-starts` for the standard full cartridge in `build/n64/campaign-assets/my-campaign/n5_campaign_play.z64`.

In ares, one New Game earned and cleared all nine bonus stages. A cold Controller Pak load restored all nine 100% bonus scores. [Campaign receipt](evidence/N5/live-campaign-chain/RESULT.md#all-nine-bonuses-earned-in-one-new-game-in-ares)

The N64 main menu offers **Start Campaign** on the full game and **Play Temple** on the standalone cartridge. On Android, open `FZ/Campaign-FZ.z64` in M64Plus FZ or `Full-Campaign-ParaLLEl.n64` in RetroArch for the complete game. [Menu and release evidence](evidence/BETA/temple-fz/RESULT.md#main-menu-and-android-release-at-137475f5)

### Known N64 limits

- Real N64 hardware, a physical Kishi and a full campaign on a phone remain untested.
- In ares on macOS, the menu-release gameplay checks measured 27.20 fps in Rat Race RBOSS, 29.25 in Temple FLEX and 29.94 in Spikes SKBROOM. The full campaign timing sweep covers 317 normal rooms and 12 bonus rooms. [Release measurements](N64_PROFILING.md#main-menu-release-gameplay-checks) · [Room-by-room results](evidence/N5/campaign-room-pacing/RESULT.md)
