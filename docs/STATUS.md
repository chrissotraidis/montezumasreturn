# Current status

**M7 passed on macOS. The iPhone and iPad Simulator campaigns passed.
The game runs on a physical iPad Pro; iPhone hardware is the next check.**

## N64 ROM

Following [the N64 goal loop](N64_GOAL_LOOP.md). **N0–N3 pass in ares.**

- **Works:** the libdragon and Tiny3D toolchain, the ares harness
  ([N0](evidence/N0/toolchain-triangle/RESULT.md)), and Temple converted from
  the disc and drawn from an editor camera
  ([N1](evidence/N1/temple-convert/RESULT.md)). Max walks 11 connected
  Temple rooms with the decoded movement model, collision, force zones and
  the original camera, under 23 ms per frame
  ([N2](evidence/N2/temple-walk/RESULT.md)). Max keeps the original's
  position, velocity and facing on the opening fall, a jump sequence and
  walking routes; 58 of 125 segments of the whole recording pass
  ([N3](evidence/N3/max-segments/RESULT.md)).
- **Next unproven:** N4, Temple complete: objects from the room scripts
  (KIP animation, RAT and OAT decoding), pickups, doors, switches, enemies,
  damage, death and restart, HUD, sound, music and Controller Pak saves.
- **Working on:** N4. Static objects are drawn
  ([interim evidence](evidence/N4/objects-static/RESULT.md)); next are KIP
  playback (parser done in `src/formats/kip.py`) and object collision,
  starting with NGCAVE's slab.
  The slab (SLAB.OAT) is a scripted `Path`: `rocking_rotation` about X
  (amplitude 0.2, angular velocity 0.75) with a child about Z (0.25, 0.65),
  so its pose is a function of level time. Plan: export collision triangles
  per part in model space plus each instance's path; collide Max in the
  instance's local frame and use the surface velocity for friction; draw
  moving instances with per-frame matrices (two buffers). The rocking law
  is confirmed against the native entity trace (see N64_PHYSICS, "Scripted
  object paths"): the clock starts when Max first enters the slab's room.
  Temple uses five path types, nested through `child` blocks (`offset`
  children place a part): `rocking_rotation` (angle = centre +
  amplitude·sin θ), `uniform_rotation` (angle = θ), `linear_sin` (slide =
  amplitude·sin θ), `bounce` and `linear` (position moves at `velocity`
  between `range_low` and `range_high`). θ starts at `angular_position` and
  advances at `angular_velocity` while `on`; `end_stop` holds it at the
  range ends. `path:on FALSE` paths wait for a trigger (doors, lifts). The
  converter writes collision triangles per model and every path per
  instance (`objects.bin` v3). `n64/engine/bodies.c` (shared with the host
  simulator) runs the paths, collides Max with colliding bodies and reports
  surface velocity; `objects.c` draws moving instances each frame. Paths
  with `on FALSE` wait for triggers (step 6). The autopilot still cannot
  climb NGCAVE: it skips the slab waypoints and Max stops too quickly on the
  tilted slab (see N64_PHYSICS, "Scripted object paths").
- **Frame budget:** with objects and bodies, route A runs physics at 6.8 ms
- **Triggers (step 6, first part):** `n64/tools/mr64events.py` compiles
  every scripted object (438 in Temple, including `BODY_SUBOBJECTS` zones
  that ride their body) and their ENTER/EXIT/TRIGGER/counter/DEATH actions
  into `events.bin`; `n64/engine/events.c` (shared with the host
  simulator) fires zone entries and exits, delays, enable/disable, path
  on/off and direction, counter adds with count-matched actions, and points.
  With them, route B crosses ENTER's gate into DROP, then falls into DROP's
  open chute: falls and deaths are not handled yet (step 9). The N2 and N3
  ROMs keep the static world they were proven on; `n4_walk` uses objects
  and triggers. Not compiled yet: light intensity messages, actor
  `wake_up`, and `queue_add` (actor routines).
- **N4 final proof plan:** the native feedback driver already plays Temple
  routes (`scripts/fixtures/temple_*.py`; the M7 campaign chain finished
  Temple at SEEYA). Record a native completion run's positions and events
  (room, score, gates, pickups, kills, exit), drive the N64 autopilot along
  its path, and require the same events in the same order in ares. The
  route needs: rocking slab, ENTER buttons and eye gate, the FLEX eagle
  fight and bridge, the FALL skull hazard (avoid or die and respawn),
  Waterway floats, George, plates and timed gate, the boss and SEEYA.
  average and frames at 21.8 ms average, worst 33.39 ms (two NTSC fields).
  The N64 CPU is slow on float-heavy code, so keep per-substep work small:
  the collision sweep (3.6 ms per tick) and jump query (2 ms) are the next
  costs to cut if more is needed (see `MR64 profile` in the walk logs).
- **N4 order** (each step proven in ares before the next):
  1. Object models: VRX `ObjectBegin` parts with `ClumpBegin`/`Transform`
     hierarchies (58 in t1.wpr; `##NOCOLLIDE` marks parts without
     collision) converted like rooms, one batch list per part.
  2. KIP animation: text keys per part, each with a value and cubic
     coefficients per axis to the next key; rotations are quaternions.
     Sample at a fixed rate in the converter.
  3. Static objects from the RAT files (trees, statues, ramps) drawn in
     place, with collision for parts that collide.
  4. Moving bodies Max can stand on: NGCAVE's slab, FLEX's flexing platform,
     rockers and doors; then bumpers.
  5. Pickups (bananas, pearls, gems) and the treasure count.
  6. Triggers, switches, doors and level exit (`TYPE GAME` in SEEYA.RAT).
  7. Enemies (George, eagles, rats, monkey) from their OAT controllers.
  8. Sound effects (WAV → wav64) and music (XMIDI rendered at build time).
  9. HUD panels from main.wpr; damage, death, hats and restart.
  10. Controller Pak saves; the Temple completion run in ares.
- **Resume:** `scripts/n64/doctor.sh`, then `scripts/n64/check.sh`. The
  native reference needs `scripts/verify_native_replays.py build/n64/ref/t1-replay-1 --case t1`.

The [iPad feedback update](evidence/M13/ipad-feedback/RESULT.md) makes the
right stick and touch Look stick keep the view where you leave it, lets the
controller's left stick drive the original menu cursor, stops taps between
menu items from choosing one, shows KEYS only at the name prompt, hands the
screen between touch and controller, replaces the compact readout with the
original HUD panels, adds a ✓ Saved notice, and draws enlarged pixels with a
sharp-pixel filter. 800 × 600 is now the default on Mac and iPad.

The [detail and menu update](evidence/M13/detail-and-menus/RESULT.md) offers
the original renderer's 640×480 (now the default) and 800×600 modes beside
320×200, extends Balanced framing to them, and adds the app icon, a native
Mac three-dot menu and Game menu, and a Mac app that asks for the ISO and
mounts it itself. `padmint.json` builds the iPhone and iPad IPA or the Mac
app from the player's disc.

The [mobile display refinement](evidence/M10/balanced-mobile-view/RESULT.md)
makes Balanced the default in 320×200 gameplay, with less cropping on
wide phones and a compact readout of the original game state. Full Width
and Original Frame are available from the ellipsis. Start beneath it
opens the original Pause menu.
The [iPad touch layout](evidence/M10/ipad-thumb-layout/RESULT.md) puts Look
under the right thumb and keeps the middle of the scene clear.

The [GalaxyPad input update](evidence/M10/galaxypad-controls/RESULT.md)
adds the GalaxyPad face cluster, D-pad, flat sticks, and three-dot menu
to iPhone and iPad, with Xbox-style shoulder shortcuts and WASD and mouse
controls across the Apple hosts. The yellow stick looks in Montezuma.
The final checks covered both orientations on a compact iPhone Simulator
and closing and reopening the name keypad on a fresh iPad Simulator.
Existing evidence below records the earlier layouts and test builds.

The U.S. V1.29W port runs the original engine with no runtime translator.
It checks the supplied ISO, plays the two opening movies, renders the
original menus and Temple gameplay, and supports original input and audio.
A real-time controls run verified turning, movement, jumping, restart to the
Temple spawn, and guest shutdown. All nine main levels and nine bonus levels
render in independent startup probes. All six retail recordings run through
their recorded ticks; all 39 Smacker clips decode. A clean checkout rebuilt
the native app from the pinned disc.

- Launch: `scripts/run_native.py`. Build: `scripts/build_native.sh`.
- Controls regression: `scripts/verify_temple.py build/native/temple-check`.
- The [current clean Mac check](evidence/M6/current-clean-mac/RESULT.md)
  rebuilt the shared translation and verified original Temple controls,
  restart, shutdown, and byte-identical save creation and reload.
- Evidence: [Temple controls](evidence/M6/native-temple/RESULT.md) and
  [live timing](evidence/M6/live-timing/RESULT.md). The
  [earned campaign chain](evidence/M7/campaign-chain/RESULT.md) includes
  all nine original finishes, exact save handoffs through the original
  map, and all 1,530 frames of the original finale. The nine runs contain
  313,548 original gameplay ticks through their finish triggers.
- iOS: `scripts/build_ios.sh --simulator` builds the same
  [ahead-of-time core](PORT_ARCHITECTURE.md) for the simulator SDK. The
  [iPhone simulator run](evidence/M8/ios-simulator/RESULT.md) imported the
  original ISO through Files, played the opening movies, entered Temple
  from the original map, and verified movement, look, jump, and pause by touch.
  Touch naming created the original `MAX` profile. The
  [retail level-entry checks](evidence/M11/ios-simulator-levels/RESULT.md)
  passed all nine main and nine bonus stages in the normal iPhone and iPad
  simulator apps.
  Background and resume passed during live Temple play on both the
  iPhone and [iPad simulator](evidence/M8/ios-simulator/IPAD_TEMPLE.md).
  [System interruptions](evidence/M10/ios-system-overlay/RESULT.md) now hold
  the original guest clock through Control Center and an overlapping Home
  Screen interruption, then return control to the same game process. The
  window renderer stops taking frames while inactive and resumes without
  the previous drawable fault on iPhone Simulator.
  The [iPad landscape controls](evidence/M9/ipad-landscape-hud/RESULT.md)
  clear the original HUD and pause menu on 11-inch and 13-inch simulators.
  [iPhone orientation](evidence/M10/ios-orientation/RESULT.md) passed
  portrait, landscape, and return to portrait with working touch in one run.
  The [landscape buttons](evidence/M10/ios-landscape-hud/RESULT.md) now leave
  the original score, treasure count, and meters visible during play and pause.
  The [compact iPhone test](evidence/M10/ios-compact-phone/RESULT.md) verified
  live movement, jump, and pause in both orientations on iPhone SE Simulator.
  The [two-finger test](evidence/M10/ios-running-jump/RESULT.md) verified a
  running jump and independent finger releases on iPhone and iPad Simulator.
  The [Temple slab crossing](evidence/M10/ios-rocking-slab/RESULT.md) verified
  that touch can board and dismount an original moving platform on iPhone
  Simulator, with Max carried by the slab while the controls were released.
  The [Temple bonus check](evidence/M11/ios-temple-bonus/RESULT.md) reached the
  original countdown results from a disposable unlocked save on iPhone and
  iPad Simulator. It verified both touch choices on the original restart
  prompt on iPhone and returning to the map in landscape on iPad.
  The [Dragonfly swim check](evidence/M10/ios-dragonfly-touch/RESULT.md)
  verified touch aiming, propulsion, and a full air refill in the original
  pool. The three-dot menu's Control Guide explains the swim inputs.
  The [Gog combat check](evidence/M10/ios-gog-touch/RESULT.md) used touch
  to open his gate, line up a jump kick, and damage the original boss.
  The [Nightpad-style menu and controls](evidence/M10/nightpad-menu/RESULT.md)
  add a native three-dot menu, grouped settings, and refreshed touch
  controls. The Simulator checks cover native Files import on iPhone
  and the menu's pause, visibility setting, and running jump on iPad.
  [Edit Layout](evidence/M10/ios-layout-editor/RESULT.md) now holds the original
  game until Done. A moved and saved Jump button worked in live Temple after
  a Home Screen round trip.
  The [temple launcher and disc flow](evidence/M10/temple-launcher/RESULT.md)
  show verification and repair and preserve the installed disc and saves
  when a replacement is rejected. The [current launcher](evidence/M11/current-clean-repro/RESULT.md)
  offers one-tap import for a named ISO already in the app’s Files folder.
  The [touch-only first-player flow](evidence/M10/ios-auto-name-entry/RESULT.md)
  opens the keypad at the original name prompt, creates the original save,
  and restores the movement controls for the map and Temple.
  The [themed keypad check](evidence/M10/ios-themed-keypad/RESULT.md)
  covers the larger amber keys in both iPhone orientations and a full
  touch-only first start on iPad.
  The [campaign menu touch check](evidence/M10/ios-campaign-menu-touch/RESULT.md)
  verifies both original Back arrows, direct level selection, and the return
  of the gameplay controls in Temple.
  The [original main and pause menus](evidence/M10/ios-original-menu-touch/RESULT.md)
  accept direct taps in the original Options, Controls, and player screens.
  Resume returns to the same Temple session with Move working on iPhone
  and [iPad Simulator](evidence/M11/ipad-current-app/RESULT.md).
  The [large-text launcher check](evidence/M10/launcher-large-text/RESULT.md)
  verifies primary actions and the three-dot menu on a compact iPhone.
  The detected ISO, import button and Browse also fit at maximum text size.
  The [lower landscape layout](evidence/M10/ios-landscape-lower-hud/RESULT.md)
  also clears the life icons and full pause menu on iPhone SE and 17 Pro.
- The [iPhone](evidence/M11/ios-simulator-campaign/RESULT.md) and
  [iPad Simulator campaigns](evidence/M11/ipad-simulator-campaign/RESULT.md)
  finished all nine original stages and the entire finale. The private
  verifier matched all 313,548 macOS gameplay ticks and all nine save files.
  Both archived runs passed the stricter verifier. The fresh translation
  reruns also finished all nine stages and the finale on both Simulators.
- The iOS host now stages live retail save writes before replacing them.
  [Simulator save checks](evidence/M9/ios-save-durability/RESULT.md) preserved
  the previous save through a forced process kill and matched the original
  Temple-to-Cat Caves save handoff.
- The iOS host now frees idle rendering storage on a
  [UIKit memory warning](evidence/M9/ios-memory-warning/RESULT.md). On the
  iPhone Simulator, the same Temple process continued rendering and accepted
  touch movement after the warning.
- The [controller test](evidence/M9/ios-controller/RESULT.md) verified
  stick movement, turning, jumping, and release on disconnect in the
  installed iPhone and iPad Simulator app using SDL's virtual controller.
  On the current iPhone build, Always Show also let touch Move work with
  the controller still connected.
- The [live audio test](evidence/M9/ios-live-audio/RESULT.md) matched the
  Temple intro soundtrack to the original disc on both simulators. The
  game also played music and effects during Temple with no audio underruns.
- The [sustained replay test](evidence/M11/ios-sustained-replay/RESULT.md)
  ran the original five-minute Aztec Circus recording in both normal apps.
  All 9,486 game ticks matched, with no audio underruns or presenter faults.
- The [crash test](evidence/M9/ios-crash-diagnostics/RESULT.md) kept the guest
  register dump and produced native Apple reports for an abort and a
  memory fault. Both resolved to source lines with the archived build symbols.
- The [disc isolation test](evidence/M9/ios-disc-isolation/RESULT.md) confirmed
  the original game writes to its private profile even with mods disabled.
  The iPad Simulator's 154 imported files were unchanged after Temple ran.
- The [disc repair test](evidence/M11/ios-disc-repair/RESULT.md) restored a
  missing Aztec Circus archive through the iPad launcher and entered the
  original level. All 154 files matched and the saves were unchanged.
- The [save transfer test](evidence/M11/ios-save-transfer/RESULT.md) exported
  a retail save through Files, restored it after reinstall, and resumed
  the original Temple Boss Start with the saved score, treasure, and time.
- The [clean mobile rebuild](evidence/M11/ios-clean-install/RESULT.md) recreated
  both ARM64 packages from the supplied ISO, then imported it through Files
  and entered Temple from the original map on a fresh iPhone Simulator.
  The [current clean rebuild](evidence/M11/current-clean-repro/RESULT.md)
  found and fixed stale translated code in incremental builds, then verified
  a first launch and original Temple movement from the freshly generated app.
- The [runtime symbol map check](evidence/M11/guest-symbol-map/RESULT.md)
  verifies that private builds include the metadata generated with the game.
  iOS uses it to initialize diagnostics and limits executable extensions to
  plugins compiled into the app.
- `scripts/build_ios.sh --unsigned-device` builds the physical-device
  SDK target. The [Xcode device build](evidence/M8/xcode-device-build/RESULT.md)
  also builds the Release project used for signed installs, with signing off.
  The [device capture workflow](evidence/M8/device-probe/RESULT.md) records
  the installed executable's UUID and verifies renderer completions during
  the same live Temple and Move intervals. The capture passed on Simulator
  and rejects Simulator results when checking physical-device evidence.
  The Mac reports no devices in `xcrun devicectl list devices` and no valid
  code-signing identities in `security find-identity -v -p codesigning`.
  Resume with a connected device and Apple Development signing. Run
  `RECOMP_IOS_TEAM="$TEAM_ID" ./scripts/build_ios.sh --device`, then use the
  [device instructions](../port/ios/README.md) to install and capture Temple.
- The [local provenance audit](evidence/M12/local-provenance/RESULT.md)
  checks tracked history against the audited disc and verifies bundled
  mobile support files. The [release review](LEGAL_AND_RELEASE.md) records
  the build dependencies and the remaining publication questions.
