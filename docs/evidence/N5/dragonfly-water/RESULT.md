# Dragonfly Dungeon factory admission and normal play

The complete 36-room WATER cartridge starts at the authored WENTER spawn. Its ordinary-input route passed HICHAIR, DRAIN, ARCH, BREATH and DOME, climbed the ZING rebound shaft to the first disc platter, returned to DOME and crossed TOWRITE to the WRITE bridge. It retained three lives and 1,000 points. The full-stage port collected the same two opening pearls as the [six-room diagnostic](../dragonfly-drain/RESULT.md). The native original collected five.

Host and ares MIPS matched every compared campaign field on all 4,068 rows with zero position error. All 1,484 sampled emitter and particle rows matched exactly, including 809 live-product records spanning all five emitters. The route presented 2,717 frames at 31.00 FPS with a 6,174,720-byte peak footprint in the 8 MiB configuration. Four completed framebuffer and AI audio captures, residency checks and audio counters passed. The normal little-endian cartridge also booted directly in ares, slid into HICHAIR and continued reporting live frames while idle in its pool. All binary tables in a separately rebuilt Temple control matched the previously verified canonical Temple assets.

## WRITE bubbles

A fresh native route reached the lower disc, disabled the current and returned to TOWRITE at tick 4,898. Five periodic factories gave 26 observed births and up to 16 simultaneous products. They started at velocity (0, 2, 0). Twenty-four products received 14.9–15.1 seconds of active updates. The shared pool uses the established 1,024-slot storage budget and reports exhaustion explicitly. Sixteen is an observed population. See the [native measurements](../dragonfly-bubbles/RESULT.md).

Read-only telemetry identified the bubble callback at guest address 0x465694. Running that original callback against controlled inputs verified two outputs. Below the authored upward speed it adds upward force equal to five times the body mass. A draw below 0.1 adds an independent signed impulse per authored warble axis, also scaled by mass. The WRITE actors have upward speed 1 and lateral warble (1, 0, 1). At mass 2, an isolated callback case produced upward force 10 and lateral impulse (−2, 0, 2). With upward speed 2, the same callback produced zero lift. The first neutral native product slowed from 2 to 1.70698249 on its first 24 ms update. Ten ordinary drag substeps predict 1.70698272.

The port uses the original 15-bit generator for the warble decision, draws all three axis values and retains each emitter's random state with its clock. Native gameplay also consumes randomness elsewhere, so individual native bubble paths can differ. Host/MIPS trajectory parity compares the cartridge's own stream.

## WATERX death light

The alternate three-room boss-entry cartridge uses the original DROPITX spawn and ordinary attacks against BIGMIKE. Two medium offspring and the generated light have separate event lineages. Their child factory definitions supply the six small swarm members and two additional medium-boss light lineages. Each boss variant compiles 11 production records; the three stationary dummy carriers own point-light children. An explicit model-part attachment is required before the converter accepts a generated enemy's animated bumper.

BIGMIKE died after combat. The diagnostic sampled BMLIGHT active at a fixed position throughout its observed fade, with interior fractions 0.736 and 0.016 before it reached zero. Host and MIPS matched all 2,340 campaign rows. The boss route presented 1,388 frames at 31.23 FPS with a 3,737,600-byte peak footprint. The observation period included one player death, and ended in BMIKESX at 2,500 points and two lives. This alternate route exercises the first boss split. It does not finish the swarm. The native original’s [boss-exit evidence](../dragonfly-bubbles/RESULT.md) includes the long-lived light and full fight.

## Reproduction and remaining work

Using an ignored output directory, the configured N64 SDK and the matching private native trace, run

```sh
bash scripts/n64/dragonfly_water.sh normal build/n64/dragonfly-water-test \
  build/native/dragonfly-write-reference/campaign.csv
bash scripts/n64/dragonfly_water.sh boss build/n64/dragonfly-waterx-test \
  build/native/dragonfly-bmlighter/campaign.csv
```

Generate the normal reference with the documented WRITE fixture and the alternate reference with the WATERX boss fixture on the [native evidence page](../dragonfly-bubbles/RESULT.md). Each command builds a live .n64 and an ordinary-input MIPS diagnostic, then checks its ending state, sampled data, framebuffers, audio and memory. WATERB also converts with its 36 authored rooms. Its alternate start has no playthrough result here.

