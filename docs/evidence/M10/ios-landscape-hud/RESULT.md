# Clear top HUD on iPhone in landscape

On the iPhone 17 Pro Simulator (iOS 26.5, Xcode 26.6, Apple M2), the
installed ARM64 retail app displayed the original Temple HUD with the
health and air meters, treasure count, and score clear of the four
menu buttons. Keys and Host were stacked on the left, and Pause and Enter
on the right. Both stacks started below the HUD; the game view and the
movement and look pads kept their size and position.

XCTest rotated the running app from portrait to landscape, captured the
HUD, and held the left movement pad. The retail trace recorded forward
scan `c8` for ticks 1,991–2,030 and Max moved 2.58 world units during the
hold. Two touches on the relocated Pause button sent Escape. The first
opened the original pause menu; the second returned to live Temple play.
The screenshots show the HUD before and after pause. The same process
returned to portrait and continued advancing the stage in `NGCAVE`.

The Simulator app used UUID `b703287f-7464-3966-a051-9f061b2241eb` and
the imported U.S. V1.29W ISO with SHA-256
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
The existing `MAX` profile retained SHA-256
`a44c9974bcbee210f19fdd4da5da4889c16e5db1f7c05b74f1c8a80c6a1c2d48`.
The raw SDL events, retail trace, process IDs, and three screenshots are
under `build/mobile/iphone-landscape-hud-01/`. The XCTest result is at
`build/mobile/ui-driver/20261109T124351073247Z-7E8E357A/touches.xcresult`.

To repeat, launch the normal app with the pinned ISO already imported.
Wait until Max can move in Temple, then run the touch plan:

```sh
SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wt1.wpr t1' SIMCTL_CHILD_RECOMP_KEYPAD=1 \
  xcrun simctl launch "$SIM_UDID" local.montezumas-return.native
./scripts/ios_ui/run.py --udid "$SIM_UDID" --plan scripts/ios_ui/iphone-temple-landscape-hud.json
```

The normal Simulator and unsigned device builds contained byte-identical
copies of the source layouts and default mapper under `controls/`. An
unsigned Xcode bundle probe also copied a JSON-only edit to `controls/`
without relinking its executable. Device signing and safe areas on
physical hardware remain unverified.
