# Direct touch on the original campaign menus

**iPad Air 11-inch (M4) Simulator, iPadOS 26.5 (23F77), 2026-11-09.**
The regular app started from **Disc verified** with an empty test profile,
the verified U.S. V1.29W disc, and no guest startup override.
`RECOMP_KEYPAD=1` ensured touch controls stayed enabled on the Simulator.

In the previous build, tapping the map Back arrow at normalized window
coordinates `(0.898, 0.710)` sent two Look inputs and left the map open.
Hiding the gameplay group freed the target, but an initial absolute cursor
change alone could still click the previously highlighted Temple. The final
build positions the retail cursor and waits for the retail hover hit test
before issuing the touch press. The original map and submenu still choose
the target and handle the click.

The final build showed the unobstructed campaign map, opened Temple's
options, and returned to the map through the original Back arrow. It then
sent the same formerly blocked map tap at guest pixel `(594, 340)`; the
original **PLAYER: MAX** main menu opened. The three-dot host menu and the
menu keys remained available. The original **Start Game** reopened the map
in the same process; the original **Level Start** began Temple. In
`t1` / `NGCAVE`, Move held scan `c8` for 46 gameplay ticks and cleared
on release. The original position changed from
`(-16.350, 13.701, 176.601)` to `(-16.350, 13.701, 173.602)`. The
controls settings file remained byte identical to the baseline.

The same build passed on iPhone 17 Pro Simulator in portrait. The normal
first-player flow reached the map after rotating to landscape and back.
The map Back tap mapped to guest pixel `(593, 342)` and opened the original
**PLAYER: Y** main menu. The prior profiles were restored on both
disposable simulators after testing.

Private baseline and final screenshots, touch results, and logs are in
`build/mobile/ios-campaign-menu-input/`. Reproduce with
`ipad-campaign-menu.json` and the
[touch test guide](../../../../scripts/ios_ui/README.md).
Both ARM64 app packages passed inspection: Simulator
`950ec657-43f6-319a-914e-5dee6a9960e2` and unsigned Xcode device
`10dbc8b3-a436-327f-8a43-8dd1b2c4fcd8`. This does not verify a signed
installation on physical hardware.
