# N64 resume plan

**Start here.** When Chris says "pull the N64 goal" (or similar), the job is
to continue [the N64 goal loop](N64_GOAL_LOOP.md) from this file: finish N4
(Temple playable from start to finish in ares) under the loop's proof
standards, with evidence, STATUS updates and milestone PRs merged to `main`
when checks pass. Read the goal loop, this file and the N64 section of
[STATUS](STATUS.md), then follow the steps below. The work may continue on a
different Mac from the one that started it.

Resumed on 2026-11-17 on the M2 MacBook Air after the private handoff setup.
`check.sh mac-m2-setup` passed all ROMs, N3 routes 5/5 and host segments
63/125, matching the first Mac. Native Temple controls, restart, timing and
shutdown passed too. N0–N3 pass and
are merged. The accepted decisions still hold: run scope N0–N4, Expansion Pak
required, ares primary, simple64 and RetroArch ParaLLEl checked at N2 and N4,
movies deferred, milestone PRs merged to `main` when checks pass. No
publishing, no PadMint changes and no messages to anyone.

## Setting up a fresh Mac

Git holds all the code and documents. Game data, the toolchain and the
native reference traces are ignored on purpose and have to be put back:

1. **Clone** `https://github.com/chrissotraidis/montezumasreturn` into
   `~/GitHub/montezumasreturn` and work from `main`.
2. **Disc and traces.** Chris brings `montezuma-n64-handoff.zip` (private:
   the disc image, the native reference traces and their checksums). Put it,
   unopened, at `ref/montezuma-n64-handoff.zip` and run
   `bash scripts/n64/restore_handoff.sh`. It checks the checksums, moves the
   ISO to `ref/Montezuma's Return! (USA).iso` and unpacks the traces into
   `build/n64/ref/`. If the zip isn't there, ask Chris for it; the traces can
   be remade (see "Native references" below), but the ISO cannot.
3. **Extraction:** `python3 scripts/inventory_inputs.py --extract local/retail-us`.
4. **Native Mac build**, the reference the N64 engine is measured against
   (about 15 GB and a long first build): install the README's
   prerequisites, then run `./scripts/doctor.sh` and `./scripts/build_native.sh`.
5. **N64 toolchain**, pinned in `third_party/deps.lock.json`: clone libdragon
   (`preview` branch, pinned revision) to `ref/libdragon` and Tiny3D (pinned
   revision) to `ref/tiny3d`. Build the toolchain with
   `N64_INST=$PWD/local/n64/sdk BUILD_PATH=build/n64/toolchain-build ref/libdragon/tools/build-toolchain.sh`,
   then `make -C ref/libdragon install tools-install` with the same
   `N64_INST`. Install ares with `brew install --cask ares-emulator` and
   Pillow with `python3 -m pip install Pillow`. `bash scripts/n64/doctor.sh`
   lists anything still missing, with the command that fixes it. RetroArch
   (`retroarch-metal` cask) with the ParaLLEl and Mupen64Plus-Next cores is
   only needed for the secondary emulator checks.
6. **Verify:** `bash scripts/n64/check.sh` (about 3.5 minutes) should print
   only `ok` and `info` lines, including `n3_replay routes {"passed":5,"segments":5}`
   and the host whole recording at 63 of 125 segments, as on the first Mac.

On the M2 MacBook Air setup, the shell's `python3` was Apple's 3.8 even
though Homebrew Python 3.13 was installed. Use a private environment for
the N64 scripts (and Pillow), and explicitly select Xcode's macOS SDK:

```sh
python3.13 -m venv local/n64/venv
local/n64/venv/bin/python -m pip install Pillow
export PATH="$PWD/local/n64/venv/bin:$PATH"
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
```

Without `SDKROOT`, the host simulator's linker selected the newer Command
Line Tools SDK and rejected its `arm64e.x1` entries. Setting `SDKROOT`
made the simulator build and reproduce the 26,384-tick, 10,200-point route.
Use that SDK setting for the toolchain build too. If a toolchain download
stalls connecting over IPv6, a private `local/n64/wgetrc` containing
`inet4_only = on` and `timeout = 30`, passed as
`WGETRC="$PWD/local/n64/wgetrc"`, uses the working IPv4 connection.

