# Halls boss projectile timing in the native reference

A headless run of the private native port entered the normal Halls in WSTART, placed the cross and both cubes, defeated Montezuma, collected his key and returned to the WSTART exit. The exit trace recorded tick 32,331, 31,500 points, three hats and 17 treasures. The current Halls controller shares the Cat fight timeout helper used by its inherited fight routine. The existing [native campaign reference](../../M7/campaign-chain/RESULT.md) records the same normal exit.

The boss script selects three throw actions. DIZZY and EXPLODE share the MSHOT animation, which sets mode 681 on frame 24. Their action lists target different factories (MFACT and MEXFACT). MCREATE sets the same mode on frame 15 and its action list targets MGFACT to produce MGEORGE. The next gameplay tick after crossing the specified frame matched each observed projectile birth in the boss room.

| Layout | DIZZY | EXPLODE | MGEORGE | Observed births |
| --- | ---: | ---: | ---: | ---: |
| WOOD | 3 | 3 | 1 | 7 |
| WOODX | 4 | 4 | 1 | 9 |

The clip and frame establish the release time. Distinguishing the two MSHOT projectiles requires the selected throw action. A Halls cartridge implementation still needs to preserve that selection, execute its timed action list, and reproduce these births during play.

Run the existing native feedback fixture with the Halls completion controller, direct WOOD entry, an 8 ms presentation clock and the normal Halls entity list augmented with DIZZY, EXPLODE and MGEORGE. Set MONTE_ENTITY_CLIP_IDS=MBOSS. Then run the source checker against each private entity trace.

```sh
python3 n64/tools/check_halls_throw_frames.py local/retail-us/DATA WOOD path/to/normal/entities.csv
python3 n64/tools/check_halls_throw_frames.py local/retail-us/DATA WOODX path/to/alternate/entities.csv
```

These runs provide native reference data for the N64 conversion. Physical playtests remain pending.

## Projectile lights between the produce message and birth

The two projectile factories can receive a light fade in the same event list that requests production. The factory now reserves the pending projectile's light state. Its fade becomes active when the actor is born. An unrelated dormant slot ignores the broadcast, and removing a projectile resets its light. The host and N64 component cartridges exercised the production event dispatch, factory drain and scene light controller with private native telemetry supplying the message tick and projectile position.

| Native layout | DIZZY / EXPLODE births | Authored fade commands | Fraction and rate comparisons | Largest absolute error |
| --- | --- | ---: | ---: | ---: |
| WOOD | 3 / 3 | 22 | 2,384 | 0.000000477 |
| WOODX | 4 / 4 | 31 | 4,271 | 0.000000477 |

The normal comparison spans 3,375 consecutive ticks around the boss fight. At tick 29,292 Max lost a hat. The native row reports the new life’s reset timestep after the light had already advanced with the previously scheduled 24 ms. The normal fixture uses the preceding campaign row's scheduled timestep throughout. The alternate comparison spans all 4,838 ticks. Both cartridges matched light activation, position, fade target and fading state for their recorded generations. The probes run without rendering. Ordinary boss behavior and the full playable Halls exit remain open.

Use n64/tools/halls_light_fixture.py with --observed-fades and --layout WOOD or WOODX. Place its output in FS_ROOT/halls-light, build n5_halls_light.z64 and run the result under ares. The original runs need projectile positions, light world frames, light controller telemetry and consecutive campaign rows. Private evidence is under build/check in the halls-fade-timing worktree.

## Selecting the throw

An opt-in native trace reads the boss controller's queue cursors, pending
commands, selected throw, action phase and timer. The queue has six circular
slots and keeps one empty to distinguish full from empty. A throw remains at
the front during its windup. Release mode 681 dispatches the selected action
and consumes the front request. Mode 682 ends the animation sequence.

In the normal WOOD fight, all 3,903 active boss states and seven releases
matched the portable queue on both the host and an 8 MiB ares cartridge.
WOODX matched across 4,717 states and nine releases. The alternate fight
held throw 1 and throw 0 simultaneously. Frame 24 released throw 1 at
tick 3,372, leaving throw 0 pending until tick 4,286. The checker compares
the resulting DIZZY, EXPLODE or MGEORGE birth on the next update against
the original entity trace. It also checks wrap, full-queue rejection and
empty releases. The normal native run reached its WSTART exit at tick 32,331.

The cartridge probe receives observed request arrivals and animation frame
crossings. It verifies queue order, release selection and final queue contents.
The Halls game still needs its own boss movement, throw timing, release actions
and full-stage run before this counts as a campaign exit.

Use the native controllers above with `MONTE_ENTITY_BOSS_QUEUE=1` and
`MONTE_ENTITY_CLIP_IDS=MBOSS`. For the normal run, allow the original
message loop to continue after the last controller packet and use
`--accept-level-exit wood`. Build the two private fixtures with
`n64/tools/halls_throw_queue_fixture.py DISC WOOD ENTITIES normal.bin`
and the equivalent WOODX invocation for `alternate.bin`. Place both
files in `FS_ROOT/halls-throws/` for `n5_halls_throws.z64`.

