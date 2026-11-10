# Themed name keypad on iPhone and iPad

**iPad Simulator pass, 2026-11-09.** iPad Air 11-inch (M4), iPadOS
Simulator 26.5 (23F77), Apple M2. Used the normal app and the verified U.S.
V1.29W disc with an empty test profile. Set `RECOMP_KEYPAD=1` because the
Simulator can report a keyboard as attached.

The prior keypad was functional, but its tablet placement obscured some
of the original credits and its letters were small. The new keypad has
larger labels and warm borders that match the launcher. On iPad the
keypad now sits between the original name field and the credits.

XCTest tapped **Start Game** in landscape. The keypad appeared automatically.
**Close** returned to the gameplay controls while the original prompt
stayed open, and **Keys** reopened the keypad. The original game accepted
`MAX` and wrote `MAX*\r\n` in `player.lst` and a 2,434-byte
`MAX_____.plr`. The gameplay layout returned on the map; the controls
settings matched the baseline file byte for byte.

The same process chose Temple and the original **Level Start**. A Move
touch in live `t1` / `NGCAVE` held scan `c8` for 46 original game ticks,
then cleared it. Position changed from `(-16.340, 13.706, 176.749)`
to `(-16.340, 13.706, 173.770)`. The test restored the previous profile
and closed the Simulator game.

On iPhone 17 Pro Simulator, XCTest rotated from portrait to landscape and
back during the same original name prompt. Screenshots showed the keypad
in both orientations. The adjusted landscape spacing leaves the original
name field and credits visible. Back in portrait, touch entered and
submitted `Y`; the original game created `Y_______.plr` and the map
returned to the gameplay controls. Private iPhone results are in
`build/mobile/iphone-themed-keypad/`.

Reproduce with `ipad-first-player.json` and the
[touch test guide](../../../../scripts/ios_ui/README.md). Private results,
screenshots, and the campaign trace are in `build/mobile/ipad-first-player/`.
Both ARM64 packages passed the package audit, including all six bundled
layouts: Simulator `edd40252-0a1b-35f1-a41c-e1de3ef19578` and unsigned
Xcode device `23bab0eb-d2c3-30a2-8381-799e3c48ddb2`. Physical-device
testing is still pending.
