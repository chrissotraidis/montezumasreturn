# Writable profile remains separate from the imported iOS disc

The iPad Simulator's disc copy contained one additional file,
`DATA/errfile.txt`. Every one of the 154 original disc files still matched
the audited U.S. V1.29W extraction. The original game produced the extra
log when `RECOMP_NO_MODS=1` skipped the writable profile overlay. This
was reproduced with the installed ARM64 iPad app before the fix. The
generated logs were moved to ignored evidence storage; the original
files were not edited.

The iOS host now initializes the same profile overlay with the mod
loader disabled. If there is no overlay, file mutations fail instead of
falling back to the imported game directory. Explicit `D:` writes remain
disallowed.

On the iPad Air 11-inch (M4) Simulator with iOS 26.5, Xcode 26.6 and Apple
M2, the fixed app (`56d8f4a3-41eb-3775-b9d3-69eff1fa7a92`) opened its
original `errfile.txt` in `Profile`, entered Temple with mods disabled,
and advanced 52 original gameplay ticks with two distinct frames. The
whole imported tree matched all 154 original files both before and after
the run. This isolated iPad app did not have any existing player saves.

The same app build repeated the no-mods test on iPhone 17 Pro Simulator
with 50 original ticks and two frames. The log went to `Profile` and all
154 imported files still matched. The existing `MAX` save and
`player.lst` were byte-identical before and after the test.

```sh
./scripts/build_ios.sh --simulator
./scripts/smoke_ios_levels.py "$SIM_UDID" build/mobile/disc-isolation-check \
  --case t1 --no-mods --seconds 65
```

The original ISO SHA-256 is
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Local evidence is under `build/mobile/ipad-disc-projection-before/` and
`build/mobile/ipad-no-mods-final-01/`, with the iPhone repeat under
`build/mobile/iphone-no-mods-final-01/`. The original disc and compiled
game files are excluded from version control.