## Full Halls conversion and release dispatch

Both WOOD and WOODX now convert their complete gameplay assets. Normal Halls has 44 rooms, 81 textures, five streamed music tracks and 80 effects. The alternate has six rooms, 34 textures, one music track and 35 effects. Each has distinct event, factory, scene light, animation and save identity data.

For the two flying projectile products the retail definitions contain an empty default animation list and no KIP clip. The original flyer damage handler subtracts health only after receiving animation mode 1. The converter records the absence of that cue. Animated flyers still require a supported authored damage cue. Tests cover both cases.

The event compiler associates the three boss requests with their animation clip, release frame, playback rate and ordinary action range. The shared dispatcher now delivers both the initial room trigger and the delayed repeat requests to the boss queue. Releases run the same factory, counter and light paths as other game events. All three products, 19 light dispatches and the two delayed requeues matched on the host and on the 8 MiB ares MIPS cartridge in each layout. The MIPS run used owner 121 in the normal layout and owner 11 in the alternate. The test invokes the release boundary directly. Boss movement, animation selection, body scaling and a full earned ending need further verification.

For the isolated check, run n64/tools/halls_action_assets.py on the private retail DATA directory into FS_ROOT/halls-actions, then build n5_halls_actions.z64. For playable assets, run mr64conv.py with --scene-lighting and the normal or alternate WOOD level. The first normal portable playthrough enters DROPIN, lands in WSTART and reaches OUNDIE through the rotating bridge, Rooter and Fastlane. It defeated the cross guard with 3,000 points.

### Normal-entry Halls cross

The portable host ran 11,229 ordinary control intervals from DROPIN to RAMPOUT. Max took the cross from the guard-room lift, rode the moving decks back, collected the four ramp pickups and installed it at the socket. The fixture checks that SCROSS becomes enabled and BLZONE becomes disabled before Max passes through the gate. He exited the gate with 9,000 points and half health. The native normal-exit trace supplied the timestep schedule. A new controller recording and host trace are private under `build/cross/installed.*` in the halls-action-routing worktree.

Run `n64/tools/sim_feedback.py fixtures.halls_n64_cross OUTPUT --assets WOOD_ASSETS --recording RETAIL_RECORDING --dt-from NATIVE_CAMPAIGN_CSV --trace HOST_CSV` with `MR64_START_FIRST=1`, `MR64_LEVEL_NAME=wood` and the current host simulator. The fixture uses ordinary movement, turning, jumping and combat through the normal starting room. The following east-branch flippers and eventual boss exit have separate checks.

From the same opening, the host fixture `fixtures.halls_n64_flippers` crossed all four rotating flippers into CLOW at input 12,139 with 9,000 points. It uses the native feedback controller's launch windows. For this fixture the simulator presents matrix telemetry in the native column-major order. Facing along the paddles lets Max use forward speed for the gaps. An independent longer run reproduced every one of those control intervals and reached the upper Crepe floor. The two slimes on the Crepe approach and landing can still cost a hat.

### Cartridge cross gate and both cube pickups

The 8 MiB cartridge played all 11,229 cross-installation inputs from the earlier normal-entry fixture. All 11,230 states including the opening matched the host with zero position error. Max cleared RAMPOUT with 9,000 points, three hats and zero deaths. Rendering presented 6,907 frames. The mixer submitted 7,079,424 stereo frames with zero clipping, underruns or audited cache mismatches. Receipts are in the halls-action-routing worktree under `build/cross`.

In a subsequent host run the downhill ski jump fell short with the default player friction. WOOD maps its metal ramp material to authored zero kinetic and static friction. The converter now emits player friction for those zero-kinetic materials in normal Halls. Other Halls surfaces keep the established player coefficients. The packed save identity is unchanged. A differential conversion compared the generated coefficient table with the tested table. All 205 host tests passed.

The normal-entry `fixtures.halls_n64_cubes` route fits the revised ice approach. It installs the cross, jumps across all four flippers, defends against the two Crepe slimes, rides six wheels, clears the ski jump and retrieves the east cube. The route continues through the three conveyors and Geer decks and defeats the north archer. It finishes in UNDIE after 20,913 ordinary control inputs with both cubes, 20,500 points, 17 treasures and two hats after one death. The two sockets, boss and Halls exit follow this pickup. Private recordings and host traces are in `build/ice` in the halls-ski-friction worktree.

### Earned WSTART exit on the portable host

The full normal-entry host route used 26,899 ordinary inputs. After collecting the north cube it crossed Geer and the conveyors in reverse, timed the three return rings, recovered health, seated both cubes, and passed the rotating boss door. Max entered MROOM after input 25,311. Defeating the boss awarded 10,000 points. The key appeared, its pickup awarded a further 1,000 points, and returning it enabled MBKEYRING and ENDGAME at the west exit. The final WSTART row entered completed state 4 with 31,500 points, 17 treasures, one hat and two deaths. A 14,046-byte note from the final approach restored exactly before the last 50 inputs. The native reference reached this exit with the same stage score. The portable fight uses ordinary melee against the shared land controller. Native face-kick timing and the autonomous throw controller are separate fidelity work.

