# Earned retail campaign on iPhone Simulator

The original U.S. V1.29W campaign finished all nine stages from a fresh
player and played all 1,530 frames of `FINAL.SMK`. All 313,548 gameplay
ticks matched the macOS run, and each of the nine saves matched byte for
byte. The final profile recorded 279,200 points and 1:46:43 (6,403 seconds).

The private campaign verifier runs the same ahead-of-time ARM64 retail
game code as the touch app. This run used an Apple M2, macOS 27.2 (26B123),
Xcode 26.6 (17F113), and an iPhone 17 Pro Simulator running iOS 26.5.
`vtool` reports the verifier as `IOSSIMULATOR`, with SDK 26.5 and minimum
OS 17.0. `simctl spawn` runs it without opening a second playable window.

The verifier used the disc already imported by the app through Files.
It checked the U.S. V1.29W ISO stamp and all 154 file digests against the
audited extraction. The original disc SHA-256 is
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
It works in a separate test profile and leaves the app's profile untouched.

Each stage begins on the original campaign map. The engine receives the
recorded keyboard transitions from the [macOS campaign](../../M7/campaign-chain/RESULT.md)
and plays the original stage with replay disabled. The verifier records the
keys it delivered and reads the game state through the original exit. The
original menu creates the first player; each later stage reads the exact
save file the preceding simulator process wrote. The verifier requests a
normal close and checks that the original game exits without any
undeliverable calls. It compares the traces through each exit, omitting
only the host's elapsed wall time.

The first run verified Temple, Cat Caves, and Lair of the Lavalord.
Dragonfly Dungeon then exhausted the original Miles sample slots because
the verifier advanced the game faster than its offline mixer. The fixed
verifier advances both with the same pinned game clock. The second run
reaudited the first three stages and resumed from the Lair save the
simulator wrote. The timing change only applies to the private verifier;
the touch app uses live audio and real time.

| Stage | Original finish room | Gameplay ticks | Saved score | Saved seconds |
| --- | --- | ---: | ---: | ---: |
| Temple | `SEEYA` | 26,110 | 20,700 | 437 |
| Cat Caves | `ENDIT` | 33,808 | 48,400 | 732 |
| Lair of the Lavalord | `UNDONE` | 35,310 | 32,700 | 709 |
| Dragonfly Dungeon | `WATEND` | 42,496 | 34,000 | 1,000 |
| Monkey Madness | `GONER` | 33,325 | 16,100 | 716 |
| Aztec Circus | `ENDIT` | 42,030 | 24,500 | 731 |
| Spikes 'n' Skulls | `T2DOWN` | 39,328 | 21,500 | 862 |
| Rat Race | `RATEND` | 28,810 | 35,800 | 555 |
| Halls of Montezuma | `WSTART` | 32,331 | 45,500 | 661 |

The original game closed the finale and the last save reported completion
index 9. Final save SHA-256:
`bff0ab2adbadbd53b1dcb69c852b5f48fd8c0b0f1526babde9d0e6063264a9a7`.
Diagnostic binary SHA-256 before the audio fix:
`eb5781b5a72268d6e1b8135468a37be0d5b36b06f0fe8def5d0dc6618f8cdc40`;
after:
`0f44393cec72a58249cc628bcb6fec10ea004d70909f05848ad5ffc3c4d3b030`.

To reproduce with an ISO already imported in the simulator and the Mac
campaign evidence available locally:

```sh
./scripts/build_ios.sh --campaign-test
./scripts/verify_ios_campaign.py "$SIM_UDID" build/mobile/campaign-check
./scripts/verify_ios_campaign.py "$SIM_UDID" build/mobile/campaign-check --audit-only
```

The archived run is `build/mobile/campaign-ios-02/report.json`; its first
three stages link back to `build/mobile/campaign-ios-01/`.
`build/mobile/earned-campaign-ios-audit.json` is the independent audit
including the macOS comparison. The raw logs and game-bearing files stay
in `build/` outside version control.

The campaign build now compiles its disc reader with the app's own ISO
manifest. The verifier rejects a difference in either a gameplay tick or
any byte of a saved profile, during both a new run and an independent
audit. Both archived Simulator campaigns passed the stricter check, with
313,548 matching ticks and nine byte-identical saves per platform.
The rerun with the corrected translation finished all nine original stages
and all 1,530 finale frames. Its 313,548 ticks and nine saves again matched
macOS. The diagnostic executable UUID was
`23294df9-c781-3b24-8a3c-fb7c3d0940d6`. The report and the independent
audit are in `build/mobile/current-clean-repro/current-campaign/`.

A detached, clean checkout of `5aacdaf` rebuilt the Simulator app with
`scripts/build_ios.sh --simulator`, using the original ISO and the pinned
Ghidra installation. All 46 generated translation files matched the
original build byte for byte. The fresh ARM64 `IOSSIMULATOR` bundle passed
`codesign --verify --strict`.
No ISO, original Windows executable, WPR archive, or Smacker
movie was in the app bundle. The build log is
`build/mobile/ios-clean-rebuild.log`.

The separate [iPhone](../../M8/ios-simulator/RESULT.md) and
[iPad](../../M8/ios-simulator/IPAD_TEMPLE.md) app tests cover live touch and
background/resume. The campaign verifier does not measure live performance
or controller behavior, and physical iPhone and iPad testing remains open.
