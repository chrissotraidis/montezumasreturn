# Temple polish: ordinary-play performance

Status: **PLAYTEST CANDIDATE READY; OWNER ACCEPTANCE OPEN**,
20 November 2026. Owner priority is Temple polish and direct playtesting.
Full-game N5, secondary emulators and physical hardware remain open.

## Failure and method

A real ordinary-live start falls through CANNY/FUNNEL and settles in NGCAVE.
With the corrected GPU coordinate scale, it ran at 23–24 fps even though ares
reported about 59 VPS. Controller replays and whole-level averages had missed
this local slowdown. No pad samples are substituted in these diagnostics.

`bash scripts/n64/idle.sh <fresh-label>` uses production `live_loop`, real
neutral joypad polling, SDL audio and video synchronization. After 1,000
warm-up ticks it measures 1,000 ticks / 500 frames, requires NGCAVE throughout,
and drains the submitted queue before the end timestamp. The retained PNG is
submitted afterwards. The unchanged acceptance target is 30 completed fps.
The runner and metric result must both pass. `check.sh` includes this gate.

Private frozen source diagnostics are `temple-live-cost-20261120-{1..7}`.
The first shows 23.708 fps. The second attributes 7,232 us per logic tick to
object submission; display/matrix waits are only 11/8 us. The third separates
object pose calculation from geometry: geometry commands consume about
9.166 ms per displayed frame. Per-instance diagnostic 5 identifies the two
28-node torchbearers as the dominant pose cost. Diagnostic 6 finds both on
clip 3, frame 0, authored rate 0, with blends completed. Its final per-tick
costs are 2,236 us sampling/composition (1,559 us animation sampling), and
277 us fixed conversion. These are instrumented costs, not acceptance timings.

## Implemented changes

- Shared per-model/node GPU geometry blocks retain material/geometry commands,
  with current instance matrices outside each block. Transient models stay
  direct. Residency/eviction drains users before freeing cached blocks.
- A bounded 128-entry local animation cache copies exact samples. Its key
  includes clip, node, exact frame and effective previous-frame/blend inputs.
  It retains no pointers into evictable clips. Ignored completed-blend inputs
  are canonicalized; active samples retain their exact bits.
- Per-instance matrix reuse keys the exact root transform, effective animation
  inputs and death-depth state. Each of the two existing GPU matrix sets has
  separate readiness; its existing fence is still waited before any write.
  Audited depth traces bypass reuse. Allocation failure retains direct work.
- A four-slot per-tick cache replays up to 64 ordered room-triangle contacts
  for bit-identical points and radii. Every gather invalidates it. Every
  callback still runs with the original normal, distance, flags and texture.
  Overflow computes/reports all contacts and leaves the entry invalid.
  Moving-body queries, surface motion and damage remain direct.

No geometry, animation, physics, input or audio updates are reduced. Assets,
save IDs and serialized save fields do not change. New caches are derived
state. The room-contact cache reserves about 5 KiB; total memory is still
subject to the current full-ROM measurement.

The refined physics diagnostics are `temple-idle-physics-cost-20261120-{1..3}`.
The first general scene-query counters exclude Max's tick-triangle fast path;
do not compare those as if they covered every player sweep. The second
measures 20,000 tick queries over 1,000 ticks: 963 us room geometry / 153 us
models per tick, with zero consecutive repeats. The third checks all exact
points in a pose epoch and finds 18,000 repeats, explaining the two-point
solver pattern without introducing a spatial tolerance.

## Acceptance measurements and rejected controls

All paths below are under ignored `build/n64/`.