The first Mac also holds decompiler output in `local/n64/decomp` and Ghidra
projects in `local/`. They were study aids, are not needed to continue, and
must never be copied into `n64/` or committed. `scripts/n64/decompile.sh`
remakes them if a behavior needs studying.

## Where it stopped

Latest slice: [room/direct-neighbour residency](evidence/N4/room-residency/RESULT.md),
engine source `7e228b4`. The production-pipeline proof completes all 13,218
submitted frames at **30.1540 fps**, with a recorder-inclusive **5,634,048-byte**
footprint, four real AI/PNG windows and 26,421 exact states/native event order.
The fresh draw audit retains all 76 combat records/162 matrices and twenty
pixel-identical images. Forty-three tests, fourteen bundles, all seven baseline
ROMs (N3 5/5, host 63/125), guard/gem, feathers, fire and attachment checks pass.
Logical state/joint metadata stay resident; raw payloads follow current/direct
neighbours with bounded temporary queries pruned after each frame. Collision
frames and ordered query lists preserve contact arithmetic/order. Renderer
matrix sets have RSP fences and three viewport buffers. Cached PCM reads match
24,576 actual AI-buffer values. SV05 remains 13,462 bytes; twelve host restores
are exact. The 69.671-ms draw spike, 12.8043-s sampled backlog and 37.728-ms
legacy short-walk average remain explicit. Earlier failed timing methods and
their removal are recorded in the evidence; do not relabel them as passes.
Reproduce with `bash scripts/n64/temple.sh <fresh-label> n4_av_pipeline`;
`n4_av` remains the serialized diagnostic.

The final secondary checks first tried the prior runner's null-menu/4 MiB
configuration, then corrected current ParaLLEl's Expansion Pak option to
`enabled`. An eight-MiB Ari64 run and final-engine cached-interpreter run both
reach CPU exceptions while uploading textures; the Metal backend also aborts
on an oversized texture. Mupen64Plus-Next cached interpreter produces no
retained image in a bounded launch. These are failed compatibility checks,
not passes or proof of a locked desktop. After these failures, keep the logs
and use a different renderer/backend if further investigation is needed;
do not repeat the same configuration. Final evidence is being assembled.

**Start next:** finish actual final SV05 Pak/reboot, controls/restart,
secondary checks and integrated AV/completion audit. The
[undefined DEATH-role correction](evidence/N4/undefined-death/RESULT.md), engine
`3e40560`, now retains the eagle HIT animation through its remaining lifetime.
Native clock response matches within 0.000001 frame; the full ares route keeps
26,421 exact states/76 combat records and 390 exact draw matrices, with twelve
death captures. Forty-four tests and fifteen 13,462-byte SV05 host restores
pass. The final AI fidelity review retains explicit navigation/orbit/role and
Max contact/recoil approximations; no exact native trajectories or pixels are
claimed. N4's event-order criterion still needs all final subsystem gates.
Do not start N5.

Previous slice: [directional strikes and authored recovery](evidence/N4/strike-response/RESULT.md),
source `72511cc`. The native audit matches 39 walking/six eagle pending
strengths within 0.00000006 and all 42 health applications: walking damage is
immediate when vulnerable; eagles take pending damage at authored HIT mode 1
(frame 10 at 20 fps). Three native Waterway recovery hits are discarded.
MR64CB01 loads controller coefficients, hurt flags, finite recovery and mode
cues separately from unchanged AC05/PT01 records. The full ares run preserves
26,421 exact rows, native room/score/kill/life order and SEEYA/12,700 with two
hats and eight treasures. All 76 combat records and 162 sampled draw matrices
match; six death images and completion are present. Twelve SV05 host checkpoints
restore pending hits and all joint/draw frames exactly (13,462 bytes).
Thirty-five tests, fourteen deterministic bundles and all seven baseline ROMs
pass (N3 5/5, host 63/125); guard/gem, feather/fire and attachment regressions
pass. The short walk retains a 45.958-ms outlier. Final SV05 Pak/reboot and
integrated AV/performance remain open. Diagnostic logic averages 10.679 ms
with 69.068-ms spikes. Strike contact/impulse proxies and AI role/navigation
choices remain approximate; the evidence distinguishes those limits.

