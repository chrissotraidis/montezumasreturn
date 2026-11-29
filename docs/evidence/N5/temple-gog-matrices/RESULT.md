# GOG pose matrices in the Temple fight

The [previous model census](../temple-palette-scale/RESULT.md#what-still-costs-time-in-place) measured 1.400 seconds of GOG pose work over 501 draws. Every derived node and particle transform is affine. The renderer now writes the twelve scaled rotation and translation components in Tiny3D's column order and uses its existing 3×4 fixed-point converter. The original converter evaluated sixteen components after building and transposing a temporary matrix.

## Actual matrices and elapsed time

A separate diagnostic on ares v148 ran both converters against every transform produced during the ordinary Temple route. All 318,162 comparisons matched across all 64 output bytes. The 24,001–25,000 boss interval included 501 draws, 500 GOG pose rebuilds and 13,000 rebuilt node matrices. The double-buffered cache supplied the remaining draw.

Two other diagnostic cartridges measured the same 500 rebuilds on source base `2cc2450`. GOG's fixed-point packing fell from 106.904 to 74.951 ms in total, a 29.9% reduction. Hierarchy evaluation and drawing-scale preparation took 1,193.803 and 1,199.918 ms respectively. Animation sampling and parent transforms remain part of that larger interval. The dedicated damage, regenerated health and boss-fall frames matched exactly between the two cartridges.

| Ordinary Temple inputs | Before (fps) | After (fps) |
| --- | ---: | ---: |
| 24,000–25,000, source base `2cc2450` | 21.963 | 22.055 |
| 25,000–26,000 | 27.040 | 27.067 |
| Whole route | 30.739 | 30.756 |
| 24,000–25,000, Pak feedback base `b9caf91` | 21.956 | 21.995 |
| 25,000–26,000 | 27.049 | 27.034 |
| Whole route | 30.740 | 30.748 |

Both integrated cartridges presented 13,484 frames. Their respective peak RAM footprints were 7,743,488 and 7,731,200 bytes within the 8 MiB configuration. The earlier source pair's peak grew by 8,192 bytes. The change adds no persistent allocations. These are observed high-water marks from each executable layout. The integrated pair's combined 2,000-input boss interval rose from 24.235 to 24.253 fps. The worst interval remains below the 30 fps target.

All 26,526 cartridge states matched the host route with zero position error. The four ordinary 320×240 captures matched pixel for pixel. Campaign order, regeneration, pickup effects, music order and room residency passed. The integrated candidate submitted 14,043,136 stereo frames with zero clipping, underruns or mismatches in 30,720 audited samples. All 48 frontend images matched the Pak feedback build. The frontend completed ten screens, a fresh Pak save and two exact restores. The production little-endian .n64 showed the Expansion Pak instructions when booted with 4 MiB. The 193 host tests and 10 script tests passed. Physical console pacing remains unmeasured.

Private logs, test cartridges, input traces and captures are in the temple-gog worktree under `build/gog`. The production change contains no timing or comparison hooks.

## Sharing the animation frame across a hierarchy

The clip, frame and blend state stay fixed while drawing the nodes of one model. The pose evaluator now computes that key once for the hierarchy, including when resolving the ancestors of an attached object. The simulation also visits the existing parent-first moving-body list when advancing driven poses. Stationary actors, their descendants and offscreen turns retain the same eligibility rules.

A before-and-after host comparison used the same Temple route and produced byte-identical gameplay, actor and body-transform output across all 26,526 states. A separate comparison wrote the unrounded rotation and translation of every model node in the stage for each of inputs 24,001–25,000. All 817,000 transforms matched across all 48 bytes each. The 220 host tests passed. These comparisons use the combined rope and portal build as their baseline. Ares reproduced the four retained framebuffers and all 26,526 reference states. Animation time fell from 24.845 to 22.636 seconds over the route. Overall throughput fell from 31.235 to 31.212 fps and the slowest interval fell from 25.657 to 25.443 fps. Four intervals remained below 30 fps. Peak footprint was 7,673,856 bytes. The mixer submitted 13,834,752 stereo frames with zero clipped samples, underruns or differences in 30,720 audited samples. The standalone review keeps its previous build. A separate collision comparison uses both pose implementations to distinguish their contribution.

The host also replayed the nine ordinary campaign inputs with both revisions. Across all 369,027 inputs, the full emitted gameplay and entity trace matched between revisions in each stage. At every input the room, position, yaw, clock, health, points, hats, treasure and state also matched the previously retained independent route for that stage. Normal-entry Lair finished at UNDONE with 20,700 points. A separate feedback run regenerated all 82,166 inputs and the complete 84/84 Temple host trace byte for byte.

Two independent production builds of the pose change at `1d5d3c5` reproduced both ROM byte orders. The .z64 SHA-256 is `1652960da9c11cf6f71d7230777fe4c775ede811ef8106656009568c076df81c` and the .n64 SHA-256 is `107693897295c070e6c4b746bc6866aa263e5340d1eff69a3d723b41ac14ba5d`. The private development builds are in the rope-neighborhoods worktree under `build/n64/demo/pose-keys-a` and `pose-keys-b`. Use the existing reviewed standalone ZIP for playtesting while the new frame timing and cold Pak checks run.

### Looking up animation tracks by node number

All 547 clips across the 27 assembled layouts store their tracks with consecutive node numbers starting at one. The loader checks this property when validating the track tables. The sampler can then address a track directly. Files with sparse, reordered or zero-based tracks retain their first-matching-track scan. This adds one archive-level flag and keeps streamed payload ownership in the residency cache.

Across 13,183 authored tracks a file-backed sampler matched the full-buffer scan byte for byte in 39,549 direct samples and 39,549 blended samples. Both the zero-based and one-based synthetic archives also exercised eviction and empty clips. All 221 tests passed. Across the nine ordinary campaign routes the before-and-after binaries matched on every one of 369,036 host state rows. The standalone cartridge built with this change is queued for timing and framebuffer comparison. Private comparison output is in the integration worktree under `build/track/`.
