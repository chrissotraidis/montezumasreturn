# iPhone and iPad setup, display, and saves

Build the mobile app with `scripts/build_ios.sh`. The app bundle does not
contain the Windows executable, WPR archives, videos, or the ISO. On the
first launch, tap **Choose ISO in Files** and select the original U.S.
retail V1.29W `.iso`. Use **Browse** in Files if you need to find Downloads,
iCloud Drive, local storage, or an external drive. If exactly one ISO is in
the game’s Files folder, the launcher shows its filename and offers
**Verify & Import ISO**. Use **Browse for another ISO** to pick a different file.
The app reads the selected ISO and leaves the original file where it was.

Once the launcher says **Disc verified**, tap **Start Game**. Use **Change
Disc** to select a replacement. If the app rejects a disc, **Choose Another
ISO** takes you straight back to Files. In the game, the three-dot **Menu**
pauses the action and releases held controls. **Resume** dismisses it.
The red **▶** (Start) button opens or closes the original Pause menu. In
landscape, **•••** sits at the top center on iPhone and in the upper-right
corner on iPad, as in Harkinian Pad. Start sits on the right side above the face
buttons. In portrait, both buttons sit at the top right of the control area.
When the original game asks for a player name, the touch keypad opens automatically if
no hardware keyboard is connected. **Keys** can also open it manually. Tap
the original menus, campaign map, and level options directly. The stick and
buttons return when you start or resume play, and they hide while **•••** is
open. They use the owner's [Harkinian Pad](https://github.com/chrissotraidis/harkinianpad)
N64 overlay: translucent dark buttons with white rims, a blue A, green B,
yellow C buttons, and a red ▶ for Start. The stick walks and turns, the C
buttons strafe and look, A jumps, B kicks, and Z punches (see
[the decision](../../docs/DECISIONS.md)). Connect a controller or
hardware keyboard and mouse to use the same bindings as on Mac. Choose
**••• → Controls → Always Show** to keep touch controls with hardware attached.
The stick, D-pad and Z sit on the left. A, B and the C buttons sit on the right.

On iPad, open **••• → Controls → Edit Layout**. Drag any arrow or the space
between arrows to move its whole group. Pinch or tap **Size −** or **Size +**
to resize all four directions together. The highlighted outline shows what
will move. Tap **Snap** to turn alignment guides on or off. **More** holds
layout and individual button options. **Done** saves and **Cancel** drops
unsaved edits. **Reset → Restore defaults** removes the saved layout.

The iPad defaults keep the controls near the lower corners. If you already
saved a layout, the game groups each complete set of four Harkinian arrows
around its average position when loading it. The other buttons stay where
you put them. Gameplay still accepts each arrow separately.

**Balanced** is the default for live play in each of the original
software modes: 320×200, 640×480, and 800×600.
On wide landscape screens, the scene takes up most of the display and
the side space gives your thumbs room. In portrait the touch controls
stay below the game. The original stone HUD panels (health and air,
treasure, score or bonus countdown, and spare hats) are cut from the
game's own frame and laid over the corners of the enlarged scene, or in
the band above it in portrait. Under **••• → Display**, **Original
Frame** shows the original borders and HUD, and on wide landscape
screens **Full Width** fills the screen with a closer crop. The view
changes at once and the app remembers it. Menus and movies keep their
original framing. With **Smooth Scaling** off (the default), a sharp-pixel shader keeps
every game pixel square and blends only the seam between two pixels.

**Resolution** chooses the size the original renderer draws at: Original
(320×200), Sharp (640×480, the iPhone default), or Sharpest (800×600, the
iPad default). Choose **••• → Display → Resolution** in the launcher, or **Resolution · next start** during play. The game reads it when it starts, so a
change made while playing offers to stop the game. The host writes the
choice to the `R` line of `monte.cfg` in the private profile, which
shadows the disc copy, the way the Windows autorun's Graphics button did.

With a controller connected, the touch controls hide; touching the screen
brings them back, and the next controller input hides them again. A
hardware keyboard also hides them. **KEYS** appears only at the player-name
prompt. In the original menus a tap on an item chooses it, and a tap between
items only moves the cursor, so no on-screen button covers the menus. The
controller's left stick drives that cursor, the D-pad steps
through items, **A** chooses and **B** goes back. The right stick and the
yellow Look stick steer the original mouse look, so the view stays where
you leave it; **Y** levels it.

Before starting the game, the launcher checks the contents of all 154
files in the private disc copy. If a file is missing or damaged, the
launcher names it and offers to re-import the original ISO. Re-importing
the disc keeps the separate player profiles and saves.

The importer requires the same complete ISO and SHA-256 as the macOS
build. It copies the ISO9660 directory tree into the app's private
`Library/Application Support/MontezumaReturn/Disc`, then publishes it only
after every file is written. A failed or cancelled import preserves the
previous disc. The imported copy is excluded from backup; the app can
recreate it from the owner's ISO. The original game sees the copy as a
case-insensitive, read-only `D:` drive with the `MONTEZUMA` label and
`CDFS` filesystem. The Windows software renderer reads `DATA` from that
copy. The host sends normal save and configuration writes to the
separate `Library/Application Support/MontezumaReturn/Profile` folder.
The profile remains the writable location even when the mod loader is off;
the imported disc is checked before and after automated level tests.
The iOS host stages each original `player.lst` and `.plr` write privately,
then flushes and replaces the file when the original game closes it. An
interrupted write leaves the previous file in place, and the next app
launch removes the uncommitted temporary file.