The [native KIP curves and clip transitions](evidence/N4/native-animation/RESULT.md)
previously corrected quaternion control signs and added 0.3-second clip
blending. All 69,435 sampled native joints including transitions match
within 0.0000012 across 35 clips. The source clip/frame and elapsed blend
persist alongside the new pending-hit fields in SV05.

The preceding [per-part death depth](evidence/N4/body-depth/RESULT.md) matches
all nine native initial thresholds and the part pulse, retaining unscaled
physical frames and attachments. Source `c3d4d53` and `01d5642` records its
native/ROM matrix and capture proofs.

The previous [factory sounds and lineage caches](evidence/N4/factory-sounds/RESULT.md)
match all 22 native recipes, 32 portable attempts and three audible products.
Original global RNG/PCM identity is not claimed. Guard replacement closes old
voices, clears object/animation caches, and distant loops retry on approach.

The preceding [feather slice](evidence/N4/feather-factories/RESULT.md) passes:
39 births/expirations, peak 22 and exact portable state/particle replay. It
corrects OBJSTR vector two to launch and vector four to spin; the gem starts
at zero velocity and rises through contact response. Default actor children
use the first model part, including body offset. Later contact/AI differences
remain explicit. `MR64SV03` persists orientation/contact caches and particle
emitter clocks/RNG; eight host checkpoints preserve the full route/frames.
Active two-second particles and all sound clocks/voices are transient on load.
Actual final-version Pak/reboot and integrated AV/profile/restart remain open.

Start next with the final Pak/reboot and controls gates above, then secondary
emulators and integrated AV. Use `n4_depth_temple` for
the complete combat, draw-matrix and image audit.

The complete route uses a verified key/dt opening through tick 10,000,
then feedback controls. `temple.sh`, `pak.sh` and `factory.sh` prepare its
private cache automatically. `factory_opening.sh` can regenerate it from
isolated source at `b64749e` and the disc/native traces; regeneration matches
SHA-256 `463c6ff88f22acfe65ac4cb47e385c6e75d21f8de40302ad6302e021c8907947`.
No historical private replay is required on a fresh Mac. Native AI navigation
and strike damage/phase remain approximate; see the evidence.