## Swimming to the lower disc

The first normal route stopped on the WRITE bridge. Holding the same current strength throughout its box pinned the swimmer near the upper boundary at y=3.58. The retail force-field wrapper at 0x469418 scales both force and impulse by the linear distance falloff from the transformed center. An isolated execution of that wrapper with radius 21 and upward acceleration 20 returned 20 at the center, 13.333334 at distance 7, 10 at distance 10.5, and zero at and beyond 21. The WATER export now preserves both authored directional profiles in WRITE and DIVE. Other stage exports retain their prior format.

Starting at WENTER with ordinary controls, the cartridge collected the ZING disc, swam down through WRITE to the lower disc at 99.67 seconds, and resurfaced at 109.71 seconds. Guest inventory samples first showed one disc at tick 3,061 and two at tick 4,411. The player finished at y=5.24 with three lives, 1,000 points and 0.502 health. All 4,655 replay state rows matched the host with zero position error. All 1,758 sampled emitter and particle rows matched, including 983 live products. The replay presented 3,304 frames at 30.11 FPS, peaked at 6,203,392 bytes in the 8 MiB configuration and passed four audio/video capture checks with zero underruns or clipped samples.

A separate host-only continuation then jumped from the water onto the west ledge and walked back to TOWRITE at 118.64 seconds with three lives. The native reference returned with both discs at 117.60 seconds with three lives, 2,500 points and 0.242 health. The cartridge's bridge-return replay still needs a completed emulator run.

To replay the verified two-disc cartridge endpoint, run

```sh
bash scripts/n64/dragonfly_water.sh discs build/n64/dragonfly-two-discs \
  build/native/dragonfly-write-reference/campaign.csv
```

The `bridge` mode uses the same reference and performs the additional ledge jump and return. The cartridge key routes, opening pearl fidelity, complete boss swarm, normal stage exit and physical-console play remain open.


## Normal boss entry on the host simulator

A continuous host controller recording played from WENTER through both disc sockets, both octopus keys and the fan shaft to the normal BMIKES encounter. The first NICKPIT and STATUES visits earned the keys. No level jump, inventory grant or save restore was used. This recording targets the full WATER layout. The earlier WATERX boss-split check starts in its alternate, three-room layout.

* At HICHAIR, inventory followed 0 → 1 → 2 → 1 → 0 discs. Both installed discs persisted through the pool respawn, and the two working lifts carried Max to TSQUARE at 228.31 seconds. The native campaign reached TSQUARE at 230.80 seconds.
* At NICKPIT, the previous collision export put the PITWALK and PITJUMP faces about 17.75 units above their visible models. Using the authored row-vector basis for these two models places the walkway under Max at standing y=36.326. The native reference held y=36.33 throughout the crossing. The key triggered both path motions, and the character dropped onto the pit floor. Both guard death messages incremented PITCOUNT. In the native recording the floor moved 2.03 seconds after the second guard's health reached zero, matching its authored delay of two seconds. The host floor returned Max to the doorway. The west recording ended back in TSQUARE at 354.89 seconds with one key, 6,500 points and two lives.
* From TSQUARE the host swam through the pipe, moved the original GUN block up the ramp and jumped across the NJ pads to TOKEY1. The east key activated both STATUES guards. Their deaths advanced NKCOUNT and reopened the exit. The return route crossed NJ and CIRCA, climbed through SNICK and VENT and reentered DIVE. The two earned keys opened the DIVE sockets in sequence. The fan carried Max to the upper bridge, then he passed through DROPIT and landed in BMIKES at 708.47 seconds.
* The boss-entry recording ended with 25,000 points, 25 treasures, one life and 0.08 health. The 41,841 input ticks produced 41,842 state rows and key stock 0 → 1 → 2 → 1 → 0. Its input SHA-256 is `77a6f216aeb1c4d272b4ec9963cabd390e06ffe6fb6c744b6d5c357f8e42e7bd`. The shorter west recording has 19,730 input ticks and SHA-256 `eda8dfac15878d244fc60e7721986a0a43d193d8d6ec177e8dc383e1e212712b`.

Use the private normal WRITE timing reference from the two-disc check. The host uses its normal 16 ms interval after that recording ends. These commands stop after host verification and produce an input recording for a later cartridge replay.

