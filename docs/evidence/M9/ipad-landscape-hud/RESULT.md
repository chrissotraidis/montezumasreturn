# The original HUD and pause menu stay clear on iPad

On the 11-inch iPad Air Simulator, the old horizontal button row partly
covered the original score. The revised tablet layout puts Keys and Host
on the left and Pause and Enter on the right. The raised Move and Look
pads sit beside the original viewport, leaving both life icons clear.
Punch, Kick, and Jump share a row below the original pause text.

The normal ARM64 app ran live Temple gameplay on iOS 26.5 Simulator,
Xcode 26.6, and Apple M2. The gameplay and pause screenshots show the
entire HUD and menu clear on both the 11-inch Air (M4) and 13-inch Pro
(M5). XCTest pressed the relocated controls and the game trace recorded
forward `c8`, Jump `1d`, Punch `2a`, Look right `cd`, and Escape `01`.
Both runs entered the original Punch combat phase and resumed from the
original pause menu in the same process and Temple room. The original
154 disc files still matched the audit after each run.

| Simulated device | Forward movement | Jump rise | Camera turn |
| --- | ---: | ---: | ---: |
| iPad Air 11-inch (M4) | 1.79 units | 0.80 units | 0.43 rad |
| iPad Pro 13-inch (M5) | 1.74 units | 0.79 units | 0.38 rad |

The app binary UUID was `33ce83d1-8d19-32ea-9227-c22619cd2ebe`. The
Simulator and unsigned device builds copied the layout change without
relinking. The installed `keys.tablet.json` SHA-256 was
`f8164d7dcb5179494bf18b04b654187393ebd01aab2ca5ddb73dc59bf440972b`.
The ISO SHA-256 was
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.

To repeat, launch the normal app with the original disc imported and
Temple already running. The gestures use the coordinates of each iPad:

```sh
./scripts/ios_ui/run.py --udid "$AIR_UDID" --plan scripts/ios_ui/ipad-air-temple-hud.json
./scripts/ios_ui/run.py --udid "$PRO_UDID" --plan scripts/ios_ui/ipad-pro-temple-hud.json
```

Traces and screenshots are under `build/mobile/ipad-landscape-hud-01/`.
The 11-inch result is at
`build/mobile/ui-driver/20261109T135012905833Z-E713A275/touches.xcresult`;
the 13-inch result is at
`build/mobile/ui-driver/20261109T135225205275Z-843056DA/touches.xcresult`.
Physical safe areas and control reach remain unverified.