Latest slices: [full Temple replay in ROM](evidence/N4/rom-actors/RESULT.md)
and [KIP playback](evidence/N4/kip-playback/RESULT.md), followed by
[contact damage, hats and regeneration](evidence/N4/damage-respawn/RESULT.md)
and [HUD, controller loop and restart](evidence/N4/hud-liveplay/RESULT.md),
then [room music and loop captures](evidence/N4/room-music/RESULT.md) and
[nested animation programs](evidence/N4/animation-programs/RESULT.md), then
[script-bound effects](evidence/N4/sound-effects/RESULT.md) and
[Controller Pak progress](evidence/N4/controller-pak/RESULT.md) and
[profiling/paired audiovisual windows](evidence/N4/profiling-av/RESULT.md), then
[named room objects and the native census](evidence/N4/named-objects/RESULT.md), then
[initial torchbearer controllers](evidence/N4/torch-controllers/RESULT.md), then
[shared object/joint poses and body frames](evidence/N4/attachment-poses/RESULT.md), then
[moving flame damage and defense](evidence/N4/fire-damage/RESULT.md), then
[gameplay factory lifecycles](evidence/N4/factory-lifecycle/RESULT.md).
The ROM reaches SEEYA state 4 with the native 12,700 points. All 25,458
state rows matched in the first integration proof; the current 26,421 rows
include authored death/recovery delays and native 3 → 2 hat loss/regeneration. Room, score, life and kill
ordering matches the native run. Shared math and a centred, held-jump
eye-gate approach make open-loop controller replay work. Continue at
resume step 5 below, beginning with the final fidelity review.
The named golden DRUM pearl fixes the 83/84 discrepancy: the initial census
now matches native in every room (429 objects excluding PLAYER, seven
enemies and 84 treasures). The 99-pickup ROM preserves the complete route
and displays the corrected HUD total. The controller audit also finds nine
controllers despite seven IS_ENEMY objects: two scared torchbearers now run
and retreat in the passive probe without injury. Their 1,251-row probe and the full 25,785-row
replay pass exact host/ROM parity; native retreat paths differ. Sixteen-byte
IDs distinguish the second torchbearer. KIP's authored indices now bind the
variant weapon part, with zero unmatched tracks and 5,340 sampler poses.
The shared pose graph now follows actor roots and BODY_SUBOBJECT_BODY_PART
joints; BODY_ROTATION/OFFSET are loaded separately from the physical anchor.
Both initial native torch flame matrices/positions agree within 0.0000034
units, all 21 sampled host/ROM attachment matrices agree, and the full
25,785-row run remains exact. Seven host snapshot checkpoints restore every
derived body transform. Moving fire now applies its authored oriented-box
rate at ten physics substeps; the 954-row contact proof agrees on 60 samples
and 0.0144 health lost. Native fire quanta agree within one substep and show
a separate 0.1 defensive attack, correcting the earlier blanket attack
restriction. Twenty-eight tests pass. Recursive child removal and gameplay factory
replacements, feathers and body-depth death rendering now pass. Before these corrections, the synchronized
`n4_av` proof measured a 30.7578 fps full-run average, retaining four real
PNG/AI windows without
transmitting them during play. `bash scripts/n64/temple.sh <fresh-label> n4_av`
reproduces it. Indexed pickup sound bindings reduce effects CPU cost by
1.7 ms/tick. The conservative recorder-inclusive memory bound is 6,559,744
bytes; RSP activity is sampled and RDP completion is a pipeline latency bound.
The 7.938-second sampled deadline backlog and local hitches remain explicit;
this is not an every-room sustained-frame-rate claim. Repeat the AV proof
with the final integrated assets during the completion audit. See N64_PROFILING.

Controller Pak saves pass: L/R in the pause menu save/load
versioned, checksummed progress through the real filesystem. The 11,017-byte
boss checkpoint survives a process reboot; all 1,785 remaining rows match.
`bash scripts/n64/pak.sh <fresh-label>` reproduces the complete save/reset/load
and persisted reboot proof. Two owned notes preserve the previous valid
generation; missing/full/corrupt-payload cases and another note's preservation
pass in private synthetic media fixtures. See N64_SAVES. Room music passes: ten
Temple tracks stream from WAV64 and all thirteen route requests match.
Automatic ULC loops saturated isolated samples; scheduled finite playback
on mixer events fixes that while keeping ~31 fps. Opus was slower than the
target. `bash scripts/n64/music.sh <fresh-label>` checks the opening PCM;
append `DANGER1.XMI 25.6 16` for the explicitly synthetic loop-seam fixture.
`MR64_VIDEO_SYNC=1` checks synchronized live pacing; the solo 25.6-second
probe advances with wall time. See N64_AUDIO and the evidence for byte
budgets, the whole-disc music size audit and failed experiments.
The interactive ROM
is `n4_play`; controls are in INPUTS. The synthetic `n4_controls` probe
checks the live pad mapping, pause, resume, restart and emulated pacing.
`bash scripts/n64/temple.sh <fresh-label> n4_restart` replays to the boss
checkpoint, resets the run, then verifies the entire route again. Physical
controller input is separate: UI-automated keys did not reach ares's
polled keyboard state. `n4_walk` has a 45.122 ms outlier in the latest fire-zone
baseline; review local performance in the final audit.
KIP poses now use nested controller definitions, zero-rate sleep/stand poses,
movement-based rates, timed defaults and finite repeats. The role adapter still approximates original AI role choices and random
choices. Native local-curve sampling and clip blending now pass; exact AI
selection timing remains separate.
Effects pass isolated PCM/pitched/MIDI captures, the full route's fifteen
pickup cue bindings, and exact gameplay/native event checks. Keep ULC and
VADPCM effects on separate channel classes: reuse asserted after Gog in the
first run. The fresh split and committed final runs pass. The full-disc PCM
audit is 12.85 MB of the revised 14 MB allocation. The later profiling
slice measures effects at 0.672 ms/tick after indexing
pickup bindings; initial audio priming and local frame spikes remain.
See N64_AUDIO and N64_PROFILING.