```sh
bash scripts/n64/dragonfly_water.sh host-west build/n64/dragonfly-host-west \
  build/native/dragonfly-write-reference/campaign.csv
bash scripts/n64/dragonfly_water.sh host-arena build/n64/dragonfly-host-arena \
  build/native/dragonfly-write-reference/campaign.csv
```

The longer host recording lost its second life in GUN. The native campaign carried two lives into BMIKES. A separate host attempt at combat exhausted its last life in the arena. Normal boss victory, long-route cartridge parity, stage exit and console testing remain open.

## Complete normal and alternate host routes

The normal controller recording reaches WATEND from WENTER after both disc sockets, both key sockets and nine confirmed enemy defeats. The alternate starts at DROPITX and finishes the same encounter at WATENDX. The recorder observes zero health separately for BIGMIKE, both medium enemies and each of the six small enemies. The original exit door rises before Max enters the finish zone.

Generated enemies previously lacked bindings to their authored animations. A medium enemy could stay in its hit reaction while later strikes made contact without dealing damage. Exporting the factory products gives each generated enemy its own pose clock. Full WATER now uses 30 shared clips and 46 instance bindings. The 41,842 prior normal arena-entry states remained identical in a control replay after this change.

| Layout | Controller updates | Last state | Score | Treasure | Lives | Deaths | Health | Stage seconds |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| WATER | 46,729 | WATEND, complete | 32,500 | 24 | 1 | 2 | 0.4 | 786.639282 |
| WATERX | 3,408 | WATENDX, complete | 2,500 | 0 | 2 | 1 | 0.8 | 61.543457 |

The normal input SHA-256 is `67c9af78814e7668a2e176eed973bc56b52b290c88fe7b8a908c9cf153abfd19`. The alternate input SHA-256 is `fcc290f0d977806707ca8d2852de809cd16fd7e8a4dd85cb621654341fbc496b`. The original native normal playthrough reached WATEND at 1,000.50 seconds with 31,000 points, 27 treasures, one life and 0.5 health. The host route uses its own controller inputs.

From the repository root with a prepared private toolchain, generate each reference recording and build its individual cartridges:

```sh
bash scripts/n64/dragonfly_water.sh host-finish build/n64/dragonfly-normal-host build/native/dragonfly-write-reference/campaign.csv
bash scripts/n64/dragonfly_water.sh host-swarm build/n64/dragonfly-alt-host build/native/dragonfly-bmlighter/campaign.csv
bash scripts/n64/dragonfly_cartridge.sh build normal build/n64/dragonfly-normal-host build/n64/dragonfly-normal-cart
bash scripts/n64/dragonfly_cartridge.sh build alternate build/n64/dragonfly-alt-host build/n64/dragonfly-alt-cart
```

Each build writes a playable controller-driven `.n64`, a big-endian equivalent, SHA-256 hashes and a separate replay cartridge. Both render the retail gameplay HUD. The replay retains each state for post-run comparison and four frame/audio windows. For a coordinated ares run, use the matching layout in the final verifier:

```sh
python3 scripts/n64/run_ares.py build/n64/dragonfly-normal-cart/route.z64 build/n64/dragonfly-normal-cart/ares --audio SDL --timeout 2400
bash scripts/n64/dragonfly_cartridge.sh verify normal build/n64/dragonfly-normal-host build/n64/dragonfly-normal-cart
python3 scripts/n64/run_ares.py build/n64/dragonfly-alt-cart/route.z64 build/n64/dragonfly-alt-cart/ares --audio SDL --timeout 900
bash scripts/n64/dragonfly_cartridge.sh verify alternate build/n64/dragonfly-alt-host build/n64/dragonfly-alt-cart
```

The normal capture windows fall in WENTER, HICHAIR, PLUP and WATEND. The alternate samples DROPITX, two different points in the BMIKESX fight and WATENDX. The guest requires all nine defeat bits and the original finish event. The host comparisons require all 46,730 or 3,409 states, including the initial state. These builds still need their completed emulator checks and physical-console testing.

## Completed cartridge routes

The 8 MiB ares runs used the SHA-verified route cartridges and independent host traces above. Both reached the original exit with all nine enemy defeat bits set. Normal Dragonfly adds the seventh verified default campaign exit. The alternate run starts at DROPITX. Its earned campaign entry is still open.

