# Native iPhone Simulator: retail Temple by touch

On Apple Silicon with Xcode 26.6 and the iPhone 17 Pro iOS 26.5 simulator,
the game imported the pinned U.S. V1.29W disc through the iOS Files picker
and ran the original code compiled ahead of time for ARM64.

- The importer checked the original ISO SHA-256
  `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
  The imported tree matched all 154 paths and digests in the Mac extraction.
- The original executable identified `D:` as a CDFS volume labelled
  `MONTEZUMA`. It opened and played `utopia1.smk` and the Temple movie
  `maxint2.smk` from the imported files. SDL opened its Core Audio output
  at 48 kHz, and the host initialized the MIDI soundfont.
- The original map opened Temple from a local default player. The game
  wrote its 2,434-byte `UTOPIA__.plr` into the app's writable Profile.
  A second run used the touch keypad to type `MAX`, delete and retype the
  last character, and submit. The original map showed `MAX` and the game
  wrote the 2,434-byte `MAX_____.plr` plus `MAX*\r\n` in `player.lst`.
- The game traced 1,708 original gameplay ticks in normal campaign mode
  with replay off. Touch turned the original camera by 1.189 radians,
  moved Max 3.40 world units, raised him 1.45 units in a jump, and opened
  the original pause screen. The host log recorded both key edges from
  the four touch controls.

Build: `scripts/build_ios.sh --simulator`. The local run logs, gameplay
CSV, and pause capture are under `build/mobile/iphone-temple/`. The
independent Smacker test decoded all 39 original clips on the simulator;
see `local/ios-ffmpeg-audit/simulator-decode.log`.

Separate launches with the original stage arguments opened all nine main
and nine bonus layouts on the same iPhone simulator. Each case advanced
at least 40 gameplay ticks with replay off and produced two distinct
original framebuffer images after entry. These are entry checks, not
earned stage finishes. The machine-readable result is in
`build/mobile/iphone-retail-levels/report.json`.

```sh
scripts/smoke_ios_levels.py "$SIM_UDID" build/mobile/iphone-retail-levels --seconds 55
```

The device build links for ARM64 iOS separately. This evidence does not
show a signed install or execution on physical hardware.