Historical host-only slice (superseded by the ROM proofs above): PR #14
(`codex/n64-n4-route`, merged as 897442e) carried the rest
of the Temple route in the host simulator. that version of `fixtures.temple_n64` finished
Temple and fell into SEEYA after 26,384 ticks with 10,200 points. The
native reference run (`build/n64/ref/temple-full-2`) reaches SEEYA at tick
26,097 with 12,700 points. At that point the ROM only walked Temple’s rooms;
enemies, pickups and ropes were still host-only. They are now integrated
and verified in the ROM as described above.

That PR added:

- per-instance room masks from `objects.bin` (ADDITIONAL_ACTIVE_ROOMS), so
  bodies run whenever any room in their mask is seen;
- walkers that run only in seen rooms, lurk after `NUM_BITES_HI` bites and
  close in at `min(walk, run)`;
- `actors.bin` format `MR64AC02` (80-byte actors, plus pickups and ropes);
- ropes: capture, climb at 3.33 units/s, inverted turn keys, jump release
  with a 3.8 units/s push, and a `locomotion` campaign column;
- drum skins (`NEWDRUM*` textures, `TRI_DRUM`) bouncing Max at 15 units/s,
  as measured natively;
- `GAME BOSS_SAVE` checkpoints, controller `WAKE_UP` messages (wakes Gog),
  skipping disabled force zones, and wall touch plates;
- the `temple_n64` route methods for the cavern skulls, Waterway floats, the
  high bridge hammer and the finish after Gog.

## Resume steps, in order

Work on a new `codex/n64-*` branch for each slice, and open and merge a PR
when `check.sh` passes.

1. Set up and verify as above (on this Mac, just run `check.sh`).
2. **Passed:** nested pickups, invisible parent frames and the SEEYA GAME
   ender. The host reaches state 4 at tick 26,169 with 12,700 points and
   matches all 28 room transitions, 14 score changes and four kills in
   order. See [the evidence](evidence/N4/nested-pickups/RESULT.md) and
   `n64/tools/check_campaign.py`. `check.sh nested-pickups` passed.
3. **Passed in the integration ROM `n4_temple`:** actors, portals,
   pickups, ropes and checkpoints are loaded and simulated, and live actor
   poses are drawn. `n4_walk` remains the shorter baseline regression.
4. **Passed:** open-loop replay works with shared math and
   `-ffp-contract=off`. Run `bash scripts/n64/temple.sh <fresh-label>`;
   it converts, generates and verifies the host controller replay, builds
   `n4_temple`, runs ares, extracts CSVs and verifies exact host/ROM state
   parity plus native event ordering. Outputs go in
   `build/n64/campaign/<fresh-label>/`. The first target-specific-math
   replay failed at tick 1,481; see the evidence rather than retrying it.