| Route | Matching host/cartridge states | Exit | Presented frames | Average fps | Peak footprint | Stereo frames | Clipped samples |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Normal | 46,730 | WATEND | 24,599 | 28.256 | 8,370,176 B | 27,871,744 | 2 |
| Alternate | 3,409 | WATENDX | 1,925 | 31.278 | 3,864,576 B | 1,977,344 | 0 |

Maximum position error was zero on both routes. Both passed residency checks. The mixer had zero underruns and zero mismatches in the audited audio samples. The normal run misses the 30 fps target and the zero-clipping requirement. Its peak includes the reserved stack and leaves 18,432 bytes below the Expansion Pak limit.

Four completed framebuffers and four two-second stereo captures per layout passed the AV checker. The normal images show the WENTER opening, the 3/60 treasure HUD, the low-air warning and the 32,500-point exit. The alternate images show two views of the split enemies and the 2,500-point exit. All eight sampled audio windows were free of clipping. The private comparison image and full-run JSON receipts are in the dragonfly-cartridge-check worktree under `build/verify`. The verify command now writes all five independent reports even when an individual threshold fails. Physical-console play remains pending.

## Eleven pearls in the WRITE pool

From normal WENTER, ordinary controls cross the pool bridge, dive through all eleven WRITE pearls, resurface for air, retrieve and install both discs, and finish the east and west routes. The 16 ms host fixture earned 36/60 treasures, 39,000 points and one remaining hat at WATEND after two deaths. Its 54,300-input recording has SHA-256 `c4721c19be4e44004f9b4d974d889f34eebfcc0fb1297f5591dc3abe2d907361`. An independent run from freshly converted assets reproduced both the recording and the host trace byte for byte.

Gopher64 v1.2.2 with 8 MiB matched all 54,301 host rows with zero position error. The cartridge required all nine defeat bits, the original exit and zero rejected factories or particles. Four completed framebuffers and four two-second stereo windows passed. The mixer produced 30,384,128 stereo frames with peak 13,095, zero clipped samples and zero underruns. All residency checks passed and the observed peak footprint was 6,490,112 bytes. The diagnostic streams the long trace during play so it can fit alongside the capture buffers. It presented 27,161 frames at 28.617 fps and missed the 30 fps profile gate. Physical pacing and the perfect-collection bonus unlock remain open.

A second Gopher64 run used the exact `route.z64` built by the commands below (SHA-256 `61a972e375c0f4dfcb07d23cf3981d210b1b3f6399aa6fd4c9f827631074d699`). It independently matched all 54,301 states and passed the four capture windows, residency and mixer checks. It rendered 30,225,408 stereo frames and averaged 28.768 fps with a 6,486,016-byte peak footprint. The first diagnostic used the assembled campaign's menu directory. Both runs missed only the profile's frame-rate check.

To reproduce from the audited extraction and pinned SDK, choose fresh paths under the ignored build directory.

```sh
bash scripts/n64/dragonfly_water.sh host-pearls build/dragonfly-pearls-host
bash scripts/n64/dragonfly_cartridge.sh build pearls build/dragonfly-pearls-host build/dragonfly-pearls-cart
local/n64/venv/bin/python scripts/n64/run_ares.py build/dragonfly-pearls-cart/route.z64 build/dragonfly-pearls-cart/ares --timeout 3600 --audio SDL
bash scripts/n64/dragonfly_cartridge.sh verify pearls build/dragonfly-pearls-host build/dragonfly-pearls-cart
```

The verifier also accepts a decoded emulator log as its fifth argument. Its profile report keeps the 30 fps gate visible alongside the independent parity, audio, residency and capture reports.

## Opening arc and DOME shaft

From WENTER the original Mac engine collected eight opening pearls in HICHAIR for 4,000 points and three hats in two headless replays. On cartridge the opening arc and eleven WRITE pearls led to a WATEND exit with 40/60. A second route timed the jump from the DOME high bank to collect four pearls above the shaft and finished with 45/60. Both defeated all nine boss enemies, with one hat and two deaths at the exit.

| Gopher64 collection diagnostic | Inputs | Score | Host states matched | Stereo frames | Average fps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Opening arc | 54,576 | 40,500 | 54,577 | 30,400,512 | 28.748 |
| DOME shaft | 54,681 | 44,000 | 54,682 | 30,372,352 | 28.833 |

