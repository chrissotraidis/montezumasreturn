# Live iPhone orientation changes

On the iPhone 17 Pro Simulator (iOS 26.5, Xcode 26.6, Apple M2), the
installed ARM64 retail app played Temple while the device rotated from
portrait to landscape and back. Both rotations kept the same process
and the same original room (`NGCAVE`). SDL reported drawables of
1206×2622, 2622×1206, and 1206×2622 in sequence. The original stage
continued advancing, and the app rendered the corresponding controls.

XCTest sent real UIKit touches relative to the app frame. SDL received
the expected coordinates, and the original DirectInput trace registered
forward scan `c8` for all three holds:

| Orientation | Original ticks holding forward | Max's displacement |
| --- | --- | ---: |
| Portrait | 3,110–3,144 | 2.87 world units |
| Landscape | 3,335–3,374 | 3.51 world units |
| Portrait again | 3,562–3,599 | 3.11 world units |

The windowed app used UUID `56d8f4a3-41eb-3775-b9d3-69eff1fa7a92`
(`bd6f586`) and the original U.S. V1.29W ISO with SHA-256
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Raw SDL events, gameplay traces, and screenshots are under
`build/mobile/iphone-rotation-xctest-01/`. The XCTest result is at
`build/mobile/ui-driver/20261109T123314711595Z-7E8E357A/touches.xcresult`.

To repeat, launch the normal app with the pinned disc already imported.
Wait for the Temple introduction and entry sequence to finish:

```sh
SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wt1.wpr t1' SIMCTL_CHILD_RECOMP_KEYPAD=1 \
  xcrun simctl launch "$SIM_UDID" local.montezumas-return.native
./scripts/ios_ui/run.py --udid "$SIM_UDID" --plan scripts/ios_ui/iphone-temple-rotation.json
```

This build's translucent landscape buttons partly covered the original
HUD. The [landscape follow-up](../ios-landscape-hud/RESULT.md) verifies
the corrected placement and live touch on Simulator. Safe areas and
input still need a check on physical iPhone hardware.