| Run | Completed fps | Verdict |
| --- | ---: | --- |
| `campaign/temple-idle-cache-20261120-1` and `-2`, geometry cache | 27.007471 | FAIL |
| `campaign/temple-idle-pose-cache-20261120-1`, local samples | 29.885176 | FAIL; host compilation overlapped end, not isolated acceptance timing |
| `campaign/temple-idle-matrix-cache-20261120-1` | 29.475710 | FAIL |
| `diagnostics/temple-pose-cache-hits-20261120-1/ares-2` | 29.499725 | Instrumented FAIL; 3,872 matrix reuses / 8,836 requests |
| `diagnostics/temple-idle-audio-order-20261120-1` | 29.339445 | FAIL; reordered pump not adopted |
| `campaign/temple-idle-contact-cache-20261120-1` | **30.380626** | **PASS**, 500 frames / 16,457,857 us, drained queue |

The last 500-tick window of sectioned diagnostic 7 reaches 31.139 fps, with
75 us sampling/composition and 26 us fixed conversion per logic tick. HUD
queue work is 2,899 us and audio pumping 1,793 us per tick. That shorter window
does not supersede the longer public gate. Moving the existing post-scene
audio pump before HUD did not help and remains only in its ignored experiment.
The public audio pump order is unchanged.

## Correctness coverage

`campaign/t1-pose-cache-20261120-1` terminates successfully with 26,529 exact
portable states, zero maximum position error, native event order/regeneration,
music/effects and residency checks. All fourteen actual PNGs have identical
decoded pixels to the inspected corrected-renderer geometry-cache baseline.
Both current sheets were inspected. Audit:
`inventory/temple-pose-cache-images-20261120-1.json`. This full-ROM proof
predates the room-contact cache.

The current room-contact-cache host route is byte-identical to that previous
host route: `diagnostics/temple-contact-cache-host-parity-20261120-1.json`.
Full-ROM production-pipeline AV verification before the final cache-miss
overhead correction is **PASS**, observed
terminal exit 0: `campaign/t1-contact-cache-av-20261120-1` (session 62409).
It matches all 26,529 host/ROM states with zero position error, native event
order/regeneration and music/effects/residency checks. **13,483 submitted and
completed frames / 433,642,474 us = 31.092434 fps**; all four capture waits and
completion fences match. Conservative recorder-inclusive footprint is
**5,748,736 bytes / 8,388,608 bytes**, including the 64 KiB stack reservation.

Actual AI counters: 13,950,464 frames, peak 19,064, RMS 1,701.0234, zero clips,
underruns or 30,720-sample cache-audit mismatches. Four retained AI/PNG windows
(opening, enemy, boss, exit) pass; all four actual images were inspected and
have identical decoded pixels to their pre-contact-cache full-route images.
Audit: `inventory/temple-contact-cache-av-images-20261120-1.json`. Configured
SDL output does not establish actual owner listening. Continuous video is not
claimed. **Local hitches remain:** worst player section 45.318 ms, draw
132.259 ms (scene 103.811 ms); completion-fence upper bound 27.833 ms. Section
times overlap the RSP/RDP pipeline and must not be added as serialized costs.
The passing full average does not erase these outliers.

Current source manifest: `diagnostics/temple-contact-cache-source-20261120-1.json`.

All **86 host tests pass** in `diagnostics/contact-cache-all-host-20261120-2.log`.
The earlier system Python 3.8 attempt fails an unrelated XMIDI import; use the
private N64 Python. The local-sample differential probe compares 1,440 poses
with uncached full-buffer sampling; 720 immediate repeats avoid payload reads.
Inputs vary current frame, previous frame and blend independently, including
empty/missing tracks, replacement and stream eviction. Negative controls
omitting each respective key input fail:
`diagnostics/pose-cache-negative-20261120-1/result.json`.

The room-contact differential probe checks 2,064 synthetic queries, exact
radius boundaries, ordered metadata, per-gather invalidation, replacement,
empty hits and 65-contact overflow beyond the 64-entry cap. Controls omitting
the point, radius or tick-clear protection fail:
`diagnostics/contact-cache-negative-20261120-1/result.json`.
These synthetic tests are separate from actual gameplay evidence.

## Remaining acceptance

