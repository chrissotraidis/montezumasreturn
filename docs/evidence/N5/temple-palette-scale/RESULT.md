# Temple room palette and boss-fight pacing

At the Temple boss, profiling attributed 5.127 seconds over 1,000 controller updates to rendering invalidated room-light colors. Object drawing took another 3.111 seconds. The earlier room had just 0.011 seconds of invalidated lighting work. The measurement used the private section sampler described in the [Temple interface evidence](../../N64_DEMO/temple-interface/RESULT.md).

Temple uses unit-white albedo in 1,477 of 1,485 room materials. The revised shader retains light evaluation, signed summation and the native palette-row wrap. For a selected row, it calculates the same rounded 17%-to-100% scale with integer arithmetic and directly expands the rounded intensity to RGB for unit-white materials. Tinted colors use their original per-channel calculation. There is no per-room table or new saved state.

The host comparison checked 128,000 calls to the old and new palette and linear shaders, including invalid input and palette boundaries. All return values and output bytes matched. The MIPS prepared-light probe checked all 256 palette rows with white and tinted materials against the prior equation in addition to its 2,000 existing source-change samples. The first integration passed all 191 host tests.

## Matched boss-fight captures

The two full Temple cartridges used the same 26,525 inputs, assets, HUD and capture requests. Baseline source was `d12571d`. Captures include the opening and the actual rooms rendered at requests 24,400 (combat), 24,920 (after regeneration) and 25,340 (boss falling). All four 320×240 images were pixel-identical. All 26,526 states matched the portable host in both runs. Both passed native campaign order and regeneration, music, 15 pickup cues, four paired AV windows, audio counters, residency and the full-route profile.

| Measure | Baseline | Integer palette |
| --- | ---: | ---: |
| PLACE, inputs 24,000–25,000 | 21.491 fps | 21.759 fps |
| PLACE to TREASURE, inputs 25,000–26,000 | 26.411 fps | 26.692 fps |
| CPU time on 667 PLACE shade misses | 8.053 s | 7.538 s |
| Whole route, 13,484 completed frames | 30.648 fps | 30.710 fps |
| Peak footprint | 7,723,008 bytes | 7,735,296 bytes |

Shade work in PLACE fell 6.4%. The two measured local intervals improved by roughly 0.27–0.28 fps and remain below 30 fps. These are emulator rates. The review build has separate ordinary-input, save and display checks. The private `temple-shader` worktree holds `build/shape/boss-comparison.json`, both route logs, actual images and PCM, and the shader differential receipt. The retail-derived assets, screenshots and cartridges stay in ignored output directories.

A separate run with the usual opening, treasure, low-health and checkpoint capture requests also matched all four images from the previous integrated HUD. Against that earlier receipt, the first PLACE interval measured 21.873 versus 21.729 fps and the second measured 26.798 versus 26.967 fps. The whole-route average was 30.724 versus 30.735. Those runs also differ in frontend integration and executable layout. The matched boss-capture pair above isolates the shader revision.

## Integrated health HUD and ordinary controller flows

Fresh matched full-stage runs used the carved health HUD, all 201 production files, and identical input and AV requests. The baseline was `77c5a62`, and the optimized engine was `73834c4`. The two consecutive boss-area intervals improved from 21.603 to 21.741 fps and from 26.545 to 26.832 fps. Total CPU time on the same 667 PLACE misses fell from 8.066 to 7.788 seconds. Whole-route pacing improved from 30.606 to 30.720 fps. Both presented 13,484 frames with a peak footprint of 7,727,104 bytes.

Opening, low health, first treasure and checkpoint matched both the fresh baseline and the previously reviewed health HUD pixel for pixel. Both fresh cartridges matched all 26,526 host states and passed the native campaign-order, regeneration, effects, music, residency, AV and profile checks. The optimized cartridge submitted 14,055,936 stereo frames without clipping or underruns, and all 30,720 audited samples matched. All 193 integration host tests and ten script tests passed.

The production little-endian ROM cold-booted directly in Gopher64 v1.2.2. The five window captures show the illustrated title, Start Temple selection, actual cave gameplay, pause and return to the cave. Ares v148 exercised all ten frontend screens, saved once to a fresh Pak and restored the same stage and position twice. All 48 retained images matched the previous health frontend. The same production ROM detected 4 MiB in the independent ares boot probe and displayed the Expansion Pak message.

