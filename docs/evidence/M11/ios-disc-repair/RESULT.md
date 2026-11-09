# Repairing an incomplete disc import on iPad Simulator

With `DATA/flingy.wpr` missing from a test import, the previous app
declared the disc ready, then failed to load the original Aztec Circus
level. The updated launcher checks all 154 expected files against the
sizes and SHA-256 digests generated from the locally audited disc. It
stops before starting the original engine and names the damaged or
missing file. The ISO and the existing import stamp format stay the same.

On a separately created iPad Air 11-inch (M4) Simulator (iOS 26.5,
Xcode 26.6, Apple M2), the installed app showed `DATA/flingy.wpr` and
offered to re-import the original disc. XCTest touched the candidate
`Montezuma.iso` in the app's Documents folder. The launcher reached
**Ready to play** and the next touch on **Play** started Aztec Circus in
the same process. The game rendered the original `FIVEJUMP` room and
advanced 1,655 original gameplay ticks with replay off.

The repaired disc matched the audited extraction on all 154 files.
The copied `MAX_____.plr` and `player.lst` were byte-identical before
and after repair and gameplay. An independent launch of the same build
on iPhone 17 Pro Simulator accepted its existing valid import and drew
two distinct Aztec Circus frames while the original simulation advanced
45 ticks. Its imported disc and existing saves also matched after the test.

The normal ARM64 Simulator build UUID was
`2712ae1d-cc5a-3b35-8b9c-05312e2198f6`. The unsigned ARM64 device build
also linked (`5bde2c50-eca9-3bd2-88f7-0ec7be5264fb`); it has not run on
physical hardware. The U.S. V1.29W input SHA-256 remained
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.

```sh
./scripts/build_ios.sh --simulator
./scripts/build_ios.sh --unsigned-device
python3 port/ios/tests/verify_import.py
# On the repair screen of a disposable iPad test instance:
./scripts/ios_ui/run.py --udid "$SIM_UDID" --plan scripts/ios_ui/ipad-repair-disc.json
```

The shared importer test also rejects a symlink and a one-byte change
that leaves the archive the same size. Its valid re-import restores the
exact original bytes. It separately verified that a cancelled import and
an unsupported ISO preserve the previous import.

Raw results, screenshots, profile hashes, and logs are in
`build/mobile/ios-disc-repair-01/`, with the iPhone regression in
`build/mobile/iphone-post-repair-01/`. The iPad XCTest result is in
`build/mobile/ui-driver/20261109T131423453480Z-C87239F9/touches.xcresult`.
