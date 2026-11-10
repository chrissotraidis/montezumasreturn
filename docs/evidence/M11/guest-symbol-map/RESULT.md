# Generated guest symbols in the private Apple builds

The previous normal iOS app reached the original game, but startup reported
that it could not open `symbols.json` and that the runtime loader had failed.
The translator had generated the correct map; the native build wrapper left
it under `recomp/gen` and the bundle never received it. The package verifier
now fails when the map is missing, stale, or for a different retail executable.

The native wrapper stages the map for macOS. The iOS CMake target tracks the
generated JSON as a bundle resource and copies it into the app as a regular
file. The first iOS packaging attempt preserved a build-tree symlink instead;
codesign refused it. The corrected source path copies the file itself, so the
private bundle does not depend on the location of the translator workspace.

On Apple M2/macOS 27.2 the rebuilt ARM64 macOS app started with a private
profile, loaded the generated map, and accepted a local asset-only test fixture.
On iPhone 17 Pro Simulator, iOS 26.5 (23F77), the installed app loaded all 3,841
symbols and reported the pinned retail executable hash through the runtime's
read-only symbol API. The same process reached original Temple room `NGCAVE`
and advanced 48 live game ticks. Supplying the same fixture as both a core and
user search root did not load it on iOS. The runtime's iOS path excludes writable
plugin roots, dynamically loaded plugin binaries, and external scripts.

On the iPad Air 11-inch (M4) Simulator, the same installed build entered
Halls of Montezuma (`DROPIN`, 49 original ticks) and its bonus stage (`BA`,
41 ticks), with two distinct frames captured from each. The command was
`scripts/smoke_ios_levels.py "$SIM_UDID" build/mobile/symbol-map-runtime/ipad-endgame --case wood --case bonus8 --seconds 50`.
Neither process logged the earlier initialization failure. The verifier
checked the entire imported disc and preserved the test save files.

`scripts/build_native.sh`, `scripts/build_ios.sh --simulator`, and
`scripts/build_ios.sh --unsigned-device` built the three ARM64 packages.
`scripts/verify_ios_packages.py` rejected the pre-fix app and passed both
corrected mobile packages. They include the exact generated map and still
exclude the original ISO, executable and other disc files. The native app
contains no debugger requirement; LLDB was used privately to read the live
count and executable hash for this test.

- Simulator Mach-O UUID: `5190c61a-2220-39a2-9744-e09267bd3bd9`.
- Unsigned device Mach-O UUID: `3140e932-b43e-3bce-ba61-345270b3c5b3`.
- Symbol map SHA-256: `c14154efb0ac1511e0e3dc4c38578ab7f77e6b7fff6cc2987532a23e3a20ab82`.
- U.S. V1.29W ISO SHA-256: `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
- Retail `wmonte.exe` SHA-256: `14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b`.

Private logs, package metadata and the live trace are under
`build/mobile/symbol-map-runtime/`. No physical-device result is claimed.