Current baseline `runs/temple-polish-baseline-20261120-1` is terminal exit 1.
All seven ROM completions, N3 routes 5/5, synthetic rendering 8/8 and the
repeated local idle gate pass. **FLEX walking fails**: 33.760 ms worst against
the unchanged 33.430 ms two-field limit. N2 and N2c worst times pass at
31.905 / 30.721 ms. N4 walk remains diagnostic-only (39.300 ms average /
59.689 ms worst); whole-recording N3 remains 63/125, separate from accepted
routes. Do not call the current baseline green.

Private correction `diagnostics/temple-contact-cache-adaptive-20261120-1`
(session 62275) is terminal exit 0 and **adopted**. After four misses in a tick,
compute room contacts directly for the remainder; keep the cache helper out
of line. This changes optimization eligibility only, preserving every callback.
FLEX passes at **33.071 ms worst**, 28.625 ms average, with all 5,013 printed
telemetry rows identical to the failing baseline. The same ordinary-live gate
passes at **30.371920 fps** (500 frames / 16,462,575 us); its retained PNG has
identical pixels to the prior contact-cache idle image. Public `player.c`
is byte-identical to the tested frozen source. All **86 host tests pass** again
in `diagnostics/contact-cache-adaptive-all-host-20261120-1.log`. The probe now
clears per simulated tick; repeated negative controls still fail as intended:
`diagnostics/contact-cache-negative-20261120-2/result.json`.

The current full baseline **passes**, session 17519 terminal exit 0:
`runs/temple-polish-baseline-20261120-2`. All seven ROMs, N3 routes 5/5,
rendering 8/8 and the ordinary-live idle gate pass. N2/N2b/N2c worst times are
**31.940 / 33.071 / 29.967 ms**, all below the unchanged 33.430 ms limit.
All eight rendering PNGs match the inspected positive reference pixels:
`inventory/temple-polish-final-render-images-20261120-1.json`. Idle repeats the
private 30.371920 fps result. N4 walk remains diagnostic-only (39.138 ms average /
60.070 ms worst); whole-recording N3 remains 63/125, not a full parity claim.

Final-source full AV/memory **passes**, session 95109 terminal exit 0:
`campaign/t1-temple-polish-final-av-20261120-1`. All 26,529 host/ROM states
match exactly with zero maximum position error; native event order/regeneration,
residency and music/effects checks pass. **13,483 submitted/completed frames /
432,079,497 us = 31.204906 fps**, four retained capture waits and matching
completion-fence counts. Conservative recorder-inclusive footprint remains
**5,748,736 bytes / 8 MiB** including the 64 KiB stack reservation.

Actual AI: **13,900,288 frames**, peak 17,375, RMS 1,707.7486, zero clips or
underruns, and zero mismatches in the 30,720-sample cache audit. Four retained
AI/PNG windows pass; their actual pixels match the inspected earlier windows:
`inventory/temple-polish-final-av-images-20261120-1.json`. Worst draw remains
**131.478 ms**; worst completion-fence upper bound is 22.517 ms. Local hitches
are still open. Do not add overlapping CPU/pipeline section times or infer
physical audio output from AI buffers. Source manifest:
`diagnostics/temple-polish-final-source-20261120-1.json`.

Earned Pak/fresh-process continuation **passes**, session 66963 terminal exit 0:
`campaign/temple-polish-pak-20261120-1`. All 26,529 writer and 2,529 reboot rows
match, including derived body transforms and native progression. Generation 1
is 13,852 bytes / 55 pages; the persisted image hash is unchanged by reboot
continuation (`dc09428cef083b7cf3f4fbfa48ebfdf562ca180b113c4a25b37f2c7badadaceb`).
Current menu/media tests also pass after the later draw correction.

