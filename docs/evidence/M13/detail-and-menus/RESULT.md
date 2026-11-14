# Detail levels, app icon, and the Mac three-dot menu

Base checkout: `16f7b91` plus this branch. Apple M3 Max, macOS with Xcode
27.2. U.S. retail V1.29W disc SHA-256
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
A fresh checkout rebuilt the Ghidra map, the translation, and the Mac app from
the pinned disc before these checks.

## Original detail levels

The retail `monte.cfg` `R` line selects the software renderer's size. Its
parser accepts `R640x480x256` and `R800x600x256`; `R1024x768x256` stops at
startup with `read_config_file: Invalid line`. The same scripted Temple run as
`scripts/verify_temple.py` passed at each accepted size on the headless host:

| Mode | Ticks | Turn | Planar movement | Rise | Restart |
|---|---:|---:|---:|---:|---|
| 320 × 200 (`verify_temple.py`) | 1,096 | 1.045 rad | 2.662 | 0.738 | Opening spawn |
| 640 × 480 | 992 | 1.089 rad | 2.684 | 0.763 | Opening spawn |
| 800 × 600 | 1,067 | 1.045 rad | 2.622 | 0.721 | Opening spawn |

The baseline run also measured 4.478 game seconds in 4.478 wall seconds and
closed through the retail `WM_CLOSE` path with status 2. The tick counts
cover a fixed 26-second window, so they include different startup times.

The 3D window inside the original border is the same share of the screen in
every mode. The Balanced and Full Width views use these measured source
rectangles: 320 × 200 at (56, 36, 205 × 128), 640 × 480 at (114, 85, 411 × 310),
and 800 × 600 at (142, 106, 516 × 388).

## Mac app

With no stored choice, the app wrote `R640x480x256 0` to the profile's
`monte.cfg`, and the host logged `display mode 640x480 8bpp`. The title,
name prompt, Pause menu and Temple rendered at 640 × 480 in the windowed app.

The **•••** button and the **Game** menu bar item opened the same menu. Opening
it during live Temple play showed the original Pause menu behind the native
menu. **Smooth Scaling** switched the saved presentation filter and the image.
The button sits in the bottom-right corner, clear of the original HUD, and the
menu opens upward inside the window. Its bundle carries
`port/apple/AppIcon/icon.icns`.

The toolkit's settings page opened from an earlier draft of the menu, but it is
a developer page, so the menu points to the original Controls screen instead.
One run logged `presenter: FAULT: GPU completion timed out` while the game was
idle at its name prompt; later runs with the same menu actions did not repeat it.

Private runs: `build/native/temple-check`, `build/native/hires-640x480`,
`build/native/hires-800x600`, `build/native/hires-1024x768`,
`build/native/options-probe`, and `local/mac-gui*.log`.

## Standalone Mac app

Opened with no launcher script and no stored disc, the app showed its file
panel with the ISO prompt. With the disc's location stored, it mounted the ISO
read-only at `montezuma-cd-<pid>`, loaded `DATA/wmonte.exe` from the mount,
set 640 × 480, and played the opening Smacker movie from the CD. A normal quit
returns from `main`, where the mount's exit handler detaches it. An interrupt
made the host restart, and that left the first mount attached; the app now
adopts its own leftover mount on the next start.

## iPhone and iPad

`scripts/build_ios.sh` now puts rustup's toolchain first. Homebrew's Cargo has
no iOS standard library and failed the device build.

On an iPhone 18 Pro Simulator (iOS 27.2 SDK, minimum iOS 17.0), the home screen
showed the new icon. The launcher imported the original ISO from Files, and its
**•••** menu offered Detail with High checked. Temple started at 640 × 480
(`R640x480x256` in the profile) with Balanced framing and the compact HUD in
portrait and landscape, and the in-game Display menu opened.

A signed device build (team `VKDH2T9UTF`) carried all eight icon files and
installed on an iPad Pro (12.9-inch, 6th generation). The iPad and an iPhone 14
were locked at first, so the app was not launched then.

### iPad Pro hardware

After the iPad was unlocked, `scripts/ios_ui/run.py --device` drove the signed
app on the iPad Pro (12.9-inch, 6th generation) over USB, and
`devicectl device capture screenshot` recorded each step. The launcher found the
ISO in the app's Files folder, verified and imported it, and showed **Disc
verified**. **Start Game** played the opening movies and the title at 640 × 480.
The themed keypad created the original `MAX` player, the campaign map opened
Temple, and **Level Start** entered live Temple in Balanced view with the
compact HUD and touch controls. A reinstall kept the disc and the player.

The keypad's **CLOSE** key sat under **•••** on iPad. The tablet and
phone-landscape name-entry layouts now place it left of the menu button,
which the next device build confirmed. XCTest's interruption check against
another installed app swallowed the first identifier tap on the device;
coordinate taps worked.
