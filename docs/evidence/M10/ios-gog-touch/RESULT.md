# Touch damage against Gog on iPhone Simulator

The normal ARM64 app ran the retail `T1X` alternate Temple layout on
iPhone 17 Pro in portrait (iOS 26.5 Simulator, Xcode 26.6, Apple M2,
workspace `fc98ce2`). The test opened the original gate by walking into
its button, crossed the threshold, strafed, backed up, then pressed
Kick while Jump was held. The game ran in `PLACEX` with the original
real-time clock and replay off.

Max was airborne with both original scans `1d` (Jump) and `39` (Kick)
held on each recorded hit, and kept all three lives.

| Run | Impact tick | Distance | Gog's health before and after |
| --- | ---: | ---: | --- |
| Route rehearsal | 2,442 | 1.09 | 10 → 8.95661736 |
| Checked-in one-kick plan | 2,291 | 1.10 | 10 → 9.36676311 |
| Same plan, fresh launch | 2,424 | 1.10 | 10 → 8.78856087 |

The verifier rejects runs in which the inputs trigger a kick but the
original boss takes no damage. Timing matters: one earlier run kicked
before Gog had come down far enough and the boss stayed at full health.
This test checks combat contact and damage; the full
boss defeat and exit are covered separately by the original
[campaign runs](../../M11/ios-simulator-campaign/RESULT.md).

The installed executable was the normal Simulator build (UUID
`33ce83d1-8d19-32ea-9227-c22619cd2ebe`). The U.S. V1.29W disc SHA-256 was
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All 154 imported files matched afterward and the existing profile was
byte-identical. No campaign save or unlock is earned in the alternate
layout. This result does not cover physical iPhone hardware.

To repeat, use the normal app with the disc already imported and close
the game on the selected iPhone 17 Pro Simulator. From the repo root:

```sh
bundle=local.montezumas-return.native
data=$(xcrun simctl get_app_container "$SIM_UDID" "$bundle" data)
scratch=$(mktemp -d "$data/tmp/monte-gog.XXXXXX")
out=$(mktemp -d "$PWD/build/mobile/temple-gog.XXXXXX")
SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wt1.wpr t1x' \
SIMCTL_CHILD_RECOMP_KEYPAD=1 SIMCTL_CHILD_RECOMP_CONTROLS_TRACE=1 \
SIMCTL_CHILD_SDL_EVENT_LOGGING=2 \
SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE="$scratch/campaign.csv" \
SIMCTL_CHILD_MONTE_ENTITY_TRACE="$scratch/entities.csv" \
SIMCTL_CHILD_MONTE_ENTITY_IDS=PLAYER,GOG \
xcrun simctl launch --stdout="$out/stdout.log" --stderr="$out/stderr.log" \
  "$SIM_UDID" "$bundle"
```

After the campaign trace shows `PLACEX` in state 3, run:

```sh
scripts/ios_ui/run.py --udid "$SIM_UDID" \
  --plan scripts/ios_ui/iphone-gog-air-kick.json --resume-stalled-runner
cp "$scratch/campaign.csv" "$scratch/entities.csv" "$out/"
python3 scripts/ios_ui/verify_gog_touch.py "$out"
```

Private logs and audits are in `build/mobile/ios-gog-touch/` under
`04/`, `06/`, and `07/`. Run `06/` includes screenshots before and after
the attack. XCTest bundles for the two checked-in plan runs:
`build/mobile/ui-driver/20261109T142153288691Z-7E8E357A/touches.xcresult`
and `build/mobile/ui-driver/20261109T142247562269Z-7E8E357A/touches.xcresult`.