The later [pitch-aware culling and warm-texture evidence](../pitch-cull/RESULT.md)
records the second discovered rendering failure and final current checks.
Current baseline: `temple-visual-final-baseline-20261120-1`, current controls:
`temple-visual-final-controls-20261120-1`, both terminal exit 0. Current full AV:
`temple-visual-final-av-20261120-1`, **31.237781 completed fps / 5,711,872 bytes**,
all 26,529 states exact, inspected retained images and zero audio clips or
underruns. Its worst draw remains 129.412 ms at the BRIDGE→EXIT crossing; ordinary early/moving
NGCAVE reports reach the mid-20s before settling near 31. These remain open
polish items, not erased by the average.

Current owner candidate: `build/n64/playtests/temple-polish-20261120-4`.
The packaged launcher boots to NGCAVE, its actual window was inspected and it
quits normally with exit 0. Physical keys/gamepads, owner listening and owner
completion remain pending. See the [current acceptance ledger](../../../N64_TEMPLE_PLAYTEST.md).
No verification process remains active. Full-game N5, secondary-emulator and
hardware claims remain separate and unproven.

### Pacing during the perfect Temple route

On ares, the 66,210-input perfect Temple run reported a median of 31.15 fps across its five-second timing windows in both cartridges. The standalone cartridge had 61 of 222 windows below 30 fps. The assembled cartridge had 47 of 220. For room attribution, each window was compared with every host room row between its two stage timestamps. Windows crossing a doorway were excluded from the room comparisons.

| Room | Standalone complete windows | Median fps | Assembled complete windows | Median fps |
| --- | ---: | ---: | ---: | ---: |
| AC | 26 | 24.36 | 24 | 25.76 |
| PLACE | 8 | 26.72 | 8 | 26.08 |
| UPWEGO | 20 | 30.96 | 22 | 31.15 |
| WATERWAY | 6 | 31.16 | 5 | 31.16 |

AC had the lowest median on both cartridges among rooms with at least three complete windows. Its standalone windows ranged from 21.18 to 31.74 fps. The relative costs of CPU work and graphics submission in this room remain unmeasured.

The focused standalone pacing cartridge uses the title menu to load an AC save and plays 1,152 ordinary inputs. The host recreated the 12,816-byte note from tick 25,701 on the newer perfect route and matched every field from a fresh process through the measured interval. After 128 warm-up inputs, the cartridge drains the render queue and times 1,024 inputs with 512 expected drawn frames. The checker compares both endpoint positions, headings and stage times with the host. It reports completed fps and whether the interval reached 30 fps. Two independent builds produced byte-identical 5,914,624-byte diagnostic cartridges. The focused cartridge timing is pending.

From the development worktree, prepare it with `scripts/n64/temple_ac_pacing.sh prepare OUTPUT STANDALONE_FS HOST_SIM RECORDING HOST_CSV SAVED_TICK`, then use `scripts/n64/temple_ac_pacing.sh run OUTPUT`. The run uses a fresh copy of the private Controller Pak. Keep the filesystem, recording, save, ROM and emulator output in the ignored build directory.

### Measuring the playable renderer in AC

The first focused AC builds used the replay renderer. The preparation script now defaults to the Android playtest renderer, including first-person player geometry and the compatibility render queue. Pass `replay` after the saved tick to build the earlier rendering configuration. Both builds run on ares for this comparison.

The room renderer now leaves its saved light list in place when the selected light count and every source already match. One earlier Temple cartridge trace recorded 25,425 such hits and 4,467 misses across the route. The timing impact in AC remains to be measured.

The paired diagnostic cartridges use the same playable renderer, the same 12,816-byte AC save, and byte-identical DragonFS assets and controls. Both built to 5,423,104 bytes. The probe records per-room lighting hits, misses, shading time and cached-color time during the 512-frame window. It transmits the final framebuffer after stopping the timer. This allows the comparison to check whether the room draws and final pixels agree before interpreting a timing change. The two production builds also passed their cartridge filesystem checks for all 213 standalone files and all 2,736 campaign files. Their linked filesystems matched the previous production builds byte for byte. The paired runs are queued behind the active cartridge replay.

