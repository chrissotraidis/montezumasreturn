# Montezuma's Return! for Apple Silicon

The U.S. English Windows retail software build, **V1.29W**, runs
natively on Apple Silicon. A [verified playthrough](docs/evidence/M7/campaign-chain/RESULT.md)
finished all nine original campaign stages from a fresh player profile
and played the complete finale. Supply the original game disc locally.
The build was tested on an Apple M2 with macOS 27.2.

The port recompiles the original executable ahead of time. The native host
handles Win32 services, DirectDraw presentation and input. The build turns
off the toolkit's runtime translation fallback; missing original code is a
visible failure. [The reference workflow](docs/GAME_BEHAVIOR.md) is separate
and exists to compare the port against the original.

On an Apple Silicon Mac with Xcode, Python 3.11+, CMake, Ninja, Rust, Bison 3,
7-Zip, and Ghidra 11.1.2 with a JDK 17:

1. Place the matching retail ISO at `ref/Montezuma's Return! (USA).iso`.
2. Run `scripts/doctor.sh`. Set `GHIDRA_HOME` if the Ghidra installation is
   outside `local/audit-tools/ghidra_11.1.2_PUBLIC`.
3. Run `scripts/build_native.sh`. The first build fetches the locked toolkit
   and creates the AOT translation locally. The build regenerates it when
   inputs such as the private code map or native adapter headers change.
   Use `--regenerate` to force a fresh translation.
4. From the repository directory, run `./scripts/run_native.py`. It launches
   `build/native/MontezumaReturn.app` with the original disc mounted read-only.
   At the map, select the gold Temple icon, then **Level Start**. Use the
   arrow keys to move and turn, Z and X to strafe, Left Control to jump,
   Space to kick, Left Shift to punch, and Escape for the pause menu.
   The game writes its saves under `local/native-profile/`.

For offscreen capture use `scripts/run_native.py --binary
build/native/recomp/recomp_headless`. Set `RECOMP_FRAMES`,
`RECOMP_MAX_FRAMES`, and `RECOMP_MAX_SECONDS` to control the run.

Run `scripts/verify_temple.py build/native/temple-check` to reproduce movement,
jump, restart, live game timing and shutdown. The
[coverage report](docs/TEST_MATRIX.md) distinguishes live gameplay, independent
level starts, and tests of the original save and completion code.

For the mobile development build, install the `aarch64-apple-ios-sim` Rust
target and run `./scripts/build_ios.sh --simulator`.
Install `build/mobile/simulator/ios/MontezumaReturn.app` on a booted iPhone
or iPad simulator. Tap **Choose ISO in Files** and select the original U.S.
V1.29W ISO. If the launcher finds one ISO in the app’s Files folder, tap
**Verify & Import ISO**. Once it says **Disc verified**, tap **Start Game**.
The three-dot menu holds settings, game data, and saves.
The [mobile import guide](port/ios/README.md) describes data and saves.
In the game, **Menu → Controls → Touch Controls → Always Show** keeps the
controls visible with a keyboard or controller. For automated Simulator
tests, the same override is available at launch:

```sh
SIMCTL_CHILD_RECOMP_KEYPAD=1 xcrun simctl launch "$SIM_UDID" local.montezumas-return.native
```

With the `aarch64-apple-ios` Rust target installed,
`./scripts/build_ios.sh --unsigned-device` builds for the device SDK.
Add `--xcode` to exercise the same Xcode project used for signed device builds
without a signing identity or a connected device.
For signing and installation, see the [device instructions](port/ios/README.md).
After building both packages, check their platforms, control layouts,
bundled support files, and separation from the original disc:

```sh
./scripts/verify_ios_packages.py \
  build/mobile/simulator/ios/MontezumaReturn.app \
  build/mobile/unsigned-device/ios/MontezumaReturn.app
```

For campaign verification, build the separate simulator test executable
with `./scripts/build_ios.sh --campaign-test`. Once the ISO is imported in
the simulator and the Mac campaign input audit is available locally, run:

```sh
./scripts/verify_ios_campaign.py "$SIM_UDID" build/mobile/campaign-check
```

The [iPhone Simulator campaign run](docs/evidence/M11/ios-simulator-campaign/RESULT.md)
finished the nine stages and the entire finale. The verifier sends
recorded keyboard inputs to the original game and requires every gameplay
tick and save to match the verified Mac run. It keeps its own profile and
leaves the touch app's profile in place.

The [local release review](docs/LEGAL_AND_RELEASE.md) explains which files
belong in private builds and how to audit the tracked source.
