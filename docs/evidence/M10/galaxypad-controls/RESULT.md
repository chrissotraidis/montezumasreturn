# GalaxyPad controls on the Apple port

Reference: GalaxyPad source at `4db10c4c11e35958aae8da23b4d80fe6e5fe88e3`,
including its movement and aim split, face button colors, shoulder aliases,
and native three-dot menu. Montezuma binds those controls to the original
retail actions. Both sticks can send diagonals and return to neutral on
release. The original keyboard bindings and any saved controller profile
remain available.

The first visual pass kept the previous Montezuma anchors. The follow-up
uses GalaxyPad's landscape safe-area positions, separate circular D-pad,
flat stick fills, A/B/X/Y/Z cluster, pill-shaped +, and 55% opacity.
The yellow Wii tilt stick is visible here as Montezuma's Look control;
portrait adapts the same button set to the area below the game image.

The follow-up ran on the same iPhone 17 Pro and 13-inch iPad Simulators.
The iPhone had 14 original movement-and-jump ticks, followed by 27 forward
ticks after A released. Max rose 0.80 units and moved 2.61 units to the jump
peak. The iPad recorded 29 forward ticks, 12 turn ticks, 12 jump ticks and
12 punch ticks, and passed the native Controls menu and pause/resume flow.
Simulator UUID: `73f05f3b-b8dd-3726-98be-463cdbae3839`. Unsigned device
package UUID: `b5f6056b-0e04-31bf-ae74-95890264b8aa`. Screenshots, XCTest
results and traces are under `build/mobile/galaxy-reference-final-phone/`
and `build/mobile/galaxy-reference-final-ipad/`. The iPhone virtual
controller also delivered original glance down from LT and level view
from Y; see `build/mobile/galaxy-reference-controller.log`.

The final pass kept **Keys** available after dismissing the keypad at the
original name prompt, required a controller to return to neutral after an
interruption or layout edit, and processed keyboard releases even with
Command held. The checks for this revision were:

- On a fresh iPad Air 11-inch (M4) Simulator profile, the name keypad
  appeared, closed, and reopened with **Keys**. The original game saved
  `MAX_____.plr` and `player.lst`. From the original map, the same session
  entered Temple and recorded 44 forward ticks.
- On the iPhone SE (3rd generation) Simulator, XCTest played Temple in
  portrait, rotated to landscape, and returned to portrait. The original
  guest recorded three forward presses, two jumps, one punch, one turn,
  and two pauses. Both orientations showed the original pause menu.
- On the iPhone 17 Pro Simulator, a focus interruption cleared a held
  virtual right stick. The held stick stayed neutral after focus returned;
  a fresh stick press turned Max again. A W release carrying the Command
  modifier cleared forward movement. This test used SDL events and a virtual
  controller; the native menu touch run is documented above.
- The Simulator and unsigned device packages matched all six bundled
  layouts and the default controller profile. Both target iOS 17.0
  and exclude the disc payload. Simulator UUID:
  `3bccb0d7-09e9-337b-aa69-b99ebc0594c6`. Device UUID:
  `f5bf8252-0ec8-3fe2-ab08-f7cd41100775`.
- The rebuilt macOS app passed strict signature verification and the live
  Cocoa keyboard and mouse test. W moved Max, mouse motion turned him right
  by 0.052 radians and pitched down by 0.160 radians, and mouse and keyboard
  Punch released independently. Mac app UUID:
  `064016d2-a416-3e0b-8b40-11193c30899c`. The headless Temple regression
  observed 1,105 ticks, 1.079 radians of turning,
  2.690 units of movement, and a 0.693-unit jump. Restart returned to the
  opening spawn and the guest closed with its retail status 2. Headless UUID:
  `b9249f5d-1b5c-3e42-b466-eae42c9f3927`.

Private artifacts are under `build/mobile/galaxy-finalize/`, with the package
report at `build/mobile/galaxy-finalize-packages.json` and the Mac runs under
`build/native/galaxy-finalize-pointer-wide/` and
`build/native/galaxy-finalize-temple-rerun/`.

The earlier input and menu checks below document the build before the
visual layout correction.

