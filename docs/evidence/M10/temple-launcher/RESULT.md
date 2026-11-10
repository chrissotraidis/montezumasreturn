# Temple launcher and Files import

**Simulator pass, 2026-11-09.** Apple M2, macOS 27.2; iPad Air 11-inch (M4)
and iPhone 17 Pro, iOS/iPadOS Simulator 26.5 (23F77). The artwork is original
to the launcher; the original game and its data still come from the player's ISO.

The fresh launcher explains the supported U.S. retail V1.29W disc and opens
Apple Files directly. It can also import a named ISO from the game's own
Files folder. The launcher reports progress, offers a direct retry for a
rejected disc, and opens the original game after verification. The native
three-dot menu still provides game data, saves and settings.

On iPad, `ipad-open`, `ipad-files-retry`, and `ipad-bad-replacement` used
XCTest touches on the installed Simulator build. They opened and cancelled
Files, selected a synthetic unsupported `.iso`, opened Files directly from
**Choose Another ISO**, and selected the audited original in Files. A second
unsupported import through **Change Disc** kept the original disc directory
in place. All 154 installed file lengths and SHA-256 values, and both files in
the existing test profile, matched before and after the rejected replacement.

On the final iPad build, `ipad-art-repair` removed `DATA/flingy.wpr` only from
the disposable install. The UI named that exact archive, imported the detected
original ISO from Documents, and reached the original Aztec Circus in the same
process after **Start Game**. All 154 disc files and both profile files matched
again. The ready and progress screens rendered the bundled artwork. The native
save menu was also used in the preceding build to export an actual test profile
to Files, remove the local test profile, and reimport the archive. Both original
profile files were restored byte for byte.

On iPhone 17 Pro, `phone-fresh` and `phone-final` opened Files from the
portrait launcher and selected the original ISO. The same process showed
**Disc verified**, opened **Data & Saves → Game Data → Change Game Disc…**,
cancelled the replacement, rotated to landscape, and started the original
game. The test recorded the fresh, ready, and native menu views; the host
log recorded playback of `utopia1.smk` from the imported disc. All 154
installed file hashes still matched.

Source ISO SHA-256: `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Both ARM64 app builds passed `scripts/verify_ios_packages.py`. The final Simulator
UUID is `d3f836ad-f41b-3bd5-a664-215ba62951c2`; the unsigned device UUID is
`7b34710c-8354-3987-acde-7593196e3eaf`. Both contain the same six control
layouts and launcher artwork and no original disc payload. The standalone
`python3 port/ios/tests/verify_import.py` also passed cancellation, rejection,
repair, and save ZIP checks against the audited source disc. The macOS ARM64
app also rebuilt successfully with the updated launcher code.

Build with `scripts/build_ios.sh --simulator` and `scripts/build_ios.sh
--unsigned-device`. After installing the Simulator build, run
`scripts/ios_ui/run.py --udid "$SIM_UDID" --plan scripts/ios_ui/ipad-open-disc-picker.json`
for the fresh launcher and Files sheet; `ipad-repair-disc.json` covers repair
with the disposable setup described in the [test guide](../../../../scripts/ios_ui/README.md).
Private logs, screenshot attachments, and run-specific XCTest plans are in
`build/mobile/themed-launcher/`; save round trip artifacts are in
`build/mobile/native-menu-saves/`. Physical-device checks are deferred.
