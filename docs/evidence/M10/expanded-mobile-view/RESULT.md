# Expanded mobile gameplay and native Start

The iPhone window was already as large as the display, but the desktop
display preference could take it out of UIKit fullscreen and restore the
status bar. The portrait presenter also fit the full guest image above the
touch controls. Inside that image, the original 320×200 software renderer
put the 205×128 3D view inside a second decorative frame.

The iOS host now stays fullscreen. Expanded View is the default for live
320×200 play. It reuses the original framebuffer, separates the original HUD
bands from the 3D image, and scales the view uniformly. The scene goes edge
to edge in landscape and has more height in portrait. On an iPhone 17 Pro
drawable, the nominal portrait scene grows from about 773×482 to 1206×793
pixels; the landscape scene grows from about 1236×772 to 2622×892 pixels
before touch controls and the hardware cutout. The portrait controls still
have their own area. Filling the wider rectangle crops the view at the edges;
Original Frame shows the whole original image. Movies, original menus, and
other resolutions keep their original mapping. The Mac uses its existing
presentation path.

The new native Start button replaces the touch layout's **+**. It sits
immediately below the ellipsis and stays in place when the original Pause
menu opens. The shorter Game menu gives direct access to Resume, Display,
Controls, Audio, Help, and Stop Game. Opening it holds the game and clears
held input. The Display choice persists in the app's preferences.

## Verification

- iPhone 17 Pro Simulator: the status bar stayed hidden. The native menu
  opened and dismissed with Resume. Display switched between Original
  Frame and Expanded View. Start opened and closed the original Pause
  menu in both orientations. The guest recorded forward movement in
  both orientations and 12 ticks with forward and Jump held together.
  Plan: `scripts/ios_ui/iphone-expanded-view.json`.
- iPad Air 11-inch (M4) Simulator: the expanded landscape view kept the
  original HUD visible. Start paused and resumed the same Temple session.
  The guest recorded 27 forward ticks and 12 ticks each for jump, punch,
  and turn. Plan: `scripts/ios_ui/ipad-air-temple-hud.json`.
- The arm64 Simulator and unsigned device packages passed verification.
  Both target iOS 17.0 and exclude the original disc payload. Their
  UUIDs are `eb342c0c-a8fa-33a7-8bee-5343019cfbc2` and
  `e63c06f2-5899-3d2c-9daa-278fc1518004`, respectively.

Screenshots, campaign traces, and the package report are in the ignored
`build/mobile/live-preview/` directory. This pass used the verified
U.S. retail V1.29W disc. No physical device was tested.
