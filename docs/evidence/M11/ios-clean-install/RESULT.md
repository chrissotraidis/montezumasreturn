# Clean iOS build and first install

On Apple M2 with macOS 27.2 (26B123) and Xcode 26.6, a detached checkout
of `ddd1c8a` started with no `build/` or `local/` directory. Its only game
input was a copy of the U.S. V1.29W ISO, SHA-256
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
The build used the installed, pinned Ghidra 11.1.2 tool, exported a new
code map from the disc, and regenerated all 46 translation files. They
matched the existing translation byte for byte, as did the 154-file
disc manifest.

| Fresh app | Mach-O platform | ARM64 UUID |
| --- | --- | --- |
| Simulator | `IOSSIMULATOR` | `5f95a2fb-db65-32b1-a496-8d70c16d19b3` |
| Unsigned device SDK | `IOS` | `17cb34db-aa1f-39c4-a1ca-46f3d8f83e53` |

Both packages use the 26.5 SDK, target iOS 17.0 or later, declare iPhone
and iPad support, and contain all six current touch layouts byte for
byte. The Simulator package passed strict code signature verification.
The package audit checked every bundled file against the ISO and
all original file hashes; neither app contained a copy of any of them.
As a negative check, the audit rejected an original disc file renamed
to `renamed-file.txt` and planted in a scratch copy of the app.

The exact rebuilt Simulator executable was installed on a new iPhone
17 Pro Simulator running iOS 26.5 (23F77), with no imported data or
profile. **Choose ISO in Files** opened the native picker. Selecting
the supplied ISO under **On My iPhone** imported all 154 files, which
matched the fresh Mac extraction. **Play** ran the original opening
video. Touch entered player `Y`, selected the gold Temple icon, and
chose **Level Start** in the original menus. The game wrote
`Y_______.plr` (2,434 bytes) and `player.lst` in its private profile.
In the live campaign's `NGCAVE` room, a two-finger running jump held
original Move and Jump together for 15 ticks. Max rose 0.84 units and
moved 1.78 units to the airborne peak. Move stayed active for another
27 ticks after Jump released, and both keys were released afterward.
The executable and process stayed the same from import through the jump.

From a new checkout, supply the ISO under `ref/` and use the normal build
scripts with the installed prerequisites:

```sh
GHIDRA_HOME="$PINNED_GHIDRA" scripts/build_ios.sh --simulator
GHIDRA_HOME="$PINNED_GHIDRA" scripts/build_ios.sh --unsigned-device
```

Run [the package check](../../../../scripts/verify_ios_packages.py) as
shown in the [README](../../../../README.md), then install the Simulator
bundle, import the original ISO through Files, and start Temple. The
[device instructions](../../../../port/ios/README.md) cover signing
and physical installation. This unsigned build is evidence for the
device SDK target; no signed install or physical gameplay is claimed.

Private evidence: `build/mobile/repro-current/` contains both build
logs, the package audit, the fresh checkout, and the first-launch,
Files, player creation, and game screenshots and XCTest results.