Both full traces had zero position error. The residency and capture checks passed, with zero mixer underruns and clipping. The instrumented runs missed the 30 fps target. Use the preceding private build and verification commands with host mode `host-arc` or `host-dome` and matching cartridge layout `arc` or `dome`. The controller recordings have SHA-256 digests `2ed0649cb46053266cf570754945e5d4bc4149be0eb9d43abd5277aa74624356` and `5ff62b850f82a70ebfc3ef51dfd6361d80583a4e153fcf4e6487a145c9806724`, respectively.

## Perfect normal Dragonfly exit

Ordinary controls took Max from WENTER to WATEND with all 60 treasures, 54,500 points, one hat and two deaths. The route collected the opening arc, the WRITE spiral, the DOME jump and all four submerged ARCH pearls. Max ran out of air in ARCH and returned to the original HICHAIR checkpoint with both discs. He installed both, boarded the low lift from the water, collected both high side-platform pearls and followed the normal key routes. The final NJ bumper launched Max through the full nine-pearl column. He swam back to the lower bumper and climbed the chain again. Both octopus keys opened the route to BMIKES. All nine boss enemies fell and the raised door admitted Max to WATEND.

The portable host reproduced 59,093 ordinary inputs and its complete state trace byte for byte from a separate controller implementation. The controller recording's SHA-256 is `aa071b36d83383225ca9e6a0018e5420ade4dae809772fe0fc318c6aad4b7a92`. Two separately staged diagnostic ROMs also matched byte for byte, big-endian SHA-256 `ed95e66b44e53e8899354887234b8965b8203d3ca53e40d27e8d632ff90ee9c3`.

Gopher64 at stock clock with 8 MiB matched all 59,094 host states at zero position error. It reported a defeated mask of `1ff`, 32,189,440 stereo frames, no clipping or underruns and 30,720 matching audited samples. All four framebuffer and stereo windows passed, as did room residency across 35 rooms. Peak footprint was 6,526,976 bytes. The instrumented replay averaged 29.396 fps against the 30 fps target.

The second Gopher64 run independently matched all 59,094 states, submitted 32,185,856 clean stereo frames and averaged 29.400 fps. Rebuilding the previous 36-, 40- and 45-treasure route fixtures after the shared controller refactor reproduced each earlier recording byte for byte.

Use `scripts/n64/dragonfly_water.sh host-perfect` and the matching `perfect` layout in `scripts/n64/dragonfly_cartridge.sh` with fresh private host and cartridge directories as above. The original Mac comparison covers the eight opening pearls. The perfect route above is a host and cartridge result. The private evidence is in the dragonfly-opening-arc worktree under `build/perfect-host`, `build/perfect-cart` and `build/perfect-candidate`.

### Perfect Dragonfly with retail hard landings

The earlier perfect recording lost 0.2299 health landing beside the DIVE bridge on the updated materials. The revised route keeps distance from the VENT guard, drops into the original PLUNGE water beneath the bridge and swims back to the surface. Max climbs onto the socket floor at y=0.485 with the same 0.4429 health he had on the bridge. Both octopus keys still go into their original sockets. Max survives the second drop into BMIKES, defeats all nine enemies, and exits through WATEND with 60 treasures, 54,500 points, one hat and two deaths.

Two runs from WENTER matched across all 60,934 ordinary inputs and all 60,935 host rows. The recording SHA-256 is `e17043c394752b56e39881042533b19156c109d69dd87c0385ac5945308b787d`. The existing `host-perfect` and cartridge `build perfect` commands select the updated route for GP02 stage data. The interactive ROM and the independent collection diagnostic have been built. The emulator comparison and physical playtest for these new binaries remain pending.

### Entrance view against the native Mac renderer

A fresh native headless run entered WATER directly, held the controller neutral for five ticks and captured every fourth presentation. Presentation 56 shows the original WENTER view inside the low-memory HUD. The earlier Gopher64 perfect route captured the corresponding cartridge view at input 1, before the first fall. Across the center half of each gameplay viewport, the ceiling meets the dark wall at row 47 of 128 on Mac and row 88 of 240 on cartridge. The difference is 0.125 cartridge rows after scaling. The largest channel difference between average ceiling and wall colors was 2.14 out of 255. This measures the opening geometry and broad lighting. Texture detail, later rooms and the separate HUD are outside this comparison.

To reproduce the native capture, run this from the checkout with a configured native host and a fresh private output directory:

```sh
PYTHONPATH=scripts python3 - <<'PY'
from pathlib import Path
from verify_native_feedback import run_feedback

run_feedback(Path("build/native/wenter-view"), lambda frame: None if frame.tick >= 5 else (),
             menu="", entity_ids="PLAYER", clock_step=16, guest_args="-wwater.wpr water",
             close_on_stop=True, frame_every=4)
PY
```

Pass the native gameplay PPM after the emulator log as the sixth argument to `dragonfly_cartridge.sh verify`. The optional check writes `opening-view.json`. The checker rejected the blank boot image, a cartridge opening shifted down eight rows, and the boss capture.

### Revised normal Dragonfly clear on ares

From WENTER, the hard-landing route collected all 60 treasures, defeated all nine boss enemies and reached WATEND with 54,500 points, one hat and two deaths. All 60,935 host and cartridge states matched across 60,934 inputs, with zero position error. The revised opening also passed the Mac entrance-image comparison above. Four two-second stereo and framebuffer windows passed. The mixer produced 34,553,344 stereo frames with zero clipping or underruns, and all 30,720 audited samples matched.

The run presented 30,481 frames at 28.24 fps overall, below the 30 fps target. The slowest complete thousand-input interval by submitted-frame count was 6,001–7,000 in WRITE at 17.96 fps. Peak memory footprint was 6,559,744 bytes. The replay and reports are private under `build/landing/dragon-cart/run.qBkosJ` and its parent. This cartridge predates the water lookup and model residency timing candidates.

### Comparing underwater turns after the eight-pearl dive

The native fixture `scripts/fixtures/dragonfly_swim_turns.py` enters normal Dragonfly, collects the eight opening pearls, then steers in both directions and uses the ordinary and strong swim strokes in HICHAIR. Capture it with `MONTE_ENTITY_ORIENTATION=1`, the native feedback driver, `--entity-ids PLAYER --guest-args='-wwater.wpr water' --close-on-stop` and a fresh private output directory. Repeat with `--clock-step 8`, `12` and `16`.

Run `python3 n64/tools/check_swim_turns.py NATIVE_DIR SIM STAGE_ASSETS CONTROLLER_RECORDING` for each capture. The checker replays the recorded keys and simulation steps from WENTER. During the underwater maneuver it compares both angular rates on every update. The three native captures retained all eight pearls, 4,000 points, full health and all three hats. On the published shaft-camera physics, a steering release can leave the player rotating at a different rate. Forward and reverse button checks alone had missed this difference.

The underwater steering trial applies the original braking direction while the stick is neutral. A small angular-rate reversal may survive a substep. A larger reversal stops at zero when its magnitude reaches the substep duration times 2.5132741232. While steering, the target-rate tolerance applies to the drive, independently of neutral braking.

The trial matched native yaw and pitch rates within 0.0000000601 radians per second through all 138, 92 and 69 measured underwater updates at clock steps 8, 12 and 16. These are per-update orientation checks after a normal entrance. At clock step 8, the portable swimmer still entered deep water five updates early during the opening plunge. The initial angular target and absolute position retain a difference.

Cat Caves cleared with the trial from normal entry in 44,579 inputs with 27/88 treasures, 40,900 points, full health and three hats. The Dragonfly perfect route required a new launch from the DOME bank to reach all four pearls. A run reached the last boss arena but lost its last hat there. The public playtest ROM uses the earlier steering. Three short trial cartridges contain the original keys and time steps and can be checked against the native runs with `check_swim_turns.py --rom-log`.

### Spikes and bonus regressions with underwater braking

On the host simulation, `fixtures.spikes_swim_turns` cleared Spikes from normal entry in 48,954 controller updates at 16 ms. Max jumped as the first BOOJUMP pad rose, crossed the second pad, and finished the approach to MCWEST before waiting for its two moving hammers. He collected the brass ring, defeated all three skulls and reached T2DOWN with 22 treasures, 19,000 points, three hats and 0.5693 health. An independent run of the published fixture reproduced the trial controller recording byte for byte.

All nine bonus recordings also reached their successful exits with every treasure (20, 82, 58, 107, 29, 58, 32, 48 and 30 respectively). The first eight reopened fresh private midpoint saves. The ninth reopened saves at inputs 259, 578, 579 and 1,379. Every subsequent host state matched the uninterrupted replay in all twelve restores. These checks used the revised swim physics on the host. Cartridge and physical-device results are tracked separately.

