# Clear life icons and pause text in iPhone landscape

The landscape Move and Look pads moved 38 points up. Punch moved onto
the bottom row with Kick and Jump. This leaves space below the Move pad
for the original life icons and places all three action buttons below
the original pause menu text. Portrait uses its existing layout.

On iPhone SE (3rd generation) Simulator, the game and pause screenshots
show both life icons, the top HUD, and the full `EXIT LEVEL` label clear
of the controls. The app went from portrait to landscape and back in the
same process and the original `NGCAVE` room. From the new positions, the
original engine recorded 1.61 world units of forward movement, a 0.38
radian camera turn, and the Punch combat phase. Jump still raised Max
0.80 world units in landscape, and Pause opened the original menu and
resumed play.

The iPhone 17 Pro Simulator repeat also shows both life icons and the
entire pause menu. Max moved 2.58 world units from the raised Move pad,
paused, resumed, and returned to portrait in the same process. Its
existing `MAX` save and player list stayed byte-identical. All 154
imported files matched the audited disc on both simulators after play.

The verified app was the standard ARM64 Simulator binary (UUID
`2712ae1d-cc5a-3b35-8b9c-05312e2198f6`) on Apple M2 with Xcode 26.6 and
iOS 26.5. The imported U.S. V1.29W ISO SHA-256 was
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Both incremental builds repackaged the changed JSON without relinking
and contained the same layout SHA-256:
`36d1a5bf652eeeda2448677cebd6a4379464f8255cd43ec5d667eabfbfd3c57f`.

With the original disc imported and live Temple already running, use the
plan for the specific Simulator:

```sh
./scripts/ios_ui/run.py --udid "$SE_UDID" --plan scripts/ios_ui/iphone-se-temple.json
./scripts/ios_ui/run.py --udid "$PRO_UDID" --plan scripts/ios_ui/iphone-temple-landscape-hud.json
```

Raw logs, traces, and screenshots are in
`build/mobile/iphone-landscape-lower-01/`. The SE XCTest result is at
`build/mobile/ui-driver/20261109T132832864177Z-16E2590E/touches.xcresult`.
The 17 Pro result is at
`build/mobile/ui-driver/20261109T133002956939Z-7E8E357A/touches.xcresult`.
The physical-device build is unsigned; touch and safe areas still need
validation on hardware.
