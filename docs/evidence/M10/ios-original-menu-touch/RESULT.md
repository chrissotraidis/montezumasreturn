# Direct touch on the original main and pause menus

**iPhone Simulator pass, 2026-11-09.** iPhone 17 Pro, iOS Simulator 26.5
(23F77), Apple M2. Used the normal app, imported U.S. V1.29W disc, and a
fresh test profile. `RECOMP_KEYPAD=1` enabled the Simulator controls.

In the baseline, a tap on **Options** in the original main menu went
through the overlay but selected the previously highlighted **Start
Game**, returning to the map. The new build uses the original shared
menu loop for touch placement and waits for its hover check before sending
the click. Touch mode ends before the loop runs the selected action, and
nested menus enable it when they start checking the cursor. The original
game still decides which row was selected and runs its own callback.

The final build returned from the original map, opened **Options** at
the identical touch point, and returned through the original Back row.
It also opened **Controls** and **Player Menu** by touch and left them
with the original Escape action. The native three-dot menu and
Keys/Enter/Pause shortcuts remained available while the gameplay pads
were hidden.

The same process started Temple and entered the original Pause via the
three-dot menu. Direct taps opened **Options**, returned through its Back
row in the smaller gameplay viewport, and chose **Resume Game**.
The restored Move control held scan `c8` for 45 gameplay ticks in live
`t1` / `NGCAVE`, moved Max from `(-16.351, 13.703, 176.764)` to
`(-16.351, 13.703, 173.824)`, and cleared on release. The saved controls
settings matched the baseline. The previous disposable test profile
was restored afterward.

Reproduce with `iphone-original-menu.json` and
`iphone-original-pause.json` in the
[touch test guide](../../../../scripts/ios_ui/README.md). Private results,
screenshots, and the trace are under `build/mobile/ios-original-main-menu/`.
The ARM64 package audit passed for Simulator
`6e9aca92-8b36-36dd-bacf-bd5fc538c4ef` and unsigned Xcode device
`6277d6fb-48f7-3ef1-a6c0-5d7de3f9120e`. Physical devices were not used.