The private production build is in `build/n64/demo/temple-health-palette/` in the temple-shader worktree. SHA-256 is `f8cbf5a02d658b3e31f23e701fe26861a3300145f715a1b83026dcbe32224558` for the .n64 and `4d017d99c0953820ee5fd03752aea95bc4e8a11197d328fff236ab514644338c` for the .z64. The audited inputs, captures, ROMs and individual save files remain private.

## What still costs time in PLACE

A separate private diagnostic built from `73834c4` counted changed light fields and timed model poses and command submission during inputs 24,001–25,000. It completed the full stage and matched the current health/palette build on all 26,526 states and all four normal-route images. Campaign, regeneration, audio, AV, residency and profile gates passed. The additional counters are present only in this diagnostic. Its logs and model/field breakdown are in `build/shape/census` in the temple-shader worktree.

PLACE rendered 501 times, with 88 light-cache hits and 413 misses. In point-light slots, 286 comparisons changed only position, 124 only intensity, and 62 both. In directional-light slots, 286 changed position and direction together, 62 changed both fields plus intensity, and one changed only direction. Two slots had just been introduced. Several slots can change on the same draw. Reusing the prior geometry for intensity-only changes would leave the moving-source cases to evaluate.

All object rendering across the visible rooms took 3.171 seconds in that interval. The calls visited 2,004 room views and checked 641,280 instance entries. Preparing geometry took 0.030 s, posing models took 2.071 s, and submitting their draw commands took 0.084 s. The particle draw path consumed 0.011 s. The remaining time includes iteration, visibility and instrumentation. Room mesh submission is measured separately.

GOG's 501 poses consumed 1.400 s, or 2.80 ms per drawn frame. PEARL consumed 0.494 s across 6,012 poses, and GEM2 consumed 0.122 s across 1,503. A next diagnostic can separate GOG's animation sampling, hierarchy transforms and conversion to fenced fixed-point matrices. It should also count pose-cache hits for visible pearls before changing their update frequency. The current model timings include cache checks and do not establish which internal pose operation dominates.

The [GOG matrix comparison](../temple-gog-matrices/RESULT.md) checks every generated fixed-point transform against the original converter and measures its share of the boss interval.

## Reusing the directional-light distance

The directional source now uses the point falloff calculation's quantized squared distance when computing its beam. The prepared-source path reuses the validated light batch. The point-facing term, authored twelve multiplications, signed response, and operation order are preserved. A seeded 128,000-case differential of both public shading entry points matched the previous implementation, including rejected inputs.

Two Gopher64 v1.2.2 runs with the same assets, inputs and capture requests compared the fenced standard build before and after the change. The complete route improved from 30.99 to 31.12 fps. The slowest 1,000-input interval (24,000–25,000 in PLACE) improved from 23.84 to 24.79 fps. Shading its 667 cache misses took 5.823 s versus 6.740 s. All four actual framebuffer captures matched pixel for pixel.

Ares v148 independently completed the same route at 30.95 fps, versus the prior fenced 30.70 fps. PLACE improved from 22.61 to 23.52 fps, and shade time fell from 7.169 s to 5.973 s. All 26,526 state rows matched with zero position error. The four captured images matched the fenced ares build and all four PCM gates passed. The mixer submitted 13,951,488 stereo frames with zero underruns, clipping or audited cache mismatches. The two emulators have different timing baselines. Sustained 30 fps throughout PLACE and physical playback remain open. Private logs and the differential receipts are under build/integrated in the temple-directional worktree.

The private integrated review at build/n64/review/temple-directional-20261129 contains both reproducible cartridge orders and the portable ares launcher. The .n64 digest is eed072ccab84a3cb5f79f0defcd9a9909146bfe36fea6ebfe75b8a9b8312f1e9 and .z64 is 8030380ede1cb8cad074ccb37889043c8854b6fb675fca981d6553e3c6067137. The actual production ROM restored its 12,812-byte generation-one Controller Pak note in a new Gopher64 process (CRC a61db8a4). Ares reproduced all 49 earlier menu images, one save and two restores. The exact production image displayed the Expansion Pak notice with 4 MiB. The 27,246-input live-route build matched all 55 samples, earned 20,200 points and restarted through Play Again with 14,534,656 stereo frames, zero underruns, clipping and audited mismatches.

## Reusing validated room vertices

