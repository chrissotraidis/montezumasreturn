# Earned retail campaign on iPad Simulator

All nine main stages finished from a fresh test player in one verified
campaign chain. The original game played and closed all 1,530 frames of
`FINAL.SMK`. The independent audit matched all 313,548 gameplay ticks to
macOS, and all nine saves matched both macOS and the
[iPhone Simulator campaign](../ios-simulator-campaign/RESULT.md) byte for byte.
The final save recorded 279,200 points and 1:46:43 (6,403 seconds).

The private ARM64 campaign verifier used the same ahead-of-time retail
core as the iPhone and iPad apps. It ran on the iPad Air 11-inch (M4)
Simulator with iOS 26.5, Xcode 26.6 and an Apple M2. The test used the
disc already imported through Files, checked all 154 file digests, and
used its own writable profile. The original U.S. V1.29W ISO SHA-256 is
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.

Each process opened the original map, delivered the recorded keyboard
transitions to the original game with replay disabled, and required the
normal exit and save. The first process created the test player through
the original menu. Each later stage reopened the exact preceding iPad
Simulator save. The independent audit checks the delivered keys, retail
archives, original exit state, save handoffs, and shutdown; it then
compares every gameplay field except host elapsed time to the
[macOS campaign](../../M7/campaign-chain/RESULT.md).

All nine stages used one diagnostic binary, SHA-256
`fb869b4da800387c67f61e067e91a6a5987f7f6d2010875969392d4a4ac8c760`.
The original final save SHA-256 is
`bff0ab2adbadbd53b1dcb69c852b5f48fd8c0b0f1526babde9d0e6063264a9a7`.
The complete run is `build/mobile/campaign-ipad-final-01/report.json`;
`build/mobile/earned-campaign-ipad-audit.json` independently verifies the
full gameplay and save chain. The raw logs and game files stay outside Git.

The corrected-translation rerun also matched all 313,548 ticks, nine saves,
and 1,530 finale frames. The first iPad process was interrupted before
the first gameplay tick of Halls of Montezuma. The verifier reaudited the
eight completed stages and resumed from the exact Rat Race save on the
same iPad Simulator and the same diagnostic executable as before. Its
UUID `23294df9-c781-3b24-8a3c-fb7c3d0940d6` also matches the fresh iPhone
campaign. The independent report is
`build/mobile/current-clean-repro/current-campaign/ipad-finale-audit.json`.

```sh
./scripts/build_ios.sh --campaign-test
./scripts/verify_ios_campaign.py "$SIM_UDID" build/mobile/ipad-campaign-check --seconds 420
./scripts/verify_ios_campaign.py "$SIM_UDID" build/mobile/ipad-campaign-check --audit-only
```

Run with the normal iPad Simulator app installed, the pinned original ISO
imported, and the locally archived macOS campaign routes available. The
test uses a pinned game clock and an offscreen host. It does not measure
live performance or exercise the touch controls through the whole campaign.
The [normal app](../ios-simulator-levels/RESULT.md) and [iPad touch test](../../M8/ios-simulator/IPAD_TEMPLE.md)
provide separate rendering and touch evidence. Physical-device testing
remains open.
