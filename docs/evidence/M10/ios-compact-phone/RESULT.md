# Temple touch controls on iPhone SE Simulator

The standard ARM64 app played the original Temple on an iPhone SE
(3rd generation) Simulator with iOS 26.5, Xcode 26.6, and Apple M2.
XCTest worked with app frames of 375×667, 667×375, and 375×667 points
in sequence. The portrait status bar stayed above the original
game image, and SDL resolved the correct safe area and controls in
both orientations. The process and original `NGCAVE` room stayed the
same throughout the touch sequence.

| Orientation | Forward movement during the hold | Peak rise from the Jump press |
| --- | ---: | ---: |
| Portrait | 1.61 world units | 0.74 world units |
| Landscape | 1.60 world units | 0.79 world units |
| Portrait after rotation | 1.18 world units | — |

The original DirectInput trace recorded forward scan `c8`, Jump scan
`1d`, and Escape scan `01`. Escape opened the original pause menu in
each orientation. Across those two pauses, the wall clock advanced
1.220 and 1.252 seconds between gameplay ticks, while the original
stage clock advanced about 0.036 seconds each time. A second press on
the same button resumed play. An initial probe pressed landscape Jump
while Max was still falling off a ledge; the repeat pressed Jump before
Move on stable ground and produced the measured ascent above.

The top HUD remained readable. In compact landscape, the translucent
Move pad still partly overlaps the first life icon, and the Punch
button touches the right edge of the pause menu's `EXIT LEVEL` text.
These overlaps did not affect the tested controls. The
[landscape follow-up](../ios-landscape-lower-hud/RESULT.md) verifies the
revised placement. Physical-device safe areas and touch remain unverified.

The app build was `0531ba8` (UUID
`2712ae1d-cc5a-3b35-8b9c-05312e2198f6`). The private disc tree matched
all 154 files of the original U.S. V1.29W ISO, SHA-256
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`,
after the test. Logs, screenshots, and the retail trace are under
`build/mobile/iphone-compact-02/`. The XCTest result is at
`build/mobile/ui-driver/20261109T132340449738Z-16E2590E/touches.xcresult`.

To repeat, use a booted iPhone SE (3rd generation) Simulator with the
standard app installed and the original disc imported. Wait until the
Temple intro ends and Max has landed before running the plan:

```sh
SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wt1.wpr t1' SIMCTL_CHILD_RECOMP_KEYPAD=1 \
  xcrun simctl launch "$SIM_UDID" local.montezumas-return.native
./scripts/ios_ui/run.py --udid "$SIM_UDID" --plan scripts/ios_ui/iphone-se-temple.json
```
