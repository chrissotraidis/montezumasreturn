# Simulator touch tests

This driver uses XCTest to send real iOS touch gestures to a previously installed app. It builds an independent test runner with no application target or dependency. [XCUIApplication(bundleIdentifier:)](https://developer.apple.com/documentation/xcuiautomation/xcuiapplication/init%28bundleidentifier%3A%29) connects to the app already on the Simulator; the driver does not replace its executable or data. It does not use the game's input injection or require an instrumented build.

Use Xcode with an iOS Simulator runtime, XcodeGen, and Python 3. Boot a test Simulator and install the Simulator build once. Run from the repo root, with the exact UUID of that Simulator:

```sh
xcrun simctl install "$SIM_UDID" build/mobile/simulator/ios/MontezumaReturn.app
scripts/ios_ui/run.py --udid "$SIM_UDID" --plan scripts/ios_ui/ipad-open-disc-picker.json
```

The example opens the Files picker on an 11-inch iPad Air (M4) in landscape. It expects a fresh launcher with no imported disc or disc image waiting in Documents. The plan uses the launcher's accessibility identifiers; inspect the screenshots to verify the Files sheet.

On a test Simulator with no saved resolution preference, run `iphone-default-resolution.json` or `ipad-default-resolution.json`. Both open the launcher’s Display menu and check the selected renderer resolution for that device family. On an iPhone with its default resolution, `iphone-landscape-resolution.json` switches to 800 × 600 and back to 640 × 480, checking the selected option after each change without scrolling.

Use separate fresh iPhone 17 Pro Simulator installs for the two import paths.
On each, put the original disc in the app’s `Documents/Montezuma.iso` and
launch the app. `iphone-detected-import.json` checks the filename, imports
directly from the launcher, and opens the three-dot menu after verification.
For `iphone-first-import.json`, also put a synthetic `ZZ Unsupported.iso`
in Documents before launch. The plan opens Files directly from the menu
and chooses `Montezuma.iso` from the app’s folder on **On My iPhone**.

`ipad-repair-disc.json` uses the same iPad model. Start the installed app
on its repair screen with exactly one candidate, `Documents/Montezuma.iso`,
and set `SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wflingy.wpr flingy'` at launch.
The plan imports the disc and taps **Start Game** in the existing process. Use a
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

Plans that start the app can set a `launch_environment` dictionary. Use
`--launch-env NAME=VALUE` for a setting that depends on the machine, such as
an absolute trace path. Both forms require `relaunch: true` or its default.

| Action | Fields |
| --- | --- |
| `tap` | `x`, `y`, or an accessibility `label` |
| `hold` | `x`, `y`, `seconds` |
| `hold_pair` | `x`, `y`, `seconds` for the first finger; `second_x`, `second_y`, `second_offset`, `second_seconds` for the overlapping second finger |
| `drag` | `x`, `y`, `to_x`, `to_y`; `seconds` is the press time before moving |
| `wait` | `seconds`; with a `label`, wait for that accessibility element |
| `assert_visible` | `label` and `seconds`; require the element to fit in the app's viewport and be hittable without scrolling |
| `home` | Press the system Home button and verify the app leaves the foreground |
| `activate` | Bring the existing instance back to the foreground |
| `rotate` | `orientation`; wait for the app frame to adopt the requested shape |
| `screenshot` | Save a screen capture in the result bundle |

Use identifiers for native launcher and menu controls, and coordinates for the original SDL game controls. Actions run in sequence. A `hold_pair` action gives two Simulator touch paths separate press and release times. It uses XCTest's internal event record in the independent test runner; the game executable does not include the test helper. See the [Appium input events guide](https://github.com/appium/appium-xcuitest-driver/blob/master/docs/guides/input-events.md) for how XCTest represents overlapping contacts.

On a compact iPhone Simulator with an imported disc, set the maximum text size
with `xcrun simctl ui "$SIM_UDID" content_size accessibility-extra-extra-extra-large`,
launch to the normal launcher, and run `iphone-launcher-large-text.json`. It
requires **Start Game** to fit in both orientations without scrolling. Restore
the Simulator's previous text setting when the test is done.

For the first launch at the same text size, use an iPhone SE (3rd generation)
with an empty app container and run `iphone-launcher-large-text-fresh.json`.
After this plan opens Files, restart the app with the original ISO in
`Documents/Montezuma.iso` and no installed disc. The
`iphone-launcher-large-text-detected.json` plan checks that the filename,
import and browse buttons, and the three-dot menu all fit in both orientations.
It then imports the original disc and checks **Start Game** in landscape.

With the game running in Temple and Max on the ground, the
`iphone-temple-running-jump.json` and `ipad-temple-running-jump.json`
plans hold Move while pressing and releasing Jump. To verify the result,
launch with `SIMCTL_CHILD_RECOMP_CONTROLS_TRACE=1`,
`SIMCTL_CHILD_SDL_EVENT_LOGGING=2`, `SIMCTL_CHILD_RECOMP_KEYPAD=1`, and
`SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE` pointing to a writable path. Save that
trace as `campaign.csv` and the app's stderr as `stderr.log` in an evidence
directory, then run `python3 scripts/ios_ui/verify_running_jump.py "$OUTPUT"`.

`iphone-first-player.json` runs on iPhone 17 Pro in portrait, and
`ipad-first-player.json` runs on iPad Air 11-inch (M4) in landscape.
Use an isolated test install with the disc already imported and no player
profile. Launch at **Disc verified** with
`SIMCTL_CHILD_RECOMP_KEYPAD=1` so the Simulator acts as a touch device,
and set `SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE` to a writable CSV path. Both plans
start the original game and verify that the keypad appears automatically.
The iPad plan also closes and reopens it with **Keys** before naming. Check
the screenshots for the keypad, the unobstructed campaign map, and the
return to the gameplay controls in Temple.
The original game should create `player.lst` and the corresponding save
(`Y_______.plr` on iPhone or `MAX_____.plr` on iPad). The campaign trace
should record a Move input in live Temple gameplay.

`iphone-expanded-view.json` starts in live Temple on iPhone 17 Pro with
the default **Balanced** view. It checks **Start** in both orientations,
captures the original Pause menu, compares all three display choices,
and returns to Balanced. Use the campaign trace to check movement and
pause input, and the screenshots to compare the HUD and 3D view.

`iphone-controller-touch.json` expects live Temple on an iPhone 17 Pro
Simulator with a controller connected and **Always Show** off. It checks
the controller status, turns **Always Show** on, holds on-screen Move,
then restores the setting. Compare the three visibility screenshots and
check the original `c8` Move scan and release in the campaign trace.

`iphone-dragonfly-swim.json` starts the original Dragonfly Dungeon opening
on an iPhone 17 Pro Simulator with the disc already imported. It uses touch
to pitch upward, swim, refill air, and open the native Control Guide.

```sh
scripts/ios_ui/run.py --udid "$SIM_UDID" --plan scripts/ios_ui/iphone-dragonfly-swim.json \
  --launch-env "MONTE_CAMPAIGN_TRACE=$TRACE" --resume-stalled-runner
python3 scripts/ios_ui/verify_dragonfly_swim.py "$TRACE"
```

Run `ipad-campaign-menu.json` on the same iPad Simulator once the original
campaign map is open. It taps both original Back arrows and then starts
Temple through the original menus. With the same campaign trace settings,
check that the map tap passes the overlay, each Back returns to its parent
screen, and Move is accepted in live Temple.

For `iphone-temple-bonus.json` or `ipad-temple-bonus.json`, use a disposable
iPhone 17 Pro or 11-inch iPad Air (M4) Simulator install with the original
disc imported. Copy the original Temple completion
save from an audited campaign run into the test profile with its `Y*` player
list. In the test copy only, set byte `0x4c` to `1` to enable Bonus Round;
`scripts/audit_profile.py` can compare the two saves. Launch normally with
`SIMCTL_CHILD_RECOMP_KEYPAD=1` and `SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE` set to
a writable path. The plan starts the original bonus from the map, lets its
timer expire, and taps **No** on the original Restart prompt. Check the
last screenshot for the map and run `verify_bonus_round.py` on the trace
to confirm the 60-second timeout and that a second round did not start.
This tests the unlocked round without testing how the player earns the
unlock. Restore the test install's prior profile.

`iphone-original-menu.json` starts at the original main menu on iPhone 17 Pro
in portrait. To reach it, launch with an imported disc, enter the campaign
map, and tap its red Back arrow. The plan selects **Options**, **Controls**,
and **Player Menu** by touch. Check the screenshots for each original screen
and verify the gameplay pads stay clear of the menu items.

`iphone-original-pause.json` starts in live Temple on the same Simulator.
It opens the original Pause from the native three-dot menu, then taps
**Options**, **Back**, and **Resume Game** in the original UI.

`ipad-original-menu.json` starts at the original main menu on iPad Air
11-inch (M4) in landscape. It tests the same menu branches, starts Temple,
and opens and closes Options from Pause before resuming. For either
Simulator, launch with `SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE` set to a writable
path. Run `python3 scripts/ios_ui/verify_original_pause.py /path/to/campaign.csv`
to check continuity of the original Temple state, the paused clock, and
the movement and release after resuming.

The [Temple rocking slab check](../../docs/evidence/M10/ios-rocking-slab/RESULT.md)
uses an iPhone 17 Pro in portrait. `temple_slab_plan.py` reads the settled
opening pose to generate the first two setup touches. `verify_temple_slab.py`
then checks the jump onto the slab, the ride with no touches, and the landing
on the far ledge using the original game and model traces.

The [Gog air kick check](../../docs/evidence/M10/ios-gog-touch/RESULT.md)
uses the same iPhone in portrait. The plan walks through the original
gate and overlaps Jump with Kick. The audit requires a drop in Gog's
health during the original airborne attack.

`iphone-system-overlay.json` tests the original Temple on iPhone 17 Pro
in portrait. Start `-wt1.wpr t1` with `RECOMP_KEYPAD=1`, set a writable
`MONTE_CAMPAIGN_TRACE`, and set `SDL_IOS_HIDE_HOME_INDICATOR=0` for the test
process so the system accepts a single edge swipe. Wait until the trace
shows live gameplay in `NGCAVE` before starting the plan. Record
`(int)(boot_millis() - boot_guest_millis())` with LLDB before and after the
plan, detaching after each read. Pass the two offsets in milliseconds to
`python3 scripts/ios_ui/verify_system_overlay.py /path/to/campaign.csv
--clock-offsets BEFORE AFTER`. The original touch controls must work again
after the system and the in-game guide have both released focus.
For the renderer check, set `RECOMP_FRAME_TIMINGS` to a writable CSV path at
launch. Pass that CSV as `--presentation` and app stderr as `--presenter-log`.
The verifier checks that window frame completions pause and then recover
without a presenter fault.

`iphone-layout-editor.json` uses the same live Temple setup on a disposable
iPhone 17 Pro Simulator with the default portrait touch layout. The test
moves and saves Jump, so use an isolated test profile. Record the raw clock
offsets as above, then run `python3 scripts/ios_ui/verify_layout_editor.py
/path/to/campaign.csv /path/to/saved/keys.phone-portrait.json
--clock-offsets BEFORE AFTER`. It checks the hold across a Home Screen visit,
the saved layout, and the original Jump and Move inputs after **Done**.

With the original disc already imported, the iPad Temple plan checks walking and jumping with the built-in touch controls, then backgrounds and reactivates the same process. This diagnostic starts directly in the original Temple level. `RECOMP_KEYPAD` shows the built-in controls even when the Simulator reports an attached Mac keyboard. Wait for Temple to finish its opening sequence before running the plan.

```sh
SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wt1.wpr t1' SIMCTL_CHILD_RECOMP_KEYPAD=1 \
  xcrun simctl launch --terminate-running-process "$SIM_UDID" local.montezumas-return.native
scripts/ios_ui/run.py --udid "$SIM_UDID" --plan scripts/ios_ui/ipad-temple-lifecycle.json
```

The Harkinian Pad controls have their own plans: `iphone-harkinian-touch.json`
for iPhone 17 Pro and `ipad-harkinian-touch.json` for iPad Pro 13-inch (M5).
Launch Temple directly with the same `RECOMP_GUEST_ARGS` and `RECOMP_KEYPAD`
settings and a writable `MONTE_CAMPAIGN_TRACE` file. Wait for the opening movie to finish and for Max to land in NGCAVE before running the plan. Each plan walks with the stick, jumps with A,
opens **•••**, which should hide the gameplay controls, resumes, and pauses and
resumes with the red Start. The iPhone plan also strafes with C-right and
punches with Z in portrait. After the last touch, check the original key presses and releases with `python3 scripts/ios_ui/verify_harkinian_touch.py iphone /path/to/campaign.csv` (use `ipad` for the tablet plan). Earlier plans that tap GalaxyPad coordinates
describe the previous layout.

On Xcode 26.6 with the iOS 26.5 Simulator, the test runner on the development Mac sometimes stayed stopped when Xcode logged `DTServiceHubClient failed to bless service hub`. If that occurs, rerun with `--resume-stalled-runner`. It sends `SIGCONT` only when the Xcode log contains that error and the exact test-runner executable on the selected Simulator is stopped.

## Physical devices

Add `--device UDID --team TEAM` (or `RECOMP_IOS_TEAM`) instead of `--udid` to
run a plan on a connected, unlocked iPhone or iPad. The driver signs its test
runner for that device; the game must already be installed. Prefer coordinate
taps where XCTest's interruption check against other apps can swallow an
identifier tap. `xcrun devicectl device capture screenshot` records the screen
between plans.