Use `fixtures.halls_n64_complete` with the same assets and native timestep schedule. The private receipt is `build/ice/complete.csv`. Set `MR64_SNAPSHOT_TICKS=26850` and `MR64_SNAPSHOT_EXPORT` to a fresh private file to reproduce the late save. The standalone MIPS completion target is `n5_halls_complete.z64`. It checks the consumed input count, boss death, WSTART exit, score, treasure, hats and effect-pool rejection counts.

### Normal Halls cartridge exit

The 8 MiB ares run completed the normal route from DROPIN to WSTART. All 26,900 cartridge states matched the portable host, including position, boss defeat, key pickup and the earned return to the exit. The earlier cube-only cartridge also matched all 20,914 states. This verifies the ninth of nine default stage exits in individual cartridge runs.

The full route presented 17,415 pictures at 31.23 fps on average. It mixed 17,853,440 stereo frames with a peak of 10,549, zero clipped samples and zero underruns. All 30,720 audited cache samples matched. The first two seconds of the DROPIN descent were silent, so the original four-clip audibility check failed. The landing cue first fired at input 165. The east cube, north cube and boss-key clips had peaks of 4,672, 4,496 and 4,630. The four gameplay captures, audio, profile and parity receipts are private under `build/ice/complete-cart`.

### Boss cooldown and deferred attack readiness

Fresh private Mac reference runs reached the normal WSTART ending at tick 32,331 and defeated the alternate-layout boss at tick 4,837. The opt-in boss trace now reports the controller's live minimum, maximum and ready flag. Both layouts used effective cooldown bounds of 0 and 1. The retail handler adds 0.01 seconds to the random interval. An update latches readiness on a strict crossing below zero. The flag can stay set while the boss finishes a stun, stomp or walk.

The portable countdown was seeded at each first visible positive timer value. From there it advanced on the recorded gameplay timestep and consumed readiness when the native attack selector entered its throw animation. The host and Gopher64 8 MiB MIPS cartridge matched 657 updates from six visible normal cooldowns and 1,166 updates from nine alternate cooldowns. Readiness remained pending for 484 and 861 updates, respectively. A seventh normal throw had no positive timer sample between two telemetry rows and was excluded from the countdown comparison. The separate queue test covers all sixteen releases. Random draw ordering, movement and selecting a new attack autonomously remain open.

Generate each private input with `n64/tools/halls_throw_clock_fixture.py NATIVE_OUTPUT OUTPUT` and the opt-in boss queue trace. Place normal.bin and alternate.bin under FS_ROOT/halls-clock. Build `n5_halls_clock.z64`. The countdown is also exercised by `n64/host/halls_clock_probe.c`. Private traces and results are in the halls-throw-countdown worktree under `build/native` and `build/clock`.

### First Halls landing

An independent Gopher64 v1.2.2 cartridge replay repeated the full WSTART exit. All 26,900 states matched the host with zero position error. Sampling began at input 127 when Max first entered WSTART during the drop. The next two seconds included the landing cue at input 165 and peaked at 10,549. All four 64,000-frame stereo windows passed, including the east cube (5,623), north cube (4,412) and boss key (4,572). The complete mixer audit counted 17,845,248 stereo frames without clipping, underruns or cache mismatches. The earlier ares opening sample still documents the silent initial descent. The private replay and captured buffers are under `build/ice/landing-cart/gopher`. Extract the four captures with `n64/tools/av_log.py LOG OUT --halls-finish`.

### Original Halls opening audio

Two neutral original Mac runs started in DROPIN and reached WSTART. The first stopped during the fall at 2.128000 stage seconds and all 164,914 captured stereo frames were silent. The second stopped after landing at 3.527997 seconds and reached a peak of 20,299 across 233,312 frames. The captures include original startup time.

The complete ares cartridge’s opening window began at input 1, framebuffer 0 and audio sample 0. All 64,000 stereo frames were silent. Its east cube, north cube and boss-key windows were audible and unclipped. All four completed framebuffers were present. The independent Gopher64 landing capture above covers the later transition to audible output.

To reproduce, set `OPENING_AUDIO_SECONDS` to 2.1 and 3.5 in separate fresh original reference directories, set `RECOMP_HOST_AUDIO_CAPTURE` to the absolute audio.wav in each, then run the native feedback driver with `--route scripts/fixtures/opening_audio.py --guest-args='-wwood.wpr wood' --entity-ids PLAYER --seconds 30 --frame-every 600 --close-on-stop`. Run `n64/tools/av_log.py ARES_LOG OUTPUT --halls-opening-reference QUIET_RUN LANDED_RUN`. This checks the silent two seconds and requires nonzero audio in all later windows.