Before play, the cartridge checks each room’s transformed vertex, surface normal and material with the original palette shader. When a light changes, the renderer now reuses that validation and writes the new light contributions directly to the room cache. Moving model vertices and initial room preparation still use the checked shader. A 2,000-sample differential covered changing source counts, order, positions, signed responses, all five light types and partial caches. The existing rejection checks passed.

| 8 MiB emulator | Previous whole route | New whole route | Previous slowest 1,000 inputs | New slowest 1,000 inputs | CPU time for 667 PLACE shade misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| ares v148 | 30.95 fps | 31.03 fps | 23.52 fps | 24.22 fps | 5.973 → 5.065 s |
| Gopher64 v1.2.2 | 31.12 fps | 31.18 fps | 24.79 fps | 25.50 fps | 5.823 → 5.010 s |

Both emulators matched all 26,526 reference positions and all four prior framebuffers. Ares submitted 13,917,696 stereo frames with zero clipping, underruns or audited cache mismatches. The native campaign, regeneration, music, effect order and residency checks passed. The separate ordinary controller loop matched all 55 checkpoints, earned 20,200 points and restarted through Play Again. Its 14,432,768 stereo frames passed the same mixer checks. Ares matched all 49 prior menu captures, and the 4 MiB build reached the Expansion Pak notice. Gopher64 saved and cold-restored a 12,812-byte note in the production ROM, CRC 99578c61. Physical playtesting remains open.

Two independent builds from `625d35e` reproduced both 5,292,032-byte cartridges. The .n64 SHA-256 is `22dfd4eab15e0441b402d93c5f9c4d29764c447851105773287c5ecb5eb25393`, and the .z64 SHA-256 is `ee1f8f128b7a2104f2dc4acc2aa43ab9dd03a90fe57dc49d1bf0c75f0c23537f`. The new standalone handoff is `build/n64/review/temple-prewarmed-20261129/Temple-N64-Review.zip`. The timing, framebuffer, controller and cold-Pak receipts are in the room-vertex-shading worktree under `build/cache/prepared` and `build/integrated`.

## Drawing objects in room order

The renderer indexes drawable instances by room and retains their original instance order. At the next frame it detects actors that moved into another room and rebuilds the lists before drawing. Each draw still checks the live enable flag and camera visibility. A synthetic cartridge moved an actor between rooms and out of range, checked ordered traversal, then passed all 18 model-matrix and framebuffer comparisons.

| Gopher64 v1.2.2, same full Temple recording | Previous review | Room index |
| --- | ---: | ---: |
| Complete route | 31.185 fps | 31.264 fps |
| Slowest 1,000 inputs in PLACE | 25.502 fps | 26.111 fps |
| CPU time drawing the scene | 88.086 s | 76.498 s |
| Observed peak footprint | 7,661,568 bytes | 7,653,376 bytes |

All 26,526 states matched with zero position error. The opening, treasure, low-health and checkpoint frames matched the previous Gopher64 build pixel for pixel. The native campaign order, health regeneration, music and effects checks passed, along with room residency and the four stereo windows. The mixer submitted 13,810,688 stereo frames with zero clipping, underruns or audited cache mismatches.

The separate ordinary-controller run completed 27,246 inputs and matched all 55 required samples. It reached SEEYA with eight treasures, two hats and 12,700 stage points, earned 20,200 total and restarted through Play Again. Its mixer submitted 14,374,400 clean stereo frames. A frontend run covered all ten screens, saved once and restored twice. All 49 captures matched the preceding ares review pixel for pixel.

Two private production builds reproduced both byte orders at source commit `cadb631`. Gopher64 cold-loaded the earned 12,812-byte Pak note with the same CRC in a second process. Its 4 MiB configuration showed the Expansion Pak notice. The direct ares timing comparison and physical-console checks remain pending. Private evidence is under `build/cache/indexed`, `build/model` and `build/integrated` in the room-draw-order worktree. The existing prewarmed review remains available.

## Indexed Temple review on two stock emulators

The private review is `build/n64/review/temple-indexed-20261129/Temple-N64-Review.zip`, SHA-256 `6b05c4593376e170473955eab84c2c5465b1b842747d6da475c6fc9060c55ad5`. Two independent production builds matched in both byte orders. The archive passed extraction and all member digest checks.