The launcher's **Manage** screen exports a ZIP containing the original
`player.lst` and its `.plr` saves. The launcher confirms success after
Files saves the ZIP. Keep it outside the game's own Files folder if you
plan to uninstall the app. Import the same ZIP to continue on
another installation. A matching player name takes the imported save;
other existing players and app settings are kept. For a Mac profile,
make a ZIP with those files at the archive root. On iOS, deleting the
imported game data leaves the player profiles in place.

The Files picker holds a security-scoped URL for the duration of the
coordinated ISO read. The archive importer does not accept paths, links,
or unrelated configuration files from a save ZIP. iOS uses this data
path rather than the macOS ISO mount; the native build still mounts the
original disc read-only as before.

To build the iPhone/iPad Release target with Xcode without signing, run:

```sh
./scripts/build_ios.sh --unsigned-device --xcode
```

It uses the generic iOS device destination and writes a separate build under
`build/mobile/unsigned-xcode-device/ios/Release/MontezumaReturn.app`. This
verifies the device build path but does not produce an app you can install on
a stock device.

To resume physical-device testing, configure an Apple Development signing
identity and provisioning profile for the app in Xcode. Connect an unlocked
iPhone or iPad with Developer Mode enabled and use its identifier from
`xcrun devicectl list devices`:

```sh
RECOMP_IOS_TEAM="$TEAM_ID" ./scripts/build_ios.sh --device
app=build/mobile/device/ios/Release/MontezumaReturn.app
codesign --verify --strict "$app"
xcrun devicectl device install app --device "$DEVICE_ID" "$app"
```

Use a fresh capture ID with the normal launcher to record the first
physical gameplay check:

```sh
run_id=$(python3 -c 'import uuid; print(uuid.uuid4().hex)')
capture="build/mobile/physical/$run_id"
mkdir -p "$capture"
xcrun devicectl device info details --device "$DEVICE_ID" \
  --json-output "$capture/device.json"
DEVICECTL_CHILD_MONTE_IOS_PROBE="$run_id" \
  xcrun devicectl device process launch --console --device "$DEVICE_ID" \
  local.montezumas-return.native 2>&1 | tee "$capture/console.log"
```

Close any previous game instance before the capture launch. Use Files to
import the original ISO if needed, then start Temple from the original
map. After Max lands, hold the upper part of **Move** for about a second,
release it, and wait at least two seconds. Capture the screen to document
the actual display and controls. Use **Menu → Stop Game… → Stop Game** to leave the
session, then copy its three private capture files:

```sh
for file in session.json campaign.csv presentation.csv; do
  xcrun devicectl device copy from --device "$DEVICE_ID" \
    --domain-type appDataContainer \
    --domain-identifier local.montezumas-return.native \
    --source "Library/Caches/MontezumaDeviceProbe/$run_id/$file" \
    --destination "$capture/$file"
done
python3 scripts/verify_ios_device_probe.py "$capture" --app "$app" \
  --run-id "$run_id" --console "$capture/console.log"
```

The capture records the actual binary UUID, model and OS version, live
original Temple ticks, movement, and renderer completions. The verifier
uses the app's shared uptime clock to require completed frames during
live Temple and during the Move hold or release. Keep the capture and the
exact signed app private. The verifier rejects Simulator
evidence by default. The unsigned device SDK build does not verify a
signed installation, and this first Temple check does not cover the
later physical performance, lifecycle, or campaign tests.

Each normal mobile build keeps its debug symbols in
`build/mobile/symbols/<build-uuid>/`. Keep that folder for each build you
install. For a Simulator crash, look for `MontezumaReturn-*.ips` under
`~/Library/Logs/DiagnosticReports/`. For a device crash, save the app's
report from [Xcode's device reports](https://developer.apple.com/documentation/xcode/adding-identifiable-symbol-names-to-a-crash-report).
Resolve the app's native frames against the exact build:

```sh
./scripts/ios_crash_symbols.py report /path/to/MontezumaReturn.ips
```

Keep raw reports and symbol bundles private. The report tool refuses to
use symbols from another build, including a different Simulator or device
binary with the same app version.

Run `python3 port/ios/tests/verify_import.py` from a prepared checkout to
compile the same importer with the macOS SDK and compare the resulting
154 files with the audited retail extraction. The test also checks
cancellation, rejection of an incorrect image, reimport, the save ZIP
round trip, and rejection of unsafe ZIP entries. On the iPhone simulator,
the original game successfully queried `D:` as `CDFS MONTEZUMA` and
opened its opening video from the imported `VIDEO` directory.
Run `python3 port/ios/tests/verify_atomic_save.py "$SIM_UDID"` to check
recovery after an interrupted save on a booted Apple Silicon simulator.

With the original disc imported and the game closed, run
`./scripts/verify_ios_gamepad.py "$SIM_UDID" build/mobile/gamepad-check`
to verify movement, turning, jumping, and unplugging a virtual controller
in the installed app. A physical controller is needed to check pairing and
haptics.

Use `./scripts/measure_ios_replay.py "$SIM_UDID" build/mobile/replay-check`
to measure the installed Simulator app through the full five-minute retail
Aztec Circus recording. The report keeps renderer completions, live audio
pulls, and process memory separate from physical-device performance.
