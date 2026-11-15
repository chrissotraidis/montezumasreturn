# iPad feedback: look, menus, HUD panels, and sharp pixels

Base: `50e7864` plus this change. Apple M3 Max, Xcode 27.2, U.S. retail
V1.29W disc. The issues came from play on an iPad Pro (12.9-inch, 6th
generation) with an Xbox controller attached.

## Causes

- **The view sprang back after looking.** The right stick and the touch Look
  stick sent PageUp, PageDown, and the joystick axes. The original pitch code
  (near `0x45b718`) recentres the view after a keyboard or joystick glance and
  keeps it after mouse look. Both sticks now steer the game's mouse look:
  620 px/s across and 300 px/s up and down at full tilt, with a 0.12 dead zone
  and a curved response. **Y** still levels the view.
- **Taps "tapped out" of menus.** The common menu hit test (`0x48cb14`) only
  updates the current item (`0x004f1cb0`) when the cursor is over one, and any
  click chooses the current item. A tap between items chose whatever was last
  highlighted. Each placed cursor now gets a fresh hit test, and a tap that
  lands off every item only moves the cursor.
- **The controller could not move the menu cursor.** The left stick sent arrow
  keys. In the original menus it now moves the cursor at up to 0.85 of the
  screen width per second (1.15 vertically) and stays inside the screen. B is
  Escape in menus.
- **KEYS and A showed with a controller.** KEYS now has its own group that
  appears only at the name prompt. The menu A button follows the gameplay
  controls: hidden while a controller or keyboard is in use. A touch brings
  the controls back (that touch only reveals them), and the next controller
  input hides them again.
- **Display changes looked like they did nothing.** On a 4:3 iPad, and in
  portrait anywhere, Balanced and Full Width give the same picture. Full Width
  now appears only when it differs (wide landscape phones). Resolution changes
  need a restart, so the section says "next start", and choosing one during
  play offers Stop Game.
- **The status bar did not look like the game.** The compact native readout is
  gone. Balanced and Full Width cut the original HUD panels from the frame and
  lay them over the enlarged scene. Crops in 640 × 480 units: bars
  (14, 4, 262 × 45), hats (12, 420, 200 × 50), treasure (361, 8, 53 × 44) and
  score (445, 6, 179 × 51). The bonus countdown is drawn inside the score
  panel, so it survives the crop.
- **No save feedback.** A wrapper around the original save writer
  (`fn_004a5958`) counts writes, and the app shows **✓ Saved** each time.

## Image quality

The compositor drew blocky images with a nearest sampler, which makes uneven
pixel widths at non-integer scales. The `sharp-pixels` overlay samples each
texel's centre with the linear sampler and blends only across the screen
pixel where two texels meet. Smooth Scaling still blends everything. The 800 ×
600 3D window was measured again from an Original Frame capture at (140, 106,
516 × 388); the old rectangle started two pixels to the right and showed a gold
stripe of border. Every crop is now inset by one source pixel. The default
resolution is 800 × 600 on Mac and iPad and 640 × 480 on iPhone.

## Checks

- `verify_ios_gamepad.py` on the iPhone 18 Pro Simulator with an SDL virtual
  controller: the left stick walked 1.06 units, the right stick turned 0.36 rad
  and stopped when the pad was unplugged, A and RB jumped, RB plus RT chorded,
  and after the right stick looked down and returned to centre, the view still
  held 0.68 rad of pitch 60 ticks later. The script now checks that the view is
  kept, where it used to expect key presses from the right stick.
- On the same pad, Menu opened the original Pause menu, the left stick moved
  the cursor, and B closed the menu.
- Touch on the Simulator: the pause menu stayed open after a tap on empty
  space; Original Frame, Balanced, and Full Width switched immediately; Full
  Width was listed only in landscape; the HUD panels sat clear of **•••**,
  Start, and the controls in both orientations at 800 × 600.
- `verify_temple.py build/native/temple-r2` on the rebuilt Mac app: 1,111
  ticks, turn 1.104 rad, movement 2.630, rise 0.698, restart to the opening
  spawn, 4.474 game seconds in 4.474 wall seconds, and retail `WM_CLOSE`.

Not tested: a physical controller on the iPad, the touch and controller
handoff with real hardware, long sessions, and iPhone hardware.

## iPad Pro hardware

The signed build installed on the iPad Pro (12.9-inch, 6th generation) over
USB and kept the imported disc and player. Launched into Temple, it showed the
original HUD panels in the corners of the enlarged 800 × 600 scene, clear of
the touch controls, **•••** and Start. After one push of the yellow Look stick,
the view stayed pitched up through the following minutes of menu checks. Start
opened the original Pause menu with no KEYS button; a tap on empty space moved
the cursor and kept the menu open, and a tap on **Resume Game** resumed.
XCTest's device screenshots lagged one step behind here, so these results come
from `devicectl device capture screenshot`.

## Launcher, menu button, external displays, and lighting

- **The lo-fi Configure page and the flashes.** The toolkit keeps drawing its
  own text launcher (Play, Choose ISO, Manage, Configure, Quit) beneath the
  native one. That frame showed whenever the native launcher stepped aside:
  for a moment after **Start Game**, and before the toolkit's blue settings
  page after **Configure…**. Under the native launcher the toolkit now draws
  only the launcher's ink background. A 30 fps recording of **Start Game** on
  the Simulator went from the launcher to plain ink, then black, then the
  opening movie, with no frame of the text launcher. **Configure…** is gone;
  the launcher's **•••** now holds native **Display** (Game View and
  Resolution) and **Audio** menus, the same ones offered during play.
- **The menu A button.** It sent Return over the original menus, where a tap
  on an item already chooses it, and the name keypad has its own ENTER. The
  button is removed from all three layouts, so nothing covers the menus.
- **External displays.** The SDL 3.4.16 UIKit scene correction shared by the
  other SDL3 Pad ports (from CTRPad `7c11363622`) now patches SDL when CMake
  fetches it for iOS. SDL's scene delegate serves only the app's own scene, so
  an external display keeps the system's mirroring or extended desktop, and
  orientation and bounds come from the scene that owns the game window. The
  Simulator app started, rotated, and kept its framing with the patch; a
  physical external display has not been tested.
- **Lighting.** The game computes its own lighting in its software renderer
  (8 × 8 screen-aligned evaluation) and never uses a gamma ramp; the `L` line
  in `monte.cfg` is the last player slot. Comparing the static border in a
  raw 800 × 600 headless frame with the same pixels in an Original Frame
  screenshot gave per-channel differences of about 2.7 levels, darks slightly
  up and highlights slightly down, which is sampling blur at a 1.5× scale and
  not a brightness or gamma change.