| Stock emulator, 8 MiB | Whole Temple | PLACE, inputs 24,001–25,000 | Stereo frames |
| --- | ---: | ---: | ---: |
| Gopher64 v1.2.2 | 31.264 fps | 26.111 fps | 13,810,688 |
| ares v148 | 31.121 fps | 24.783 fps | 13,875,200 |

Each emulator matched 26,526 host states and the four opening, first-treasure, low-health and checkpoint captures. Both passed four paired AV windows, native campaign and regeneration checks, room residency, music and effects. Both recorded zero underruns, clipping and audited cache mismatches. Each reproduced all 49 menu reference images and showed the Expansion Pak notice with 4 MiB.

Gopher64 also completed 27,246 ordinary inputs through SEEYA and Play Again. All 55 samples matched, the results awarded 20,200 points, and a fresh production process restored its 12,812-byte Controller Pak note. The separately packaged ParaLLEl build and Gopher64 each cold-restored a note earned in the other emulator. Physical controller, display, audio and power-cycle checks remain pending. The boss interval on both emulators remains below 30 fps. [Cross-emulator Pak evidence](../../N64_DEMO/cartridge/RESULT.md#moving-a-temple-pak-between-gopher64-and-retroarch)

The separate ares ordinary-controller run subsequently matched all 55 samples across 27,246 inputs. It reached SEEYA with 12,700 points, eight treasures and two hats, earned 2,500 health and 5,000 hat points, and selected Play Again for a fresh stage. The two emulators’ results framebuffers at frame 13,635 matched pixel for pixel. Its 14,579,200 stereo frames had zero clipping, underruns or audited cache mismatches. The private finish, stereo and framebuffer receipts are under `build/integrated/ordinary-finish/ares` and its parent in the room-draw-order worktree.

## Shared directional beams on Temple

The renderer reuses the beam geometry for immutable room vertices at the same position. Each vertex still evaluates its own surface normal and material. Zero denotes an uncomputed beam and a negative finite value denotes a point outside the cone. This avoids an unordered floating-point comparison that faulted on the emulated VR4300 in ares.

| Stock emulator | Whole reference route | Inputs 24,001–25,000 | Prior boss interval | Peak allocation | Stereo frames |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gopher64 | 31.264 fps | 26.591 fps | 26.111 fps | 7,673,856 B | 13,810,688 |
| ares | 31.174 fps | 25.341 fps | 24.783 fps | 7,661,568 B | 13,851,648 |

Each matched 26,526 host states and all four earlier framebuffers. The four actual stereo captures and the campaign, regeneration, music, effects and residency checks passed. Both completed the separate ordinary 27,246-input Temple route and matched the 55 controller samples and results screen, with 20,200 points and Play Again. Both matched 49 reference menu images and displayed the 4 MiB notice. Gopher64 and the stock RetroArch launcher loaded each other's production Pak notes from copies. All donor files retained their hashes.

Two independent private builds from 91105df reproduced both 5,292,032-byte ROMs. The archive at `build/n64/review/temple-beams-20261129/Temple-N64-Review.zip` has SHA-256 `219ff568a1d1a3424f21f395acbb5d7c8850de31d9f12df455fbd2d5f22ad172`. Archive integrity and packaged file hashes passed. Private traces are under the shared-room-beams worktree in `build/cache/integrated` and `build/integrated`. The boss interval remains below 30 fps. Physical controls, video, audio and power-cycle save recovery need hardware.

The ParaLLEl-N64 compatibility build also completed the reference and ordinary routes. It matched all 26,526 states, four previous framebuffer captures and the native event order. Four retained stereo windows were recovered from guest memory and checked against the core’s serial prefixes. The full reference audio counted 13,450,240 stereo frames with zero underruns, clipping or audited mismatches. It averaged 30.912 fps and reached 22.627 fps in the boss interval, just below the prior 30.918 and 22.679 fps. The separate indexed RetroArch review remains the recommended build for that core.

### Repeat the standalone pacing measurement

Run `python3 n64/tools/check_profile.py --temple-pacing LOG` on the standalone Temple HUD recording. It reports all 26 consecutive 1,000-input intervals and the last 525 inputs through the final presentation fence. Each interval uses the cartridge's frame and elapsed-time counters. The command exits unsuccessfully when any interval falls below 30 fps, even if the whole route averages above target.

The shared-beams Gopher64 log had three intervals below 30 fps and the ares log had five. In both, the slowest was inputs 24,000–25,000. Those 501 frames took 18,841,261 µs in Gopher64 (26.591 fps) and 19,770,703 µs in ares (25.341 fps).

### Clipping Temple room portals at the near plane

Room visibility now projects the four corners of a portal directly when they are all in front of the near plane. Portals entirely behind the plane are discarded. Portals intersecting it retain the original edge clipping and interpolation.

On identical Temple recordings, Gopher64's slow boss interval improved from 26.538 to 26.667 fps and ares improved from 25.230 to 25.341 fps. Full-route averages were 31.264 fps for both Gopher64 builds and 31.167 to 31.191 fps for ares. The number of intervals below 30 fps remained three and five respectively. Peak memory was 7,673,856 bytes for the candidate on both emulators. Its ares footprint increased by 12,288 bytes relative to this control.

Each emulator matched all 26,526 host states exactly and reproduced the previous four retained images pixel for pixel. The four paired audio/video windows and whole-route mixer checks passed. The private matched builds and logs are in the review-matrix and portal-near-clip worktrees under `build/cache/stock-4a179e6` and `build/cache/clip-4a179e6`.

## Limiting rope catch checks to reachable rooms

A room lookup records whether a horizontal or vertical rope belongs to the current room or one of its linked rooms. The player can skip the corresponding catch scan when that neighborhood contains none. Rope motion, attachment and release still use the live object transforms. The host probe covers catch eligibility from an adjacent room.

With this change on the shared-beam Temple build, Gopher64 matched all 26,526 host states and averaged 31.264 fps. Its slowest 1,000-input window, inputs 24,001–25,000, reached 26.865 fps. Ares independently matched all states, averaged 31.199 fps and reached 25.407 fps in that same window. The shared-beam review measured 26.591 and 25.341 fps there. Three Gopher64 intervals and four ares intervals remain below 30 fps. All four retained images matched each emulator’s previous images. The ares mixer submitted 13,840,384 stereo frames with zero clipping, underruns or audited mismatches.

After combining the rope change with the newer portal clipping code at revision `0948b3a`, two independent production builds reproduced both 5,292,032-byte ROMs. SHA-256 is `43f93e280a4c8a1b79ffde2a8468c78880d5593cff9eb78c21887b43a9feae8d` for .z64 and `4adfbc885e03e00f1674c5c4383f3227b96b589c3877ca3bcf635b371f1681ad` for .n64. The combined build passed 220 host tests. Ares matched all 26,526 states and all four retained images, averaging 31.235 fps. The slow interval improved from 25.407 to 25.657 fps (501 frames in 19,527,083 µs). The intervals starting at 0, 4,000 and 24,000 inputs remained below 30 fps. Peak footprint was 7,673,856 bytes. The four audio/video windows passed and the mixer submitted 13,824,512 stereo frames with zero clips, underruns or differences in 30,720 audited samples. Gopher64 cold-loaded this production build's own 12,812-byte Temple note (CRC `be009dfe`). The later pose candidate independently cold-loaded its own 12,812-byte note (CRC `d9fc4ada`). The reviewed Temple package remains available in the private review directory.

## Reusing the queried point for moving-body contacts

Model collision already converts the queried point to local coordinates before finding nearby triangles. The contact callback now uses that point to recover the previous world position. All contacts from the same model query share its displacement. Each triangle still reports its own normal and distance in the original order.

A counted host replay of Temple inputs 24,001–25,000 recorded 4,057 model queries and 5,684 model-triangle contacts. These contacts needed 2,837 displacement evaluations. Over the full reference route, 71,156 contacts needed 48,112 evaluations. The original and revised binaries produced byte-identical reference output (SHA-256 `1a2351484104c6b9af9250c02a59590269dc93f5e0bc3b52a450f1c1f34b5733`). Across the nine ordinary campaign recordings, all 369,036 host state rows also matched, including normal Lair and Halls. The 221-test suite passed and the Temple HUD cartridge built. Ares completed the cartridge run. All 26,526 states and four retained images matched the prior pose build. The worst interval measured 25.462 fps (prior 25.443), and the full-route average measured 31.203 fps (prior 31.212). Four intervals still missed 30 fps. The 7,673,856-byte peak matched the prior build. The mixer submitted 13,838,336 stereo frames with zero clips, underruns or differences in 30,720 audited samples. The four paired audiovisual windows passed. A matched comparison against the earlier renderer without the pose change is queued. The development receipts are in the integration worktree under `build/contact`.