### Late Temple pacing in PLACE

Eight campaign timing windows spent entirely in PLACE had a median of 26.08 fps. To repeat a fixed section of that room with the playable renderer, append `android PLACE` to the preparation command above. AC remains the default. The cartridge checks that Max stays in one room on every draw. The verifier checks the reported room against the requested room and requires its lighting counters to account for every measured frame.

The updated perfect route produced a 12,820-byte Temple note at tick 81,000, with 47,450 points, 69 treasures and two hats. Starting a fresh host process from the note reproduced every recorded state through the 128 warm-up and 1,024 measured inputs. The Android-renderer cartridge contained all 214 staged files, and the SDK found no issues in its private Controller Pak. The focused cartridge frame-rate result is pending.

### First-person player lighting in the same room draw

When Max's body is visible, the playable renderer now uses the ordered lights that shaded his room earlier in the same frame. The room cache must have a valid selection and a vertex submission for the current frame and buffer slot. Other draws select the lights directly. This avoids repeating scene and particle light selection for each visible pose.

On the 84,012-input perfect Temple route, a host probe sampled every second tick using the renderer's pose visibility conditions. The initial host build omitted first-person gait and jump advancement. It counted 1,238 eligible samples. Rebuilding with the playable configuration gave 3,608 eligible samples across 23 rooms with one to five selected lights. On every sample, selecting the lights again after querying the other visible rooms returned the same count and byte-identical ordered sources. All 84,013 host state rows matched the original trace. The measured portion of the PLACE fixture contained 193 eligible samples with two lights each.

Both playable cartridges built and passed their embedded filesystem checks. The before and after PLACE fixtures contain identical controls, saved note, expected player states and DragonFS bytes. Cartridge timing and framebuffer comparison are pending.

### Checking the player animation during room pacing

Build the host simulator used for the Android-renderer pacing fixture with `MR64_PLAYER_OPENING=1` so it advances the same jumping and walking animations as the playable cartridge. The following example uses an already converted Temple filesystem and its matching controller recording. Use a private output directory.

```sh
MR64_START_FIRST=1 MR64_PLAYER_OPENING=1 MR64_SIM_BINARY="$PWD/build/n64/sim-player" \
  MR64_SIM_LEVEL="$STANDALONE_FS/t1/level.bin" MR64_SIM_RECORDING="$RECORDING" \
  bash scripts/n64/sim.sh build/n64/sim-player-start.csv feedback <<< STOP
```

The room preparation command accepts this binary as its host simulator. For the playable profile it records the cold host animation at the first input, after warm-up and at the final input. The cartridge reports the same three samples. The check compares jump time, walking flag, gait, active animation frame and strike pose alongside the existing position, stage clock, timer and image checks.

The fresh 12,824-byte note from tick 81,000 retained the walk cycle. On the host, input one reached walking frame 28.997625351, input 128 reached left resting frame 9, and input 1,152 had no active gait. Each matched the full uninterrupted host route. The 214-file pacing cartridge and private Controller Pak passed their build checks. Its emulator timing and image result are pending.

### Player physics in the slow AC interval

The screenshot-free virtual Android campaign recorded its lowest whole-room
AC rate of 20.73 fps over inputs 25,321–25,528. A standalone Temple host
replay reached that interval from the ordinary entrance and wrote a save.
All 24 fresh-process restores matched the 209 reference player rows through
the end of the interval. A separate counter recorded zero passive particle
substeps, including bubbles, across those 208 inputs.

With the optional player timers enabled, the median across the 24 restores
was 2.568 ms for the timed host simulation sections and 1.988 ms inside
the player update. The player timer attributed 0.552 ms to advancing bodies,
0.212 ms to sweeps and zero to the jump query. These are CPU times for the
whole interval on the host. Cartridge rendering, audio and display waits
remain outside this measurement.
