# Live save durability on iPhone Simulator

The original U.S. V1.29W game writes each profile file through Win32
`CreateFileA`, `WriteFile`, and `CloseHandle`. The macOS baseline showed
that it opens an existing file with `TRUNCATE_EXISTING` before writing
the replacement. The iOS host now writes `player.lst` and `.plr` to a
private temporary file instead. It flushes and publishes each file at
the final successful close. A failed write leaves the prior file alone,
and app startup discards abandoned temporary files. The guest controls
the original bytes and the order of its separate file writes.

On the iPhone 17 Pro Simulator (iOS 26.5, Xcode 26.6, Apple M2), the
fault test ran the same save writer in a native ARM64 simulator process.
It verified that a reported write failure preserved the existing bytes.
Then it killed the process after it flushed the replacement, before
close. The old save was still intact; the next process removed the
orphan. Subsequent successful writes persisted and reopened normally.

```sh
python3 port/ios/tests/verify_atomic_save.py "$SIM_UDID"
```

The original game also created a fresh player and earned Temple and
Cat Caves with the new writer, using the exact ISO imported through Files
(SHA-256 `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`).
Cat Caves reopened the exact Temple save. The independent audit matched
all 59,918 original gameplay ticks and both saves against the earlier
[macOS and simulator campaign evidence](../../M11/ios-simulator-campaign/RESULT.md).
The trace recorded seven atomic closes across those stages.

```sh
./scripts/build_ios.sh --campaign-test
./scripts/verify_ios_campaign.py "$SIM_UDID" build/mobile/save-recheck --through 2
./scripts/verify_ios_campaign.py "$SIM_UDID" build/mobile/save-recheck --audit-only
```

The normal touch app was updated in place on the same simulator. At launch
it removed a deliberately seeded temporary file and rendered Temple.
The existing `MAX` profile and `player.lst` both kept their original SHA-256
digests. The app smoke recorded 52 original gameplay ticks and two distinct
frames. No private campaign executable is required for this recovery.

Local evidence: `build/mobile/ios-atomic-save-interrupt.log` and
`build/mobile/ios-atomic-save-campaign-audit.json`, plus the normal app
test at `build/mobile/ios-atomic-save-app-check.log`. The device SDK build
links for ARM64 iOS; signed installation and physical-device tests remain open.
