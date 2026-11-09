# Simulator touch tests

This driver uses XCTest to send real iOS touch gestures to a previously installed app. It builds an independent test runner with no application target or dependency. [XCUIApplication(bundleIdentifier:)](https://developer.apple.com/documentation/xcuiautomation/xcuiapplication/init%28bundleidentifier%3A%29) connects to the app already on the Simulator; the driver does not replace its executable or data. It does not use the game's input injection or require an instrumented build.

Use Xcode with an iOS Simulator runtime, XcodeGen, and Python 3. Boot a test Simulator and install the Simulator build once. Run from the repo root, with the exact UUID of that Simulator:

```sh
xcrun simctl install "$SIM_UDID" build/mobile/simulator/ios/MontezumaReturn.app
scripts/ios_ui/run.py --udid "$SIM_UDID" --plan scripts/ios_ui/ipad-open-disc-picker.json
```

The example opens the Files picker on an 11-inch iPad Air (M4) in landscape. It expects a fresh launcher with no imported disc or disc image waiting in Documents. Inspect the before and after screenshots; the test records the gestures and screenshots but does not assert on the contents of the images. For another device or launcher state, adjust the plan coordinates.

`ipad-repair-disc.json` uses the same iPad model. Start the installed app
on its repair screen with exactly one candidate, `Documents/Montezuma.iso`,
and set `SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wflingy.wpr flingy'` at launch.
The plan imports the disc and presses Play in the existing process. Use a
disposable Simulator for the damaged import; confirm its data container
belongs to that Simulator before altering the test copy.

`ipad-export-saves.json` checks cancellation and then saves an existing
profile to **On My iPad** through Files. Start the launcher with `--launcher`,
the original disc imported, and one `Documents/Montezuma.iso` candidate.
On a disposable reinstall, `ipad-import-saves.json` re-imports that ISO
and restores the saved ZIP from **On My iPad**. The import plan expects
the game's folder and one save ZIP at the top level of that location.

The driver prints the output directory under `build/mobile/ui-driver/`. It contains the plan, Xcode logs, and `touches.xcresult`. Export the screenshots with:

```sh
xcrun xcresulttool export attachments --path "$RUN_DIR/touches.xcresult" \
  --output-path "$RUN_DIR/attachments"
```

The JSON plan requires `bundle_id` and `actions`. Optional `orientation` accepts `landscapeLeft`, `landscapeRight`, or `portrait`; use landscape on iPad. `relaunch` defaults to true; set it to false to activate an already running instance. Coordinates are normalized within the app frame, with `(0, 0)` at its upper left. Each action may have a `name` for the test log.

| Action | Fields |
| --- | --- |
| `tap` | `x`, `y`, or an accessibility `label` |
| `hold` | `x`, `y`, `seconds` |
| `drag` | `x`, `y`, `to_x`, `to_y`; `seconds` is the press time before moving |
| `wait` | `seconds`; with a `label`, wait for that accessibility element |
| `home` | Press the system Home button and verify the app leaves the foreground |
| `activate` | Bring the existing instance back to the foreground |
| `rotate` | `orientation`; wait for the app frame to adopt the requested shape |
| `screenshot` | Save a screen capture in the result bundle |

Use coordinates for the SDL-drawn launcher and game, which do not expose accessibility labels for their controls. Gestures run in sequence; the runner does not drive simultaneous fingers.

With the original disc already imported, the iPad Temple plan checks walking and jumping with the built-in touch controls, then backgrounds and reactivates the same process. This diagnostic starts directly in the original Temple level. `RECOMP_KEYPAD` shows the built-in controls even when the Simulator reports an attached Mac keyboard. Wait for Temple to finish its opening sequence before running the plan.

```sh
SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wt1.wpr t1' SIMCTL_CHILD_RECOMP_KEYPAD=1 \
  xcrun simctl launch --terminate-running-process "$SIM_UDID" local.montezumas-return.native
scripts/ios_ui/run.py --udid "$SIM_UDID" --plan scripts/ios_ui/ipad-temple-lifecycle.json
```

On Xcode 26.6 with the iOS 26.5 Simulator, the test runner on the development Mac sometimes stayed stopped when Xcode logged `DTServiceHubClient failed to bless service hub`. If that occurs, rerun with `--resume-stalled-runner`. It sends `SIGCONT` only when the Xcode log contains that error and the exact test-runner executable on the selected Simulator is stopped.