Six regular stages reproduced their complete shaft-camera host traces with the revised swimming. Temple matched across 75,739 inputs, Lair across 49,242, Monkey Madness across 45,117, Circus across 42,568, Rat Race across 35,417 and Halls across 34,842. Each comparison included the initial state and every update through the normal exit. Together with the fresh Cat Caves and Spikes routes, eight regular stages have cleared in the host simulation on this trial.

### Perfect normal Dragonfly clear with revised underwater turns

The host controller fixture `fixtures.dragonfly_swim_clear` cleared WENTER through WATEND with all 60 treasures, 54,500 points, 80% health and one hat remaining. Max jumped 0.46 seconds into the DOME bank approach for the four pearls, picked up one TOKEY2 banana before fighting the two pit guards and took the remaining fruit on the return. He entered the last arena with two hats, defeated all nine enemies and went through the raised door. The inventory checker confirmed the normal entrance, WRITE and DOME collections, two deaths and the completed stage. A fresh run of the source fixture reproduced all 60,050 ordinary inputs and 60,051 gameplay rows byte for byte.

To repeat on the assembled stage assets, set `MR64_SIM_BINARY` to the trial host simulator built with first-person opening enabled and `WATER` to the private assembled water stage directory. Use a fresh private output directory.

```sh
MR64_TREASURE_ENTITIES=1 MR64_START_FIRST=1 MR64_LEVEL_NAME=water \
  python3 n64/tools/sim_feedback.py fixtures.dragonfly_swim_clear "$OUT/input.bin" \
  --assets "$WATER" --recording "$WATER/live-route.bin" --dt .016 \
  --max-ticks 85000 --require-clear WATEND --trace "$OUT/host.csv" >"$OUT/host.log"
python3 n64/tools/check_dragonfly_inventory.py perfect "$OUT/host.csv" "$OUT/host.log"
```

All nine regular stages now have normal-entry clears on this host trial. Ten private Lair saves from the two previous camera revisions also reopened. From updates 2, 40, 87, 100 and 150 on each revision, every remaining state through update 181 matched its source run.

The assembled swim-trial diagnostic cartridge contains the nine verified input recordings. A separate host run read them back from the assembled filesystem and reproduced all 436,508 inputs through the nine exits. The cartridge filesystem audit verified 2,745 entries against the linked image. The New Game through ending emulator check is queued behind the active Android campaign.

The interactive standalone and full-campaign compatibility builds also passed their filesystem checks (213 and 2,736 entries). Packaging verified the two byte orders and the ParaLLEl options. The resulting private swim-trial ZIP has SHA-256 `99c4f565b2f9a9b13d5ddacb2f1d9706bf712b7595dc2900649f237a2565a9e8`. Android boot, play and cold-load checks for these two trial builds are pending.

A clean GitHub checkout of `5c28b34` produced an audited source ZIP with SHA-256 `14de721931cdd99b00d26e9e486863eed03db5ef4d5f4fdfe5a59a205595f811`. The audit matched all 1,410 source files and checked 1,188 commits and 5,698 history entries against the 154-file retail manifest. With empty conversion caches, the extracted source rebuilt both interactive ROMs through `demo.sh` and `campaign_assets.sh`. Its complete Android ZIP matched the locally staged build byte for byte.

### Checking the nine stage entrance pictures

Build the diagnostic with `MR64_SHORT_FRAME_ROWS=1` in a fresh object directory to capture full images on both ares and the Android core. Decode the Android log with `scripts/n64/decode_core_frames.py`, then run:

```sh
python3 n64/tools/check_campaign_entrance_frames.py ARES_LOG ARES_PNG_DIR ANDROID_LOG ANDROID_PNG_DIR
```

The checker pairs the first gameplay frame of each regular stage using the cartridge's stage and input markers. It checks all RGB pixels in the 320×240 images. The two prior full-campaign desktop runs in `build/landing/full-campaign` and `build/landing/dizzy/full-campaign` matched on all 691,200 entrance pixels. Substituting Dragonfly's picture for Temple's or supplying only the 59-column Android strip failed the check. A fresh short-row diagnostic has passed its 2,745-file cartridge audit. Comparing its Android entrance pictures still requires a run.
