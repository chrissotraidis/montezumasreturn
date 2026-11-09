# Restore an earned retail save after reinstalling the iOS app

The iOS launcher now waits for the Files picker to confirm the saved
copy before it reports success. Cancelling reports `Save export cancelled`.
Either result removes the private temporary ZIP. This follows the
[Files picker delegate's export result](https://developer.apple.com/documentation/uikit/uidocumentpickerdelegate/documentpicker%28_%3Adidpickdocumentsat%3A%29?language=objc).

On a disposable iPad Air 11-inch (M4) Simulator (iOS 26.5, Xcode 26.6,
Apple M2), the normal installed app exported the original Temple finish
save from the audited iPad campaign. The test cancelled once, then saved
to **On My iPad** outside the game's container. The archive contained
only `player.lst` and `y_______.plr`, both byte-identical to the source.
Uninstall removed the old app container; the ZIP still matched. The new
installation had no game data or save files before the test imported
the original ISO and selected that external ZIP through Files.

The restored profile retained all 2,434 bytes, including the unlocked
stage index `1` for Cat Caves and the Temple best time of 437 seconds.
The original game opened the restored `player.lst` and `y_______.plr`
and displayed Temple's 20,700 high score, 7:17 best time, and available
**Boss Start**. Touch started that saved checkpoint, rather than opening
Cat Caves. The original campaign resumed in `PLACEX` with checkpoint
mode on, 6,700 points, seven treasures, and the saved clock at 359
seconds. The live trace recorded 1,490 original ticks after restore,
with replay off. No command-line level override was used. The save was
still byte-identical after play.

- Normal Simulator build UUID: `33ce83d1-8d19-32ea-9227-c22619cd2ebe`.
- Unsigned device build UUID: `63277e5f-59cc-3cd8-9763-28a60fbe10d7`.
- U.S. V1.29W ISO SHA-256:
  `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
- Retail save SHA-256:
  `d6871b2dd9aa4e62305d73a0d4bcb7f119c26e4636e8ba300eee0b4b5a348ab4`.

The touch plans are `scripts/ios_ui/ipad-export-saves.json` and
`scripts/ios_ui/ipad-import-saves.json`. Launch the normal app with
`xcrun simctl launch "$SIM_UDID" local.montezumas-return.native --launcher`
and run each plan with `scripts/ios_ui/run.py --udid "$SIM_UDID" --plan …`.
See the [touch driver instructions](../../../../scripts/ios_ui/README.md)
for the expected test setup. All 154 imported files matched the audited
extraction after the test. Physical hardware remains unverified.

Raw ZIP and profile audits, XCTest result paths, screenshots, and the
original game trace are under `build/mobile/ios-save-transfer-01/`.
