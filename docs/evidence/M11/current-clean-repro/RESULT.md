# Clean mobile rebuild and first launch

On 9 November 2026, a fresh checkout of `95f7662` built the ARM64 iOS
Simulator app from the pinned U.S. retail V1.29W ISO and no previously
generated game code. The ISO SHA-256 was
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Ghidra 11.1.2 reproduced the private code map byte for byte, and all 154
disc manifest entries matched the existing audited extraction.
The same checkout built the unsigned Release app with the iOS device SDK.
Package inspection passed for both clean builds; the device executable UUID
was `d409c984-9076-3e98-b5e5-5f67090ad2ca`.

The clean translation differed from the old incremental output in four of
its 46 generated files. The incremental build had kept C from before several
native replacement functions were added. `scripts/build_native.sh` now
checks the toolkit’s translation fingerprint, including the retail executable,
code map, translator binary, and recursively included adapter headers. An
ordinary `--mobile-prepare` regenerated the stale output. All 46 files then
matched the clean checkout byte for byte; the next mobile build reused them.
Changing only a header included by the configured adapter changed the cache
key. Restoring that header restored the original key.

On a fresh iPhone 17 Pro Simulator, the installed binary matched the clean
app (`054fe7b1-0308-32e9-8236-addca82e77cb`). A normal launch with an empty
profile opened Apple Files from the temple launcher. On this fresh Files
setup, Recents was empty. After the test switched to the Browse button’s
accessibility label, it selected the ISO from **On My iPhone** and reached
**Disc verified**. The same process accepted the original player name `Y`,
created the original 2,434-byte save, and started Temple from the original
campaign map. The runtime verifier saw 2,856 original `NGCAVE` ticks, 46
consecutive Move ticks, release, and 4,507 distinct completed window frames.
After **Stop Game**, all 154 imported files and the source ISO still matched.

The refined launcher presents a lone detected ISO by filename and puts
**Verify & Import ISO** first. **Browse for another ISO** remains available.
With the refined Simulator app (`8160ffd9-8081-34fc-8930-4b83e174ad03`),
`iphone-detected-import.json` verified both controls were reachable, tapped
the direct import, and opened the three-dot menu after **Disc verified**.
The selected ISO was unchanged and the private import matched all 154 files.
The same plan in landscape passed on an 11-inch iPad Air (M4) Simulator.
On another fresh iPhone 17 Pro Simulator, the same app found two ISO files
and left the choice to the player. `iphone-first-import.json` opened Apple
Files from the first item in the native three-dot menu, selected the original
image, and reached **Disc verified**. The source ISO and all 154 installed
files matched again. In that same app session, a new player entered Temple
and opened the original Pause screen from the first item in the three-dot
menu. Original Options, Back, Resume Game, touch movement, and Stop Game
all worked. The standalone importer regression also passed cancellation,
rejection, repair, and save transfer checks.
Both refined packages passed `scripts/verify_ios_packages.py`. The unsigned
Xcode device build UUID was `00fcb10d-dca9-3452-afa2-1381b0e39645`.

Private logs, XCTest attachments, and capture files are under
`build/mobile/current-clean-repro/`. This is Simulator evidence.
