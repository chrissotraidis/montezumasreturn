# Temple rocking slab on iPhone Simulator

The normal ARM64 app ran original Temple on iPhone 17 Pro in portrait
(iOS 26.5 Simulator, Xcode 26.6, Apple M2, workspace `d487bf4`). Starting
on the opening cave floor, screen touches aligned Max, jumped sideways
onto the first ledge, ran and jumped onto the rocking slab, and jumped to
the far ledge. The app stayed in the original `NGCAVE` room with its
normal real-time clock, replay off, and all three lives.

The original engine recorded forward and Jump together on ticks
2,425–2,483 and 2,948–2,987. Between jumps, the audit waited out the
initial coast and measured 6.56 seconds with no held keys. During that
interval Max moved 0.432 units vertically and his horizontal position
shifted 0.117 units. His height above the tilting slab's own plane varied
by less than 0.00014 units. He then came to rest on the far ledge at
`(-12.2123, 16.8264, 167.2810)`, close to the macOS route's landing at
`(-11.979, 16.788, 167.479)`. An earlier touch run rode the slab but
launched downhill and fell short; the verifier rejected that run even
though XCTest successfully sent its touches.

The normal app's binary UUID was `33ce83d1-8d19-32ea-9227-c22619cd2ebe`.
The U.S. V1.29W disc SHA-256 was
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All 154 imported files matched afterward and the existing profile was
byte-identical. Physical iPhone touch and timing are still unverified.

To repeat, use the normal Simulator build, with the disc imported and
the game closed on the selected iPhone 17 Pro Simulator. From the repo root:

```sh
bundle=local.montezumas-return.native
data=$(xcrun simctl get_app_container "$SIM_UDID" "$bundle" data)
scratch=$(mktemp -d "$data/tmp/monte-slab.XXXXXX")
out=$(mktemp -d "$PWD/build/mobile/temple-slab.XXXXXX")
SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wt1.wpr t1' \
SIMCTL_CHILD_RECOMP_KEYPAD=1 SIMCTL_CHILD_SDL_EVENT_LOGGING=2 \
SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE="$scratch/campaign.csv" \
SIMCTL_CHILD_MONTE_ENTITY_TRACE="$scratch/entities.csv" \
SIMCTL_CHILD_MONTE_ENTITY_IDS=PLAYER \
SIMCTL_CHILD_MONTE_ENTITY_ANONYMOUS_ROOM=NGCAVE SIMCTL_CHILD_MONTE_ENTITY_MATRIX=1 \
xcrun simctl launch --stdout="$out/stdout.log" --stderr="$out/stderr.log" \
  "$SIM_UDID" "$bundle"
```

Wait until `campaign.csv` shows `NGCAVE` past 12 stage seconds, with Max
settled on the opening floor. Then generate and run the touch plan:

```sh
python3 scripts/ios_ui/temple_slab_plan.py "$scratch/campaign.csv" > "$out/plan.json"
scripts/ios_ui/run.py --udid "$SIM_UDID" --plan "$out/plan.json" --resume-stalled-runner
cp "$scratch/campaign.csv" "$scratch/entities.csv" "$out/"
python3 scripts/ios_ui/verify_temple_slab.py "$out"
```

The slab runs on the game clock throughout XCTest startup. If the
startup time changes enough to put the dismount on the downswing, use
`--ride-seconds` to adjust the wait before the second jump and rerun.
Private logs, screenshots, and audit: `build/mobile/ios-rocking-slab/07/`.
XCTest bundle: `build/mobile/ui-driver/20261109T141302229506Z-7E8E357A/touches.xcresult`.