Tests ran on an Apple M2, macOS 27.2.1, Xcode 26.6, and iOS 26.5 Simulator.
The base checkout was `ee6c69e` plus this input overlay. The U.S. retail
V1.29W disc SHA-256 was
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All captures and game-bearing packages are under ignored build directories.

- The iPhone 17 Pro Simulator ran the native menu in portrait and landscape,
  paused and resumed the original Temple, and opened the stop confirmation.
  The original guest recorded 14 ticks with forward and jump held together,
  then 27 forward ticks after jump released. Max rose 0.82 units and moved
  1.78 units to the jump peak. The independent XCTest plan and
  `verify_running_jump.py` passed. App UUID:
  `71c42f82-7ebf-390a-a02d-b8c94559e846`.
- The iPad Pro 13-inch (M5) Simulator opened the inline Touch and Controller
  settings and the button guide. The guest then recorded 28 forward ticks,
  13 right-turn ticks, 12 jump ticks, and 12 punch ticks. The same Temple
  session resumed after original Pause. App UUID:
  `71c42f82-7ebf-390a-a02d-b8c94559e846`.
- The iPad Pro 13-inch (M5) Simulator ran the virtual Xbox-style controller
  test: 41% left stick moved Max 1.08 units, the right stick turned 0.356
  radians and looked down, and A raised Max 0.50 units. Unplugging a held
  stick cleared input. After reconnect, Right Bumper and Right Trigger
  produced Jump and Kick together and released independently. The runner
  verified 154 imported files and unchanged saves. App UUID:
  `85a0052d-162e-3950-8bf6-2f215e6600ae`. The final iPhone Simulator
  build passed the same controller test.
- The final iPhone 17 Pro and iPad Pro 13-inch (M5) Simulator apps
  accepted SDL keyboard and mouse events during live Temple. W moved Max,
  relative mouse motion changed yaw and pitch without a held key, and
  keyboard Punch stayed held after releasing mouse Punch. Releasing both
  returned the guest to neutral. App UUID:
  `009bd670-d288-3329-a01a-97a1e3c37ee5`. The debugger can stall presentation;
  these runs verify original input and camera state, not frame timing.
- The final unsigned iOS ARM64 build and Simulator build passed
  `verify_ios_packages.py` with minimum iOS 17.0 and no bundled retail
  disc payload. The device binary UUID is
  `7fa3144a-e179-3e67-a95b-34c7f5043eac`.
- The final macOS app accepted Cocoa keyboard and mouse events in live
  Temple, including 0.054 radians of right turn and 0.223 radians of
  downward pitch. The keyboard and mouse Punch inputs released
  independently. The app exited through the original guest close path.
  App UUID: `db570466-af77-38fd-a1ab-a53efb19ed5a`.
- The final macOS Temple regression observed 1,110 original ticks, 1.067
  radians of turning, 2.724 units of movement, and a 0.707-unit jump.
  Restart returned to the opening spawn and the guest closed with retail
  status 2. Headless UUID: `9e53de48-0f42-3b89-8311-92b958026b6c`.

Private runs: `build/mobile/galaxy-phone-touch-menu/`,
`build/mobile/galaxy-ipad-touch-menu/`, `build/mobile/galaxy-ipad-pad/`,
`build/mobile/galaxy-phone-pad-final/`, `build/mobile/galaxy-{phone,ipad}-pointer-sampled/`,
`build/mobile/galaxy-package-check.log`,
`build/native/galaxy-mac-pointer-cocoa-final/`, and
`build/native/galaxy-temple-final-sequential/`.

On a test Simulator with a verified imported disc, run
`scripts/verify_ios_gamepad.py "$SIM_UDID" build/mobile/gamepad-check`
and `scripts/verify_apple_pointer.py --simulator "$SIM_UDID" build/mobile/pointer-check`.
The touch plans run through `scripts/ios_ui/run.py`. For the Cocoa test,
run `scripts/verify_apple_pointer.py --mac build/native/pointer-check` with
Accessibility access for the test process. Reproduce the original keyboard
baseline with `scripts/verify_temple.py build/native/temple-check`.

A signed physical iPhone or iPad install and wired/Bluetooth peripheral
checks remain pending. The Mac reports no connected devices or valid
development signing identities. There is no N64 ROM target yet.