5. The rest of N4: residency passes; finish the AI-role/fidelity review,
   beginning with undefined DEATH-role retention above. Directional strike operators, finite
   recovery and delayed eagle damage now pass native response/phase audits
   and actual host/ROM combat records; contact and AI limits remain explicit.
   Per-part death rendering passes native callbacks and actual draw matrices; reproduce with
   `bash scripts/n64/temple.sh <fresh-label> n4_depth_temple`.
   Factory sounds/chance/cache reset pass through `n4_factory_sounds`;
   bounded feathers pass through `scripts/n64/particles.sh`.
   The three death-produced gameplay products already pass: use
   `bash scripts/n64/factory.sh guard <fresh-label>` and
   `bash scripts/n64/factory.sh gem <fresh-label>`. They validate lineage
   generations, recursive child removal and new physical pickup collection.
   The initial census is still 429 objects, seven enemies and 84 treasures;
   the dormant gem is excluded from it and the HUD total. Continue the AI review
   and residency work above.
   Actor/attachment poses now share portable code and follow the actor's
   current root and model joints. Authored body rotation/offset matches both
   native initial flames; default animated-actor factory children follow the
   first model part, including BODY_OFFSET. Damage zones apply their rates at
   each player
   substep through MR64EV03; fire inheritance strips the parent's visual
   scale. `bash scripts/n64/fire.sh <fresh-label>` reproduces actual contact.
   The native gem constructor starts at zero velocity. Floor penetration
   response supplies its rise; OBJSTR's fourth vector is angular velocity. The
   two initial non-enemy torch controllers and
   all weapon tracks now load; their nav paths remain approximate.
   `poses_step` freezes unseen driven frames, matching the existing actor/
   animation visibility rules, but finishes a changed root that crosses the
   last visible portal. `bodies_refresh` forces all derived frames after a
   load; repeat actual Pak/reboot and AV profiling with the final assets.
   Full-run profiling and four paired audiovisual windows pass, with the
   explicit latency/measurement limits in N64_PROFILING. Review local hitches
   during the final performance audit. Check secondary emulators again:
   ParaLLEl-N64 previously showed banded images, Mupen64Plus-Next showed no
   frame, and simple64 has no Mac build. RetroArch Metal 1.22.2 and the arm64
   ParaLLEl/Mupen64Plus-Next cores are installed; N4 checks have not run yet.
6. Write `docs/evidence/N4`, update TEST_MATRIX and STATUS, document ropes,
   drums, room masks, wake and boss save in N64_PHYSICS and N64_ACTORS, then
   run the completion audit in section 7 of the goal loop. N5 needs a new
   go-ahead from Chris.

## Useful commands

Simulator run of the N64 route (from `scripts/`):

```sh
MR64_ENTITY_NAMES=SOUTHBRIDGE,NORTHBRIDGE python3 ../n64/tools/sim_feedback.py \
  fixtures.temple_n64 ../build/n64/fb-temple_n64.bin \
  --trace ../build/n64/fb-temple_n64.csv --entities /tmp/ents.csv \
  --dt-from ../build/n64/ref/temple-complete-1/campaign.csv
```

Re-converting Temple: `bash scripts/n64/assets.sh t1` replaces the previous
private converter output (guarded by its manifest) and restages DragonFS.
Use a fresh label for each proof run.

Run the `scripts/n64` scripts with `bash`; `env.sh` is bash-only.

## Native references

These come from the native Mac build and live in `build/n64/ref/`. The
handoff archive holds their traces and logs (without frame dumps). To remake
them:

- `t1-replay-1` (used by `check.sh`, `segments.py` and `assets.sh`):
  `scripts/verify_native_replays.py build/n64/ref/t1-replay-1 --case t1`.
- `temple-full-2`, the complete Temple run (SEEYA, 12,700 points, tick
  26,097) and the event-order reference for the final proof:
  `MONTE_ENTITY_ANONYMOUS_ROOM=JEFFER,EXIT,PLACE,TOJAG scripts/verify_native_feedback.py build/n64/ref/temple-full-2 --route scripts/fixtures/temple_complete.py --entity-ids 'PLAYER,EAGLEX*,WATGEO,GOG,JEFFRAT,SOUTHBRIDGE,NORTHBRIDGE,DRUMRAT' --clock-step 8 --seconds 400`.
- `temple-complete-1`, `vis-tc`, `slab-tc` and `drum-*` were made the same way
  with shorter routes; `drum-6` measured the 14.9 units/s drum bounce.

`--entity-ids` must include every ID the route fights or watches, or the
route fails.

The rules hold: game data, ROMs, traces and decompiler output stay in
`build/` and `local/`; engine code is written from observed behavior.
