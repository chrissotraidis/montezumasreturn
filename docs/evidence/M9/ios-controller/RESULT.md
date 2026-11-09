# Controller input in the retail iOS app

The normal ARM64 app ran the original Temple from the pinned U.S. V1.29W
disc on an Apple M2 with Xcode 26.6 and the iOS 26.5 simulator runtime.
The test uses SDL's virtual controller API through LLDB. SDL sends its
regular device, axis, and button events; the installed app's controller
mapper delivers them to the original guest. No test code is installed in
the app, and the debugger does not write to the original game state.

The test requires the original Temple room `NGCAVE` with replay disabled.
It sends the left stick forward (`c8` in the original input trace), centers
it, then uses the right stick to turn (`cd`). It disconnects the controller
while turning and checks that the input clears. A newly attached virtual
controller sends the south face button (`1d`) and the original Max jumps.

| Simulator | Forward displacement | Right turn | Jump height | Disconnect |
| --- | ---: | ---: | ---: | --- |
| iPhone 17 Pro | 1.01 world units | 0.356 rad | 0.502 world units | Held scan cleared; the next controller jumped |
| iPad Air 11-inch (M4) | 2.18 world units | 0.356 rad | 0.502 world units | Held scan cleared; the next controller jumped |

On iPhone the right scan was last active at tick 755 and remained clear
through tick 774. On iPad the test saw it held at tick 646 immediately
before requesting disconnect and verified neutral input by tick 666.
The measured distances are the observed movement when the threshold was
first detected, not results from identical input timings.

Run on a booted test simulator with the app installed, the original ISO
already imported, and no other game session active:

```sh
./scripts/verify_ios_gamepad.py "$SIM_UDID" build/mobile/gamepad-check
```

The runner disables hardware joystick discovery only for this test process
so the virtual controller is selected. It checks the imported disc pin
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
The app uses its normal hardware discovery in other runs.
The app build is from `eafeff2`. Logs and machine-readable reports are
under `build/mobile/ios-gamepad-phone-01/` and `build/mobile/ios-gamepad-ipad-01/`.

This test covers the app's controller mapping and SDL connect/disconnect
path. Bluetooth and USB pairing, model-specific behavior, and haptics on
physical iPhone or iPad still need hardware.
