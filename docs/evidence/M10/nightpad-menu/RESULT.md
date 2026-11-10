# Nightpad-style Menu and controls

The owner's local Nightpad build (`93ac018`) supplied the reference:
a white ellipsis on a dark native UIKit button, grouped settings, a
touch-layout editor, and controller-aware control visibility. Montezuma
keeps its original Move, Look, Jump, Punch, Kick, Pause, and name-entry
mappings. The new touch artwork uses graphite directional pads and
green Jump, blue Punch, and red Kick. The touch hit areas and safe-area
layouts retain the previous gameplay geometry.

The launcher opens on normal app launches. Its native Menu reaches the
existing Files import and save operations, Configure, and Start Game.
The in-game Menu provides smooth scaling, touch editing and visibility,
controller status, master volume, and help. The menu and its help sheet
hold the original simulation and clear held inputs; the original Pause
button remains available. Menu stays available when gameplay controls
are hidden. Stop Game uses the original shutdown path.

| Check | Observed on Simulator |
| --- | --- |
| iPad Air 11-inch (M4), landscape | Opened the native launcher menu and used Start Game. The in-game menu held an original Temple frame across 11.161 wall-clock seconds while the original stage clock advanced 0.018 seconds. Always Show persisted, then the styled controls produced 14 original ticks with Move and Jump held together. |
| iPhone 17 Pro, portrait | The normal launch stayed at the launcher. Menu → Data & Saves → Game Data → Import Game Disc opened the actual iOS Files picker. Re-import matched all 154 original files and preserved the test player byte for byte. Start Game opened the original title, Always Show enabled the new touch controls, and the native Audio menu saved a 50% master-volume choice. |
| iPhone 17 Pro, final build | The native Pause action opened the original Pause screen, and the same action resumed play. The styled controls held Move and Jump together for 14 original ticks. Menu remained reachable after rotation to landscape. Stop Game reached the original `ExitProcess` path. |
| iPad Air 11-inch (M4), final build | Confirmed the white ellipsis beside Enter without obscuring the original HUD. An ordinary tap opened Menu and Stop Game used the original exit path. The separate synthetic simultaneous Move-and-Menu gesture did not open the menu and was not counted as a pass. |

The two simulators run iOS 26.5 under Xcode 26.6 on Apple M2. Both
normal packages build for ARM64, using the iOS and Simulator SDKs
respectively. The final package audit checked UUIDs
`f57225ad-9c6c-320b-8a3f-15757f8fa921` (Simulator) and
`a4857c82-40e7-38fd-885c-f12ff67ec7ed` (unsigned device).
The disc remains external; the pinned U.S. V1.29W image
SHA-256 is `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Physical device checks are still open.

The [phone Files plan](../../../../scripts/ios_ui/iphone-nightpad-import-menu.json)
expects the normal launcher. The
[phone game plan](../../../../scripts/ios_ui/iphone-nightpad-game-menu.json)
expects Temple after the opening fall and Always Show enabled. Its
last action stops the game through the native menu. The
[iPad controls plan](../../../../scripts/ios_ui/ipad-nightpad-menu.json)
expects live Temple, Always Show off, and the iPad in landscape.
Run either with the [touch driver](../../../../scripts/ios_ui/README.md).
Private build logs, screenshots, and test results are recorded under
`build/mobile/nightpad-menu/`.

## Menu clock and held input

A follow-up on the iPhone 17 Pro Simulator used the normal ARM64 app
(`c367e0cd-ae48-3a97-81e1-9676dccfcbad`) and the original Temple boss
arena. It paused the guest clock when UIKit opened Menu while retaining
wall time for host deadlines. This removed the delayed physics step
that an earlier build produced immediately after a long menu.

| UIKit surface | Wall time between game ticks | First resumed step | First three steps |
| --- | ---: | ---: | ---: |
| Menu | 31.007 s | 33 ms | 59 ms |
| Control Guide | 13.664 s | 21 ms | 47 ms |

An SDL virtual controller held Look during the native Menu opening.
SDL logged key-up before the test centered the stick. The original tick
that had already polled input finished with its prior scan; the next
poll and later ticks had no held Look. The same process accepted a
fresh touch Move after both surfaces closed. This proves controller
input release in Simulator; the earlier simultaneous touch attempt
still does not prove opening Menu while holding a finger on Move.

Run the [clock plan](../../../../scripts/ios_ui/iphone-native-menu-clock.json)
on iPhone 17 Pro portrait after the original arena starts
(`SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wt1.wpr t1x'`), with the touch layout
visible. Save the original campaign CSV and run
`python3 scripts/ios_ui/verify_menu_clock.py /path/to/campaign.csv`.
The archived controller run lengthened the first wait to leave time
for the virtual stick to center. Evidence and both package audits are
under `build/mobile/native-menu-pause/`.
