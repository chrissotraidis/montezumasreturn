# N64 gameplay profiling and retained captures

The [campaign room table](evidence/N5/campaign-room-pacing/RESULT.md) gives paired fixed-tick and catch-up measurements for 329 rooms, profiles the intervals below 30 fps and accounts for the other 15 records.

The room-indexed Temple renderer reached 31.264 fps in Gopher64 and 26.111 fps during its slowest boss interval. All 26,526 states, four render windows, the ordinary exit and a production cold Pak restore passed. [Temple measurements](evidence/N5/temple-palette-scale/RESULT.md#drawing-objects-in-room-order)

The [collision-grid bounds slice](evidence/N5/collision-grid-bounds/RESULT.md)
reduces Temple’s production input-1602 player hitch **33.480 → 27.463 ms**.
The cold grid reuses existing AABBs rather than rescanning vertices. Full
Temple preserves 26,529 states and completes all 13,483 frames at 31.258281 fps
with a 6,473,728-byte footprint. All 81 targeted transition views and four AV
images are unchanged. Mean player time rises 5.360 → 5.450 ms; footprint rises
24,576 bytes and the boss submitted window falls 31.057 → 30.818 fps. This
is a scoped transition improvement, not an across-the-board performance gain.
Shared T2 AV/Pak passes 33,927 states at 30.974400 fps / 6,301,696 bytes;
both fresh readers pass 7,080 states with unchanged media. Candidate 20
packages this verified source.

The [model prewarm slice](evidence/N5/temple-model-prewarm/RESULT.md)
reduces full Temple's worst draw **42.608 → 30.919 ms** (the new maximum is at
input 1,571). All 13,483 submitted frames complete at 31.258206 fps with a
6,416,384-byte measured footprint and 26,529 exact states. All 775 main/side
images and camera records match candidate 16; current/older Pak readers pass.
Mean draw rises 4.845 → 4.900 ms. The late 23,000–24,000 submission window is
still 28.598378 fps with 1.515021 seconds of sampled backlog, which recovers
before the finish. This addresses the cold model draw and does not establish
an every-frame combined logic/render deadline. Shared T2 AV/Pak passes
33,927 exact states at 30.850318 fps / 6,277,120 bytes, with all 23,937 frames
completed and clean audio. Both fresh-process readers pass 7,080 states and
preserve their media. T2 worst draw is 27.619 ms; its late stalls remain.

The [plain-effect packing slice](evidence/N5/temple-audio-pacing/RESULT.md)
removes optional CPU Huffman decoding while preserving all VADPCM data.
Its fresh production FLEX progress window reaches **31.363085 fps**
(501 submissions / 15,974,194 us), versus candidate 15's 27.878818 fps.
Full Temple passes all 13,483 completed submissions at 31.258223 fps and
6,404,096 bytes. Worst draw remains 42.608 ms at input 16,608, with a sampled
late backlog near tick 24,000. All 775 diagnostic images and camera records
match candidate 15. Paired RSP playback passes all 70 streams / 280 cases
bit for bit. Shared T2 AV/Pak passes 33,927 exact states at 30.846978 fps /
6,223,872 bytes, with 23,937 completed frames and clean audio. Both fresh
newest/fallback readers pass 7,080 states and preserve their media.

The accepted candidate-15-source FLEX progress window is **27.878818 fps**
(501 submitted frames / 17,970,633 us), despite its 31.258221-fps drained
full-route result. Two 6,001-state diagnostic prefixes preserve gameplay,
complete all 3,099 submissions and pass audio counters. The second attributes
3.945712 seconds of that window to mixer calls across logic/draw pumping,
versus 0.355414 seconds for PCM diagnostics. Mixer elapsed time includes RSP
waits. The plain-effect control and later production result above extend
that investigation without changing audio quality or buffer lifetimes. See
[native coverage and FLEX evidence](evidence/N5/temple-native-coverage/RESULT.md).

The preceding texture-prewarm/command-reuse slice's production Temple
run completes all 13,483 submissions at 31.258221 fps with a 6,395,904-byte
footprint. Worst draw at input 16,608 falls from the accepted precision
build's 60.938 ms to 44.850 ms (scene 37.952 ms). All 26,529 states and four
AV images match. This remains a local hitch above the 33.3-ms frame target;
the full-run average does not establish an every-frame guarantee. The private
prefix timings and same-state render ablation are separate diagnostics.
T2 production also passes at 30.748455 fps / 6,227,968 bytes, including two
earned saves and a round trip. See [measurement scope](evidence/N5/temple-floor-and-hitch/RESULT.md).

The current Temple side-loop source uses the pinned SDK's EMUX profiling API
for private instruction/data-cache diagnostics. Those probes perturb code
placement and are kept separate from production timing. The measured pose-code
grouping passes ordinary early/steady gates at 31.244054 / 31.259683 fps; full
source validation now passes, including full Temple AV, baseline/render/media
checks and 502 pixel-identical views. The separate paced side loop also passes
at 31.258962 fps / 4,343,808 bytes, with 11,179 submitted/completed frames. See [side-loop evidence](evidence/N5/temple-side-loop/RESULT.md).


Current profiling emits schema 2 with sixteen CPU sections, including particle
updates and gameplay factories. Historical fourteen-section reports remain
readable as schema 1. The gate requires the two new named sections in schema 2;
it rejects missing sections and unknown schemas. This adds attribution without
changing the frame-rate, completion or memory gates. Temple's bounded FLEX
experiment identified approximately 6.085 ms/tick of previously unattributed
particle work; [the particle traversal slice](evidence/N5/particle-span/RESULT.md)
reduces it to approximately 3.458 ms/tick. Full validation passes; the final-build FLEX window measures approximately
24.50 fps. See the slice evidence for the remaining hitches and measurement limits.

The isolated Temple slice passes [independent validation](evidence/N5/temple-source/RESULT.md):
31.258235 completed fps, 5,789,696-byte conservative footprint, worst draw
44.826 ms, HUD average 0.313 ms / worst 1.556 ms. Ordinary early/steady checks
pass at 31.217288 / 31.264653 fps. These belong to the isolated source branch;
candidate 6's integration build retains its own measurements and remaining dips.


`bash scripts/n64/temple.sh <fresh-label> n4_profile` builds the normal
Temple controller replay with optional instrumentation. `n4_av` adds four
private evidence windows: opening, the first enemy hit, the first Gog hit,
and completion. Both use the production pinned SDK and normal music/effect
codecs. They run with video synchronization and CoreAudio. Outputs remain
in ignored `build/n64/campaign/<fresh-label>/`.

The production-pipeline proof is
`bash scripts/n64/temple.sh <fresh-label> n4_av_pipeline`. It preserves the
interactive ROM's CPU/RSP/RDP overlap. The original `n4_profile` and `n4_av`
remain serialized diagnostics: they wait for every frame before continuing
logic. Their results remain recorded and are not relabelled as production
measurements.

The pipeline proof uses the same detach/completion callback as production
presentation. It counts completed frames, timestamps each completion, and
drains the final submissions before reporting. The checker requires identical
submitted/completed/fence counts and four retained-image waits; the 30 fps and
8 MiB gates are unchanged. Only the four requested framebuffer copies wait on
the CPU. Both production and proof wait for each of the two matrix buffers'
RSP syncpoints before reusing it; a third display buffer cannot cause a matrix
set to be overwritten while queued geometry still reads it.

Every campaign state row is retained in RAM and transmitted after timing
and playback stop. Full row parity, native event ordering, regeneration,
music requests and effect bindings are still checked. Ordinary integration
ROMs retain their existing immediate trace/framebuffer output. The proof
ROM measures CPU sections independently and reports the frame count and
elapsed emulated time. The host harness timestamps progress reports so
emulated time can also be compared with wall time.
The probes accumulate each recorded input's original delta into a playback
deadline and pump audio while waiting; they cannot race ahead merely because
the CPU finishes a tick early. Missed deadlines are measured rather than
discarded or hidden by resetting the clock.

## Memory

Linker wrappers observe `sbrk`, `sbrk_top`, malloc, calloc, realloc and
memalign from startup. The arena high-water tracks every successful heap
boundary change, including transient allocations during asset loading.
The conservative footprint is the static image end plus the largest
simultaneously reserved arena/top allocation and the SDK's 64 KiB stack
reservation. This measures reserved RDRAM, not just live malloc bytes.
The separately reported `used_observed_peak` samples mallinfo after public
allocation calls and at frames; internal realloc transients may be absent
from that live-byte statistic, but cannot escape the arena high-water.

The proof's retained traces and optional audio/images count toward its
actual footprint. They are absent from the interactive ROM. The 64 KiB
stack is a reservation, not a measured stack high-water.

## RSP and RDP

A 1 ms timer samples the RSP HALT bit and RDP command/pipe busy status.
The report includes sample counts, maximum callback gap, and activity
estimates computed from the observed duty fraction. These are statistical
activity measurements, including waits, rather than individual microcode
instruction counts. CPU times include the timer's overhead.

The frame completion fence measures the time from submitting the end of
the frame until the queued RSP/RDP pipeline completes. It is a conservative
RDP completion-latency bound that includes queued RSP geometry and audio;
it is not a pure RDP execution time. In ares 148 the Vulkan backend submits
work to paraLLEl-RDP and waits for its timeline at SyncFull. Its emulated
busy registers can switch between 0 and 1 rather than count cumulative
RCP cycles. The tool checks monotonicity and reports unsupported busy
counters as null timing, never a fabricated zero or a wrapped huge value.
See the official [DPC register implementation](https://github.com/ares-emulator/ares/blob/v148/ares/n64/rdp/io.cpp)
and [Vulkan submission/completion implementation](https://github.com/ares-emulator/ares/blob/v148/ares/n64/vulkan/vulkan.cpp).
Actual GPU busy nanoseconds and physical N64 timing are not established by
these emulator measurements. In the pipeline proof, completion callbacks
measure that latency without blocking the next logic tick. Callback latency
and CPU draw submission overlap and must not be added as serial costs. The
reported whole-run elapsed time includes completion of the final frame.

The SDK's built-in RSP queue profiler could not coexist with the pinned
mixer/ULC microcode within the 4 KiB instruction/data memories. Three
private build experiments and the resulting method change are recorded in
Decision 20. The canonical SDK and source dependencies remain untouched.

## Audiovisual windows

The AV probe copies four completed 320×240 RGBA16 framebuffers and four
64,000-frame stereo windows from the same buffers passed to AI. It exports
them only after the run, so ISViewer image/PCM transmission cannot stall
playing, change animation timing or drain the audio ring during the proof.
`n64/tools/av_log.py` checks the window order, lengths, non-silence, clipping
and matching framebuffer files. It writes labeled PNG/WAV files plus timing
metadata. This is four actual paired capture windows, not continuous video.

Metadata identifies the request’s controller tick/stage time, the next
completed rendered frame and the first generated audio sample. The opening
request is made at initial state; its image is the first subsequently
completed frame. Generated audio is ahead of playback by the
normal AI queue latency (up to 240 ms); the windows do not claim sample-exact
synchronization with the displayed frame. The completion window retains
the real final state while the last two seconds of sound reach AI.


The [final N4 integrated audit](evidence/N4/completion/RESULT.md) supersedes
prior timing figures: `final-n4-av`, source `f93c081`, completes 13,218 frames
at 30.2960 fps with a 5,650,432-byte recorder-inclusive footprint. Four real
AI/PNG windows pass. Keep its 69.658-ms draw spike and 14.552059-second sampled
deadline backlog explicit; a passing average does not remove local hitches.

## Completed stages in the campaign pacing run

The stock-clock 8 MiB Gopher64 run in the campaign-pacing worktree measured all nine complete stages. Its recording predates the signed-material route changes. Every required controller sample through these exits matched the corresponding host route, including position, health, score and hats. Rates use completed frames and guest elapsed time. Whole-stage rates start after the entrance capture. The interval counts exclude short first and last intervals.

| Stage | Whole-stage fps | Full 1,000-input intervals below 30 | Lowest interval fps | Rooms during lowest interval |
| --- | ---: | ---: | ---: | --- |
| Temple | 30.51 | 5 / 26 | 26.39 | PLACE |
| Cat Caves | 29.49 | 13 / 42 | 21.83 | STALFALZ, CCBHALLZ, BLOW2Z |
| Lair | 27.39 | 28 / 46 | 21.91 | HBOSS |
| Dragonfly | 29.18 | 18 / 47 | 17.37 | DOME, TOWRITE, WRITE |
| Monkey Madness | 31.01 | 2 / 44 | 28.45 | PLATRO, HUBEAST |
| Circus | 30.59 | 8 / 41 | 26.67 | BASHOOT2 |
| Spikes | 30.58 | 3 / 46 | 23.35 | SKBROOM |
| Rat Race | 26.25 | 20 / 31 | 15.60 | RBOSS |
| Halls | 30.86 | 6 / 33 | 28.50 | WSTART, TOBOSS, MROOM |

Halls exited WSTART on input 34,842 with 32,000 points and one hat. All 141
required Halls samples matched. The run presented all 1,530 ending pictures
and returned to the map. Across the full campaign the mixer submitted
200,694,784 frames with zero underruns or clipped samples. The cartridge
reported 184,602 frames at completion.

In Dragonfly, the slowest measured interval (inputs 5,001–6,000) spent 162 inputs in DOME, 241 in TOWRITE and 597 in WRITE. The room names describe where Max was. They do not identify which subsystem consumed the time. The campaign-pacing worktree holds the running log and the completed-stage comparison in `build/full/serial/`.

### Room-local water lookup

The player samples water repeatedly during a physics tick. The engine now records the first and last water entries belonging to the current room and refreshes that range on room changes. Entries inside the range retain their authored ordering. Every sample still checks the room, enabled ancestors, activator flags and moving-body geometry. A swimming probe covers nonadjacent volumes, leaving for a dry room and disabling a volume between samples.

On the 60-treasure Dragonfly route, 608,466 water samples inspected 401,834 entries including range setup, down from 11,560,854. All nine complete signed-material host routes matched their original CSVs byte-for-byte with four save/load checks per stage. All 222 tests passed. The original and updated Dragonfly diagnostics use identical stage assets and inputs. Both ares cartridges presented 30,481 frames, produced byte-identical 60,935-row campaign CSVs and matched all four captured images. The original averaged 28.24 fps and the room-local lookup averaged 28.01 fps. The WRITE interval at inputs 6,001–7,000 ran at 17.96 and 17.90 submitted frames per second, respectively. The reduced scan count yielded no measured frame-rate improvement in this comparison. The updated run cleared the boss with all 60 treasures and zero audio underruns or clipped samples. This lookup was inactive during the Temple and Lair reference runs.

### Player facing direction in Temple

The movement solver uses the same facing direction across many of its ten physics substeps per tick. It now reuses the sine and cosine of yaw within the tick whenever the exact 32-bit angle matches. A turn or rope movement that changes yaw causes both values to be recomputed before the movement force is applied.

On the signed-material Temple route from normal entry through 84/84 treasure, a counted host run reused the pair on 500,578 of 584,717 ordinary movement substeps (85.6%). The 66,210 controller inputs produced the same full trace. All nine normal-stage traces matched byte for byte over 437,467 inputs with four in-memory save/load checks per stage. The unit suite passed all 222 tests.

The before and after Temple HUD diagnostic ROMs contain identical DragonFS images. Both are queued for the same ares route, including four captured frames, entity and player traces, audio counters and guest pacing measurements. The substep count measures avoided calculations. The effect on Temple boss-room frame rate remains open.

### Submitted and presented frames at Temple interval boundaries

The standalone Temple profiler now samples completed presentation callbacks and guest time together every 1,000 inputs. This permits the interval containing a slow frame to be identified even when a frame is still in flight at the boundary. The final report already waits for every submitted frame. Historical standalone logs retain their whole-stage rates and expose submitted-frame interval estimates under `frame_counter: frames`. The sustained 30 fps milestone requires `frame_counter: presented` for all intervals.

The baseline and heading-reuse diagnostic cartridges were rebuilt with this counter and identical stage assets. The private comparison checks all 26,526 player rows (including the starting pose), the entity trace, room occupancy and every interval through the last 525 inputs. A rehearsal on two previous ares logs located the uninterrupted PLACE boss-room window at inputs 24,001–25,000. Their submitted-frame estimates were 25.44 and 25.66 fps. The new pair's presentation measurements are pending.

### Collision lookup in the Temple boss room

Max checks nearby room triangles and moving bodies several times per physics substep. Both lists of cached contacts now search only entries inserted during the current tick, newest first. Contact order inside an entry, the maximum number of entries, and the direct triangle query after four misses are unchanged.

On the ordinary 84/84 Temple host replay, the search examined 5,789,230 cache entries, down from 8,424,756. In PLACE alone it examined 202,309 entries, down from 296,028. Both versions had the same cache hits for room triangles (291,972) and moving bodies (302,892) over the route. The ordered contact trace matched through all 2,356 consecutive boss-room samples (ticks 62,937–65,292), including contact normals, depths, surface velocities and grounded state. All nine normal routes and their 36 save/load checks reproduced the prior traces, and all 222 tests passed.

These counts describe collision lookups. The before and after Temple HUD diagnostic cartridges are queued on the same emulator and route to measure player CPU time and presented frames during the boss fight.

### Presented-frame results for Temple heading reuse

Ares completed both cartridges with the same 26,526 player states and the same entity trace. Opening, low health, first treasure and checkpoint had identical completed framebuffers. Both passed all four audiovisual windows, and each audio run had zero underruns, clips or cache mismatches.

| Measured on the ordinary Temple route | Original | Reused heading |
| --- | ---: | ---: |
| Whole-stage presented fps | 31.199 | 31.201 |
| Average player update, microseconds | 5,197 | 5,175 |
| PLACE inputs 24,001–25,000, presented fps | 25.470 | 25.464 |
| Presented intervals below 30 fps | 3 | 4 |

The fourth interval crossed the threshold at inputs 15,001–16,000 (30.07 to 29.99 fps). Heading reuse reduced average player update time by about 22 microseconds on this pair. The measured boss-room rate was essentially unchanged. The separately queued collision lookup comparison uses the same route and presentation counters.

### Model residency while particles are active

The renderer now retains the set of models and animation clips needed by placed objects and actors until the visible room neighborhood or an actor's room changes. It still includes active particle models on each residency check, including after a particle moves, expires or changes prototype. The cache costs one byte per model and is released when the campaign leaves the stage.

A host comparison ran the previous and revised selection functions on the same game state during all nine normal routes and all nine bonus routes. It compared every model and clip keep flag and the signal that tells the renderer to refresh textures. All comparisons passed. At the following checkpoints the functions had performed these numbers of full placed-object scans:

| Route | Input | Previous | Revised | Objects per scan |
| --- | ---: | ---: | ---: | ---: |
| Perfect Temple | 66,000 | 204 | 61 | 320 |
| Cat Caves | 55,000 | 32,671 | 45 | 334 |
| Perfect Dragonfly | 60,000 | 9,981 | 62 | 413 |
| Rat Race | 35,000 | 53 | 53 | 375 |

The fresh interactive compatibility Temple build passed its 202-file cartridge audit. A separate instrumented cartridge uses the same Temple replay as the collision-lookup comparison for timing and framebuffer checks. Ares subsequently completed both cartridges. All 26,526 player rows, the entity trace and four captured framebuffers matched. The model selection change gave 31.126 fps overall versus 31.176 before. The uninterrupted PLACE boss window measured 25.084 versus 25.252 fps. Intervals below 30 fps rose from four to five. Both cartridges passed the audio and video checks. This pair demonstrated fewer scans without a measurable improvement in Temple pacing. The local differential simulator and route logs are in `build/landing/body-residency`.

### Graphics matrix allocation for invisible objects

Stage loading previously allocated two GPU matrix sets for every placed object,
including collision and event objects whose model has zero draw batches.
The renderer now allocates these sets only for objects with drawable geometry.
Object state, attachments, collision, particle prototypes and animation data
remain available. Campaign teardown releases the sets that were allocated.

| Layout | Objects without draw batches | Matrix bytes before | Matrix bytes after |
| --- | ---: | ---: | ---: |
| Temple | 116 of 320 | 104,576 | 89,472 |
| Normal Lair | 136 of 376 | 141,568 | 124,032 |
| Dragonfly | 227 of 413 | 148,480 | 115,968 |
| Halls | 107 of 355 | 112,896 | 99,072 |

Counting the placed instances and model nodes in all 27 assembled layouts
gives reductions ranging from 512 bytes in Bonus 8 to 32,512 bytes in
Dragonfly. These are allocation requests for two 64-byte matrices per node.
Allocator overhead and measured peak heap use are outside this count.

The rebuilt interactive Temple and campaign cartridges passed their 213-file
and 2,736-file checks, respectively. Each linked filesystem matched its prior
release build byte for byte. The new guest startup log reports the skipped
matrix bytes. The Android opening, cold save and campaign restore checks are
queued. The downloadable Android playtest still uses the preceding build.

## Five-second timing windows in the assembled ares campaign

Run `python3 n64/tools/campaign_room_pacing.py CARTRIDGE_LOG HOST_STAGE_CSV` with the host route for the same build. Each running sample must match the host's stage clock, position and lives. A window is attributed to one room only if every intervening host row stayed there. The first sample establishes a baseline. A menu transition or paused sample starts a new baseline. The report includes the ordinary input range of the lowest measured rate. Use `--in-progress` to inspect an unfinished stage.

The earlier assembled run through the ending yielded the following results. The room column selects the lowest median among rooms with at least three complete single-room windows. The stage totals include mixed-room windows.

| Stage | Windows below 30 fps / total | Room | Room windows | Median room fps |
| --- | ---: | --- | ---: | ---: |
| Temple | 72 / 222 | AC | 26 | 24.45 |
| Cat Caves | 75 / 190 | CCBHALLZ | 3 | 12.78 |
| Lair | 121 / 182 | HBOSS | 46 | 21.36 |
| Dragonfly | 115 / 219 | WRITE | 37 | 19.94 |
| Monkey Madness | 16 / 144 | HUBEAST | 3 | 27.96 |
| Circus | 36 / 139 | BASHOOT2 | 15 | 26.76 |
| Spikes | 20 / 154 | SKBROOM | 7 | 21.33 |
| Rat Race | 97 / 136 | RBOSS | 16 | 16.70 |
| Halls | 24 / 112 | MROOM | 4 | 25.33 |

The independent replay that started with perfect Temple again found all 46 measured HBOSS windows below target, with a 21.79 fps median. In Monkey, HUBEAST had three full windows below target with a 28.46 fps median. These are rates measured by the cartridge running in ares. Physical-console pacing remains open.

## Timing in the assembled Android Temple, Cat Caves and Lair

On virtual Android 15 with ParaLLEl-N64, a single New Game yielded the following complete five-second timing windows. The campaign used the cached Temple collision geometry and earned the routes through the map. Each timing sample matched the host's position, lives and stage clock. The room column shows the lowest median among rooms with at least three complete single-room windows.

| Stage | Below 30 fps / windows | Stage median fps | Room | Room windows | Room median fps |
| --- | ---: | ---: | --- | ---: | ---: |
| Temple | 135 / 234 | 29.325 | NGCAVE | 5 | 21.73 |
| Cat Caves | 48 / 187 | 31.14 | CCBHALLZ | 6 | 10.775 |
| Lair | 113 / 184 | 27.775 | HBOSS | 50 | 20.345 |

All five NGCAVE windows fell below 30 fps. The slowest, covering inputs 833–988, measured 15.59 fps. For the shaft-camera revision, the normal perfect-Temple route stays in NGCAVE from ticks 771 through 1,979. The pacing fixture cold-loads tick 800, allows 128 updates to warm up, then measures 1,024 updates in that room. The host replay restored the 12,816-byte note and matched the uninterrupted gameplay trace and sampled first-person poses.

### Avoiding edge-distance calculations inside a Temple collision face

When the projection of a query point lies inside a triangle, its projection onto the plane already gives the closest point. The collision routine now checks the signs at the three edges first. Opposing signs trigger the existing nearest-edge calculation in its original order. Of 77,674 captured opening queries, 20,345 projected inside a face or onto its boundary. Every resulting closest point matched byte for byte. In 16 alternating host benchmark pairs of 36 passes each, median CPU time fell from 70.855 to 63.590 ms (10.3%). Cartridge timing is pending.

A second comparison exercised 430,200 points at vertices, edge midpoints, adjacent floating-point coordinates and offsets along the normal, including triangles with coincident vertices. The two implementations returned identical bytes for every point. Across all 435,510 ordinary controller inputs in the assembled shaft-camera routes, every host gameplay row and event log matched. The baseline and revised NGCAVE cartridges also used identical cold notes, controller inputs, expected positions and sampled player poses.

On the same Android New Game, Dragonfly had a stage median of 30.34 fps over 219 complete timing windows, with 105 below 30 fps. In WRITE, the median across 38 complete single-room windows was 18.73 fps. DOME measured 22.38 fps across five windows.

Monkey Madness had a median of 31.15 fps over 147 Android windows. Thirty fell below 30 fps. HUBEAST was the slowest room with at least three complete windows, at a median of 22.31 fps across four.

Circus measured a median of 31.15 fps on virtual Android. Of 139 complete timing windows, 36 ran below 30 fps. The slowest window measured 15.59 fps across inputs 9,237–9,393. Among rooms with at least three full windows, BASHOOT2 had the lowest median at 27.39 fps across 15 windows.

Spikes had a virtual Android median of 31.16 fps. Of 156 complete timing windows, 28 fell below 30 fps. The slowest measured 16.34 fps over inputs 45,880–46,043. The skull fight in SKBROOM had the lowest median among rooms with at least three full windows at 18.99 fps across seven windows.

Rat Race had a median of 27.55 fps on virtual Android, with 97 of 137 complete windows below 30 fps. RBOSS had a median of 15.645 fps across 16 single-room windows. The slowest stage interval was 11.70 fps over inputs 35,150–35,266.

Halls had a virtual Android median of 31.15 fps with 32 of 114 windows below 30 fps. GEER had a median of 26.155 fps over ten complete single-room windows. Across the nine regular stages, 624 of 1,517 timing windows (41.1%) fell below 30 fps.

### Android cost of ranking the Temple collision edges

Four virtual Android runs used the same first 3,500 Temple inputs, in baseline, squared-distance, squared-distance, baseline order. Each verified seven gameplay checkpoints and all five pickups. Both baseline runs reached input 3,500 at video callback 3,842. Both squared-distance runs reached it at callback 3,580 (6.8% fewer callbacks). The complete NGCAVE timing windows had a median of 22.10 fps in the baseline (five windows per run) and 26.00 fps with squared distances (four windows). ENTER measured 29.865 and 31.25 fps respectively across four windows per run. These cartridges isolate the squared-distance change in `6ed5933`. The later interior-face shortcut has a separate timing test.

The corrected ending build replayed the same 42,568 Circus inputs on virtual Android. Both the input files and the independent host traces matched the earlier run byte for byte. The corrected build measured a median of 31.14 fps, with 37 of 139 windows below 30 fps, compared with 31.15 fps and 36 of 139 previously. Both had their slowest interval near input 9,300 (15.77 and 15.59 fps respectively). Both runs cleared Circus. On the corrected build all 172 Circus gameplay samples, 26 room music requests and 26 pickup sounds matched the host.

On the corrected Android ending build, the 75,739-input Temple route measured a median of 30.87 fps, with 97 of 259 windows below 30 fps. NGCAVE measured 25.775 fps across four whole-room windows. Its slowest window was 21.31 fps at inputs 841–1,054. PLACE had the lowest median among rooms with at least three windows (22.65 fps across eight), followed by AC (23.32 fps across 38). The lowest individual window was in FLEX at 16.12 fps. These room measurements come from the assembled cartridge.

A standalone PLACE timing cartridge was prepared from tick 72,500 of the same ordinary route. The host reopened the 12,837-byte private snapshot with 47,450 points, 69 treasures and two hats. The cartridge audit verified 214 filesystem entries. To reproduce the timing sample, use the android renderer and room PLACE with the tick, recording and matching host trace in the room pacing command above. The isolated cartridge measurement is pending.

The corrected ending build cleared Spikes on virtual Android in 47,570 inputs with 19,500 points, 23 treasures and two hats. All 192 scheduled gameplay samples, 25 room music requests and 36 pickup sounds matched its host route. The median was 31.16 fps across 156 timing windows, with 26 below 30. All seven windows wholly within SKBROOM fell below target. Their median was 19.00 fps and the slowest reached 16.57 fps over inputs 45,868–46,033. The previously measured Android run also had its slowest interval in this fight.

The same corrected Android New Game cleared Rat Race in 35,417 inputs and entered Halls. All 143 scheduled gameplay samples, 13 room music requests and 25 pickup sounds in Rat Race matched the host route. Across 137 timing windows the median was 27.57 fps, with 98 below 30. All 17 windows wholly within RBOSS fell below target, with a median of 15.59 fps. Its slowest window reached 11.72 fps over inputs 35,156–35,272.

The room-pacing tool also accepts the first stage audio counter as an entrance marker, so the same host trace can measure a campaign built without serial framebuffer dumps. Its completed Halls report on the screenshot-enabled run remained byte-identical. In the screenshot-free follow-up, all four complete windows in Temple's first cave fell below 30 fps. Their median was 26.05 fps and the minimum was 21.73 fps over inputs 872–1,090.

### Classifying room links before drawing Temple

The renderer classifies links without a portal quad or shared face when the stage loads. Only rooms containing such a link require the extra traversal used to draw backdrops. Temple has one such link among 66. Circus has two among 66. The other seven regular stages and all nine bonus stages have none.

A host comparison supplied the old and new visibility routines with the same route-derived viewpoints at every recorded state of the nine regular stages. All 435,519 ordered room lists matched exactly. Across four alternating measurements per version, 500 passes over the 1,209 NGCAVE viewpoints took a median of 41.01 ms before and 37.31 ms after. This is about 9% less host CPU time for room selection. The cartridge frame-rate effect remains unmeasured.

The normal standalone Temple build passed its 213-file filesystem audit. The interactive campaign build using the same renderer passed its 2,736-file audit. Android launch, controls and cold save/load checks for these rebuilds are queued in the shared test slot.

### Temple portal depth rejection

The room selector now computes portal depth first. It skips horizontal and vertical camera transforms when all four corners lie behind the near plane. With the normal unlimited view distance, it also skips the per-polygon search for a nearest corner. A regression check exercises two finite view distances as well as the ordinary near-plane and rolled-camera cases.

The old and new selectors returned identical ordered room lists for 435,519 campaign route positions. A second comparison used camera positions, yaw and pitch from 4,881 native Mac records covering ordinary and bonus entrances and three Temple recordings. Both selectors ran with zero roll in those comparisons. This checks that the change preserves the previous N64 room selection at those viewpoints.

Four alternating host timing samples replayed the 1,209 NGCAVE positions 500 times each. Median CPU time fell from 37.94 to 35.76 ms (5.7%) for the room selector. The MIPS compiler allocated the same 392-byte recursive stack frame in both versions. Both interactive cartridges built, and their filesystem checks covered 213 Temple files and 2,736 campaign files. Android frame-rate and Pak checks for this revision remain open.

Longer native camera recordings subsequently supplied 34,771 Cat Caves samples and 4,245 Rat Race samples. The ordered room lists from the old and new N64 selectors matched at every one of those additional viewpoints, using the native camera positions, yaw and pitch with zero roll. [Entrance framebuffer comparisons](evidence/N5/live-campaign-chain/RESULT.md#cat-caves-and-rat-race-entrance-landmarks-against-the-native-mac)

### Measuring the slow FLEX fight on virtual Android

On the campaign replay with diagnostic screenshots disabled, the slowest
Temple window was wholly in FLEX, from inputs 7,127 through 7,255 at 12.93
fps. Max turned and struck, his score went from 5,200 to 6,200, and health
and treasure remained at 88% and eight. The same room contained the minimum
on the screenshot-enabled run. Across all seven whole-room FLEX windows on
the screenshot-free run, the median was 28.18 fps and four fell below 30.

The standalone timing fixture starts from a private save at tick 6,850.
After 128 warm-up inputs it measures the next 1,024 inputs, including the
slow fight. The host restored all 1,153 states and checked Max's first-person
pose at three boundaries. The ordinary build and a private trial omitting
the per-input serial text use identical cartridge filesystems (214 files).
Across the 1,024 measured inputs the assembled replay emitted 38 button-change
messages. The paired cartridge measurement is pending.

For Android logs, build the probe with short framebuffer rows, extract the
picture using `scripts/n64/decode_core_frames.py LOG NEW_CAPTURE_DIR`, then
run `n64/tools/temple_ac_pacing.py check FIXTURE LOG --captures NEW_CAPTURE_DIR`
with the project Python. The same checks of gameplay state, pose, complete
draw count, lighting counters and framebuffer apply to desktop and Android.

Replaying the same saved interval on the host gave 512 scheduled draws.
Portal traversal selected FLEX on every draw, CURVE on 445 and DROP on 37.
Fifty-eight draws selected one room, 426 selected two and 28 selected three.
There were five active lights at every draw. CURVE and DROP have no placed
object instances. FLEX has two BALD models, two F2 models, one FLEXO3 and one
ELITE, in addition to twelve invisible frame instances. These are counts from
room selection and placement. They do not measure the cost of drawing each
room or the number of triangles that reached the screen.

### Portal depth timing on virtual Android

Four ParaLLEl-N64/CXD4 runs replayed the opening 3,500 Temple inputs in
baseline, candidate, candidate, baseline order. Each variant reproduced its
own timings. All seven sampled states per run and all five pickups agreed
with the host route. With portal depth rejection, the final input arrived at
video callback 3,581 instead of 3,604. In the four NGCAVE windows, median
frame rate increased from 25.835 to 26.06 fps and minimum from 21.55 to
21.97 fps. All four windows still fell below the 30 fps target.

### Temple mixer sample scan on virtual Android

The gameplay mixer now uses each squared PCM sample for both RMS accumulation
and peak detection. Buffers whose peak reaches 32,767 get a second scan to
count clipped samples and report their original frame and channel. AI still
receives the original PCM buffer.

A cartridge benchmark scanned 512 buffers of 1,024 signed samples per pass
using four captured Temple buffers. Across three rotated trials the previous
loop took 381,421 microseconds and the squared-peak loop took 225,445. On the
512-draw FLEX replay the full frame rate rose from 24.32 to 24.44 fps.
Disabling controller diagnostic prints in a separate run measured 24.31 fps.
All three runs passed the saved input, lighting, pose and final framebuffer
checks. The FLEX room remains below the 30 fps target.

### Temple pacing across desktop and virtual Android

The revised ending campaign's desktop ares replay recorded 256 timing windows
in Temple. The median was 31.07 fps, with 88 windows below 30. Its slowest
window was 15.77 fps at inputs 7,194–7,352 in FLEX. The virtual Android
audio-only replay recorded 259 windows with a 30.84 fps median and 98 below
30. Its 12.93 fps minimum at inputs 7,127–7,255 overlapped the same fight.
AC showed more sustained slowdown. Whole-room windows there had medians of
24.44 fps on ares (36 windows) and 22.93 fps on virtual Android (39 windows).
These rates describe emulated cartridge time.

The standalone room pacing probe also times CPU submission of room meshes
and objects, including waits for the render queue. It reports per-room visits
and mesh draws over the measured 512 draws. Pass `--require-submission` to
the fixture checker to verify the counts against room lighting and the time
against the elapsed interval. The first instrumented FLEX build contains the
same 214 DragonFS files as the earlier timing probe. Its timing run is queued.

The 512-draw FLEX cartridge replay reproduced its reviewed final picture and
all room lighting counters. Room mesh and object submission together took
9.54% of the 21.325 s interval. FLEX object calls took 0.981 s, FLEX mesh
calls 0.587 s and CURVE mesh calls 0.444 s. These intervals include queue
waits on the CPU. In a second run the overall draw calls took 4.843 s,
player updates 2.911 s, animation updates 1.073 s, sound effects 1.062 s,
and explicit pacing waits 4.076 s. The replay measured 24.01 fps. Room
submission is included in overall draw time.

### Animation work in the Temple FLEX fight

The engine now calculates an actor's horizontal speed and animation role only
when its animation controller will use them. Across 1,024 FLEX steps, the
number of evaluations dropped from 10,240 to 2,048. Old and new host builds
produced identical save snapshots at ticks 6,978, 7,194, 7,259 and 8,002.
All logged gameplay states and pickup/sound events matched between builds
through the nine regular stages and all nine bonus routes. The regular-stage
states also matched the recorded campaign reference. Cartridge frame-rate
measurements for this change are pending.

### Static friction work during Temple movement

The contact solver now evaluates the force required for static friction only
when the tangential speed falls below its existing threshold. The kinetic
friction calculation uses the same tangential velocity and force as before.
Over the standalone Temple route after 128 warm-up inputs, the host recorded
526,749 supported contacts. Only 207,171 required the change-in-force vector
and its square root. In 1,024 steps of the FLEX fight, 9,707 of 10,240
contacts required that calculation.

The host reproduced all logged states and pickup/sound events through the
nine regular and nine bonus routes. The FLEX replay produced byte-identical
snapshots at ticks 6,978, 7,194, 7,259 and 8,002. The cartridge timing run
uses the same DragonFS as the animation comparison. Frame-rate results are
pending.

### Consecutive slow windows through the Temple boss

The campaign room report now identifies the longest uninterrupted sequence
of timing windows below 30 fps and its ordinary input range. A menu, a gap
between room visits or a window at 30 fps or higher breaks the sequence. Each
window spans at least five seconds of cartridge time.

The revised ending campaign on desktop ares finished Temple with a median of
31.15 fps, with 73 of 252 windows below 30. The lowest was 22.35 fps in AC.
PLACE had the longest uninterrupted room slowdown, five windows over inputs
72,831–74,132. On the standalone virtual Android run, PLACE had seven
consecutive slow windows over inputs 72,726–74,388, with a 23.64 fps median
across its eight whole-room windows. ENTERT had eight consecutive slow
windows on Android and a 29.55 fps whole-room median. These are different
cartridge runs and renderer profiles.

A focused standalone test reopens a private copy of the PLACE save at tick
72,900 with 47,450 points, 69 treasures and two hats. The host matched all
1,153 states through tick 74,052, including the ordinary fight controls.
Two cartridge builds with identical filesystems test the cost of checking
visibility for pickup sounds. Temple has 99 pickup bindings among 139 object
sound bindings. Both virtual Android cartridges matched the restored host poses at inputs
128 and 1,152, the previous run’s 101 sound events and every pixel of
the final 320 × 240 picture. Over the same 512 measured draws, the original
took 22.555 seconds (22.70 fps) and the revised code took 22.413 seconds
(22.84 fps). Neither run met 30 fps. The room's dynamic lighting took
6.046 seconds in both runs across 458 cache misses. The production sound
loop now performs the pickup visibility check only when a rearmed binding
needs its visibility diagnostic.

The standalone pickup-audio cartridge subsequently cleared all 75,739
inputs on virtual Android with CXD4. It collected 84 treasures, displayed
the 65,450-point scorecard and restarted through Play Again. All 2,097 sound
requests matched the earlier full route, including 91 pickup events. The
mixer reported 39,802,368 stereo frames, zero clipped samples and zero
underruns. The median of 256 pacing windows was 31.125 fps. Seven consecutive
windows in PLACE remained below 30 fps.

An exact fixed-point calculation for the room palette then reduced measured
PLACE shading time from 6.046 to 5.941 seconds over the same 512-draw boss
interval. Total frame rate rose from 22.84 to 22.98 fps in this pair.
The host checked all 256 rows for white and tinted surfaces. The Android
test retained the same two checkpoint poses, all 101 sound events and every
pixel of the final frame.

### Contact and force-zone checks during particle motion

On virtual Android, two cartridge builds replayed the same 5,659 Cat Caves
inputs and produced identical gameplay and entity records and all 190 sound
requests. Skipping contact-plane setup when collision was disabled and
skipping velocity projection without contacts reduced cumulative particle
time from 5.230 to 5.155 seconds. Total cartridge time changed from 102.110
to 102.027 seconds for 2,832 draws. Both runs reported zero audio underruns
and clipping. This pair tested the earlier implementation of the contact
change on the Cat prefix.

The integrated solver retains the cached contacts used by stationary actors.
It also checks the player's or actor's position against each force zone's
bounds before looking up whether its event is enabled. Across Cat Caves
inputs 5,366–5,659 this avoided all 96,420 actor and particle gate lookups.
The host reproduced all 24,231 particle records, emitter clocks and the
serialized state at the end of the prefix. In the full Temple host route,
the player required 4,263 gate lookups out of the previous 125,903. The
full Cat route required 87,818 of 502,274 actor lookups and 41,666 of
247,162 player lookups.

The integrated build matched all 177 consecutive Lair boss snapshots
(2,518,960 bytes) after a cold restore. Nine earlier regular-stage saves
and twelve bonus saves reproduced all 232,878 subsequent states. On the virtual Android force-zone comparison, both 5,659-input Cat
runs used identical cartridge filesystems and produced identical gameplay
and entity CSVs, all 190 sound events and four complete pictures.
Cumulative particle time fell from 5.182 to 4.597 seconds. Across
2,832 draws, measured throughput rose from 27.79 to 27.97 fps. Both
runs reported zero clipped samples and zero audio underruns.
Across all nine regular stages and nine bonuses, both host changes reproduced
the 460,214 gameplay states as well as the pickup and sound event traces.
The 244 core tests passed.

## Camera-facing sprites in Temple and the campaign

Placed pearls and emitted sprites now share the camera's right, up and back
vectors. The first sprite drawn after a change of direction computes those
vectors. Each sprite still supplies its own center and scale.

The host comparison replayed 435,519 camera samples from the nine regular
routes and 39,016 from the native Mac Cat Caves and Rat recordings. Across
474,535 samples the direction changed 58,337 times. At six scales per sample,
all 2,847,210 complete floating-point transforms matched the previous renderer
byte for byte. These samples test the transform at a supplied center. The
separate Temple staircase picture comparison uses the placed pearl centers.

In an isolated Apple Silicon timing check with six positive-scale sprites at
each sampled view, the median CPU time over six alternating trials was 14.91 ms
with the previous calculation and 9.07 ms with shared axes. Cartridge frame
timing remains open. Both interactive ROMs rebuilt with their previous packed
filesystems, including 213 files for Temple and 2,736 for the campaign. Both
little-endian ROMs matched the canonical images after reversing each word.
The 244 core tests and 12 script tests passed. The paired sixteen-view virtual
Android picture results follow.

Both Temple staircase test cartridges finished the sixteen matched views on
virtual Android. All sixteen 320 × 240 RGB pictures matched pixel for pixel.
The instrumented draws visited 330 placed sprite poses and zero emitted
sprites. The revised path attempted 235 camera-basis calculations, including
preparation before the first draw. Cartridge frame-rate impact remains open.

## Catch-up ticks for players in slow rooms (December 2, 2026)

**Where the FLEX time goes.** `n4_ac_profile` is the room pacing replay
with the CPU section profile added. It now times each part of the live game
step, and `ac_after_draw` prints the report. The FLEX fight interval comes
from the current perfect Temple host route at tick 6,850, which still finishes
all 75,739 ticks with 84/84 treasures. In ares, per 16 ms game tick:

| Section | Per tick |
| --- | --- |
| Player physics | 3.45 ms (body posing 1.10, collision queries 0.59) |
| Particles | 2.50 ms (worst tick 35.9 ms) |
| Animation | 1.15 ms |
| Scene lights | 0.87 ms |
| Sound effects | 0.86 ms |
| Events, actors | 0.58 ms each |

Drawing costs about 7 ms of CPU per frame (scene 5.8, music pump 1.1,
HUD 0.4), and every drawn frame follows two logic ticks. So a frame needs about
27 ms of CPU before audio-mixer waits. The production replay
(`n4_ac_pacing`) measured **26.47 fps**: 512 frames in 19.35 s. The loop
does not skip ticks when it is late, so the game also ran in slow motion.

**Catch-up ticks.** With `MR64_CATCHUP`, when a further 16 ms tick is
already due during play, the live loop simulates the two ticks as one 32 ms
tick. Every physics step keeps its 10 substeps, so the merged tick costs
about as much as one ordinary tick. The original PC game used a variable
timestep, and its recordings include 24 and 32 ms ticks. The same FLEX
replay, consuming two recorded inputs per merged tick (`n4_ac_catchup`),
measured **29.64 fps**: 512 frames in 17.28 s for 16.38 s of game time. The
fight ends at the same game clock. Max finishes 0.08 units from the 16 ms
pose, so the exact-replay check correctly reports a different state.

The two player ROMs (`n4_play`, the standalone Temple, and
`n5_campaign_play`) enable it. Every fixed-input probe and evidence ROM keeps
exact 16 ms ticks, including the two probes that include `n4_play.c`. Host
routes are unchanged. Player ROM checksums therefore change from the
December 2 release builds. The private downloads need a rebuild before they
include this.

**AC and PLACE.** The same pair of replays, from the perfect route at tick
24,900 (AC) and tick 72,900 (PLACE, the boss room), in ares:

| Room | 16 ms ticks (`n4_ac_pacing`) | Catch-up (`n4_ac_catchup`) |
| --- | --- | --- |
| FLEX fight | 26.47 fps | 29.64 fps |
| AC | 27.43 fps | 31.26 fps |
| PLACE | 23.46 fps | 28.95 fps |

PLACE stays just under 30 because one tick plus its draw still costs about
34 ms. Its room lighting alone is about 11.8 ms per draw. Taking it to 30
needs cheaper drawing there, not more merging. All of these are ares
(emulated cartridge time) results. Phones and consoles are unmeasured.

**Half-rate room lighting in PLACE.** In the player ROMs (`level_light_half_rate`,
set where `MR64_CATCHUP` is defined), a room whose lights changed on the
previous frame reuses those colours for one frame before it shades again. A
light that keeps changing therefore updates at 15 Hz or faster, and a single
change appears at most one frame late. In ares, the PLACE catch-up replay went
from 28.95 to **31.31 fps**. PLACE shaded 234 of 512 draws (2.01 s), down from
458 (about 6 s). The fixed-tick replay still passes its exact check, with
final picture `524c98a1…`. Player ROM checksums change again; the private
download (00e72e2) does not include this yet.

**Campaign rooms in the same harness.** The room pacing replay can run another
stage's data inside the standalone shell:

1. Copy `staged/<level>` to `<fs>/t1`, adding Temple's `menu` and `player` folders.
2. Take a host route for that stage from `live_stage_route.sh` (its
   `input.bin`, `host.csv` and `sim`).
3. Run `MR64_PACING_LEVEL=<level> MR64_TREASURE_ENTITIES=1 bash scripts/n64/temple_ac_pacing.sh prepare OUT FS SIM INPUT HOST TICK android ROOM`.
4. Rebuild the cartridges with the campaign's lighting:
   `MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat`.

The standalone start now falls back to room 0 when the stage has no CANNY.

For Rat Race RBOSS (the boss fight, from the `rat_arena_ring` route at tick
32,400), the fixed-tick replay passes the exact host check at **18.80 fps**.
The catch-up build, with half-rate lighting, runs at **25.65 fps**.

Per tick in the profile build:

| Section | Per tick |
| --- | --- |
| Player | 8.1 ms (body posing 4.5, collision queries 2.0) |
| Animation | 2.8 ms |
| Actors | 2.2 ms |

Scene submission is 17 ms per draw, about 7.8 ms of it in objects. Skipping
`pose()` for undriven root bodies whose path clocks did not change is
exact: the Temple perfect route trace and entity log, and the Rat Race
`rat_arena_ring` trace, are byte-identical. It is worth only about 0.2 fps
here. RBOSS still needs cheaper object drawing and body posing to reach 30.

**Where the RBOSS body time goes.** Host counts over the fight show about
15 bodies posed every tick in `bodies_step`:

- twelve child bodies (model 18) of three parents in room 6, the FLOWER room,
  whose petals turn continuously;
- three root bodies in room 10.

`bodies_step` walks 282 moving bodies of 384 bytes each. An experiment that
skipped all `bodies_step` poses (wrong behaviour, not kept) raised the
catch-up replay from 25.65 to 27.98 fps. Most of that gain is likely
downstream rather than the pose arithmetic: stationary geometry keeps its
collision and matrix caches valid. Those rooms are visible from the arena, and
the original updates rooms it drew, so they keep moving. None of the posed
bodies' results contain denormal floats. The diagnostic counters are kept at
`/tmp/mr64-body-diagnostics.patch`, outside the tree.

**More campaign rooms (ares, same harness).**

| Stage | Room | Start tick (route) | 16 ms ticks | Catch-up + half-rate lighting |
| --- | --- | --- | --- | --- |
| Cat Caves | NEWJAG (boss) | 53,000 (`cat-cartlog-01`) | 31.24 fps* | 31.24 fps |
| Cat Caves | CHURLZ | 24,000 (`cat-cartlog-01`) | 30.59 fps | 31.25 fps |
| Dragonfly | WRITE | 5,600 (`dragonfly_live_finish`) | 23.19 fps | 31.48 fps |

\* The Cat Caves replay runs, but drifts about 1.4 units from the host route,
so it fails the exact check.

CCBHALLZ, the slowest Cat room in the earlier campaign report, is a hallway
the route passes through too quickly to sample.

**Host routes that fail on current `main`:**

- Lair: these failed only because they ran with `MR64_PLAYER_OPENING=1`. Run
  as `live_lair.sh` does (option off, staged `un`, `cat-tail.bin`
  header), `lair_n64_landings` finishes all 49,262 ticks at UNDONE on
  current `main`.
- Dragonfly: `dragonfly_live_finish` expected DROPIT and found JOINT at
  45,389.
- Spikes: `spikes_n64_complete` needs its own runner (`swimming.sh`
  entity list), not `live_stage_route.sh`.

The likely cause is the same moving-platform phase drift as Rat Race and Cat
Caves. Until they pass, Spikes (SKBROOM) cannot be sampled.

The Lair boss room (HBOSS, tick 40,000 of that route), in the `replay`
profile to match the route, passes the exact host check at **26.72 fps**. The
catch-up build runs at **31.27 fps**.

Note: the ordinary `temple_live_finish` host route now times out at the
NGCAVE portal (tick 1,933). It reaches NGCAVE without the 1,000-point CANNY
pickup, about 2.3 s earlier than the perfect route, and the rocking slab
leaves Max on the lower ledges. The perfect route (`temple_perfect_slide`),
which the release checks use, passes.

### Drawing the RBOSS rats (December 2, 2026)

Per-room submission timing in the RBOSS catch-up replay shows the time is in
drawing objects in the arena: 7.7 ms per frame, against 2.1 ms for the room
mesh. Timing each drawn object showed that three or four animated rats
(`RAT` and `BRAT`, 27 joints each) cost about 2.6 ms apiece per frame. Almost
all of that is sampling their limb animation for drawing, about 66 µs per joint.
Only 13% of those samples hit the shared pose cache, because every rat is on
its own frame. An experiment that drew the limbs in their rest pose (wrong,
not kept) ran at **30.03 fps**, so this sampling is the whole remaining gap.

The player ROMs (`n4_play`, `n5_campaign_play` and the `n4_ac_catchup`
probe, where `MR64_CATCHUP` is defined) now set `animations_fast_draw`.
Limb sampling for drawing then interpolates rotations with normalized lerp
and Kapoulkine's corrected blend factor ("onlerp"). Across spans from 0 to
180 degrees it stays within 0.045 degrees of the exact slerp, with no `acosf`
or `sinf`. Spans with a negative quaternion dot, none of which occurred here,
keep exact slerp.

- Gameplay sampling, attachment bones, the host and every fixed-tick evidence
  ROM still use the exact path. The approximate samples never enter the
  shared cache.
- On the N64 the animation reader now loads big-endian words directly
  instead of assembling bytes. This gives the same bits.
- The fixed-tick RBOSS replay still passes its exact check with the same
  final picture, `1260fdd5…`. All 244 core tests pass.

| Room (ares, catch-up + half-rate lighting) | Before | After |
| --- | --- | --- |
| Rat Race RBOSS | 25.65 fps | **27.20 fps** |
| Temple FLEX | 29.49 fps | 29.36 fps |
| Temple PLACE | 31.31 fps | 31.30 fps |

Each ares result repeats exactly on a rerun. FLEX is 0.13 fps lower: its
drawn keys sometimes hit the exact cache, which the drawing path now skips.
A version that probed the exact cache and kept a small cache for drawn
samples gave FLEX 29.44 but cost RBOSS 0.7 fps, so it was dropped.

Even without trig, a drawn sample still costs about 40 µs in ares. About 3 µs
goes to finding the track, 17 µs to the key search and position curve, and
25 µs to the three quaternion blends. The arithmetic is only a few hundred
VR4300 cycles, so the rest is probably ares's cost model for this code,
together with memory traffic. Real-console timing may differ either way.
Reaching 30 fps in RBOSS in ares would need fewer drawn samples (for example
updating limbs at half rate). That changes how the rats look, so it has not
been done. The diagnostic patch is kept at
`/tmp/mr64-anim-draw-diagnostics.patch`, outside the tree.

### Spikes skull fight on December 2

With engine `e2c59c88` on the Mac, the archived full-campaign T2 input
stream replayed through T2DOWN on the freshly built player-body host.
From tick 45,600 it stayed in SKBROOM for the complete 128-input warm-up
and 1,024-input sample. The cold host restored tick 45,600 and matched the
fresh run. In ares the fixed-tick cartridge passed the host position and
player-pose checks and drew 512 measured frames at **25.44 fps**. Its
final RGB SHA-256 was `7bba18103d87612129bb0e1bbb4a24d50b3875a1ab6c84f0b7d1c422eff0fcc2`.
The player catch-up cartridge drew 512 frames at **30.14 fps** (16.985 s)
with the campaign flat lighting, 256 SKBROOM shading passes and 256 reuses.
The corresponding private runs are under `build/pacing/skbroom` and
`build/pacing/skbroom-catch` in the finish-loop-dec02 worktree.

### RBOSS half-rate limb experiment

On macOS in ares, the private diagnostic replayed the same earned Pak and
controller window twice with catch-up enabled. The only rendering change
in the experiment reused local limb transforms on alternate draws. The
actor root continued to update on every draw.

| RBOSS configuration | Frames | Time | Catch-up fps | RBOSS object submission time |
| --- | ---: | ---: | ---: | ---: |
| Full-rate limbs | 512 | 18.791182 s | 27.25 | 3.005 s |
| Alternate-draw limb updates | 512 | 17.869352 s | 28.65 | 2.077 s |

Both issued 512 RBOSS mesh submissions and reused room lighting on 256
draws. The separate full-rate fixed-tick replay matched its recorded pose
samples and final RGB SHA-256
`1260fdd509f65f205b126996d133c212fc24ac96b8a83453e8ed901c5559ca5c`.
The experiment missed 30 fps. The player build retains full-rate motion.
The next profile should distinguish time waiting on the render queue from
CPU time preparing rat draw calls before reducing animation quality further.

### Short campaign room visits

The pacing diagnostic accepts an even input count after the room name in
`temple_ac_pacing.sh prepare`. The default remains 1,152. A short window
spends its first quarter warming up (rounded down to an even input count),
up to 128 inputs. Report the measured frame count alongside the rate.

Spikes on ares, macOS, Android player renderer with flat room lighting.
Each accepted row matched the cold host's fixed-tick position, yaw, stage
time and drawn-player samples and produced a visible final frame.

| Room | Measured frames | Fixed-tick fps | Catch-up fps | Fixed-tick RGB SHA-256 prefix |
| --- | ---: | ---: | ---: | --- |
| INCOME | 24 | 31.27 | 31.26 | `badd1e821236` |
| FOYA | 464 | 31.00 | 31.24 | `f769d83a6ba0` |
| WORKS | 512 | 31.26 | 31.26 | `261cd5a1c72f` |
| ENDOR | 512 | 30.80 | 31.25 | `3ee787d06406` |
| MAZER | 512 | 30.58 | 31.24 | `dc8799e1d3bf` |
| ESCAPE | 512 | 31.25 | 31.25 | `cae5406a2fef` |
| CONVOY | 512 | 30.70 | 31.35 | `67d794147fab` |

BENDER's cold host replayed tick 3811 correctly. In ares the cartridge's
position already differed at input 120 despite matching stage time and
heading. That window has no accepted timing result. Comparing movers and
player contact across the first 120 restored inputs is the next check.

### Spikes swimming and additional room timings

The BENDER recording starts with A held to swim. Confirming the title's
Load Game with A caused the menu to suppress the recorded swim input
until its first release. The timing cartridge now uses Start to confirm
Load Game. The original 480-input recording and Pak note then matched
the host at inputs 120 and 480, including player pose. At input 480 the
fixed cartridge reached (37.653236, 6.494289, −7.420704), stage time
68.637947. The final RGB SHA-256 was
`63751768304db8733e0cca54ce596f683575497c63589100bd9f226ea7504d72`.

Each row passed the separate fixed-tick host comparison in ares. Frames
exclude the warm-up. Both rates use the Android renderer on the desktop
emulator.

| Spikes room | Frames | Fixed fps | Catch-up fps |
| --- | ---: | ---: | ---: |
| BENDER | 180 | 31.27 | 31.27 |
| BEACH | 512 | 31.25 | 31.25 |
| BALL | 112 | 31.23 | 31.23 |
| BOPPER | 320 | 31.24 | 31.24 |
| LILINK | 105 | 31.22 | 31.22 |
| MCEAST | 209 | 31.27 | 31.28 |
| HOEAST | 108 | 31.23 | 31.23 |
| ELBOW | 132 | 31.32 | 31.26 |
| FUNNEL | 209 | 31.25 | 31.25 |
| SKALLEY | 399 | 31.25 | 31.25 |
| DUH | 309 | 31.25 | 31.25 |
| DIVER | 349 | 31.25 | 31.25 |
| CROSS | 124 | 31.25 | 31.25 |
| WELL | 260 | 31.25 | 31.26 |

### Campaign room coverage

On the 16 ms host, the nine normal stages have continuous controller-driven
visits suitable for timing in 317 of 331 room records. The nine bonus stages
have visits in 12 of 13. On December 3, all 329 prepared Controller Pak
samples passed a second check against the original continuous host traces.
Each replay used 24–1,152 ordinary controller inputs. Every button value
matched, the current room stayed the same throughout, and the position,
yaw and stage clock matched at both the warm-up and final inputs.
Of these windows, 275 matched a perfect route, 46 a previously recorded
campaign route and eight one of the four detours below. For every room,
the startup tables of the fixed and catch-up cartridges pointed to a
byte-identical DragonFS image. All 329 pairs matched their staged
filesystem image, including the ordinary controller stream. The ares
tables give measured cartridge frame rates.

Eight PRELOAD records supply assets. The host routes do not enter Temple's
BETTY, BOB or SUE, the Circus and Spikes SUE records, or Halls OUTSIDE.
Monkey's DOWNDROP is an alternate end trigger with no incoming room link
in the converted graph. The normal route finishes through TOAPE. See
[Monkey's room graph](CAMPAIGN_ROUTES.md).

Four ordinary-input detours supply seven of the normal-stage visits.
Set `MR64_PACING_ROOM` to the selector below, then run
`sim_feedback.py fixtures.campaign_room_pacing` with the stage's original
recording, `--dt .016`, the perfect route's `--inputs-from` file and
the listed `--inputs-through` count. Record the resulting host trace and
input stream together.

| Stage | Selector | Perfect-route prefix | Additional rooms visited |
| --- | --- | ---: | --- |
| Spikes | MZLEFT | 37571 | MZLEFT, MZL1, MZL2, MZL3 |
| Spikes | MZHOOK | 38202 | MZHOOK |
| Rat Race | RESET | 2499 | RESET |
| Lair | PIT | 32040 | PIT during the fall from FLATSLIT |

Run `n64/tools/campaign_room_windows.py LEVEL_BIN STAGE TRACE [TRACE ...]`
with the converted level and the ordinary host traces for that stage.
Each entry identifies the trace, starting tick and even input count for
`temple_ac_pacing.sh prepare`. A null entry means none of the supplied
visits is long enough. Use the controller file paired with the chosen trace.

With the same lighting and stage settings used for preparation, run both
commands on the prepared directory. The first checks both endpoints and
drawn-player poses against the cold host. The second uses the catch-up
player, which can merge ticks under load. Each writes measured frame count,
elapsed time, fps and final framebuffer hash in a fresh run directory.

```sh
export MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat
bash scripts/n64/temple_ac_pacing.sh run "$out"
bash scripts/n64/temple_ac_pacing.sh catch-up "$out"
```

For a catch-up sample below 30 fps, run
`bash scripts/n64/temple_ac_pacing.sh profile "$out"` with the same environment.
The instrumented cartridge records time and call counts for 16 CPU sections
between the warm-up and final draws. It also samples RSP and RDP activity
every millisecond. Its `pacing.json` includes both sets of counters.
Use the uninstrumented catch-up run for the reported player frame rate.

On December 3 the 512-frame full-rate-limb RBOSS window in ares gave
26,694 one-millisecond samples. The RSP was active in 10,767 (40.3%) and
the RDP in 9,663 (36.2%). The instrumented run spent 13.88 ms/frame in
scene submission, including 6.34 ms/frame submitting objects in RBOSS.
Player updates took 7.77 ms/frame, animation 2.92 and the completion fence
15.95. Section timings can overlap GPU work. Together with the alternate-limb
comparison above, these measurements support testing cheaper CPU submission
for the rat bodies while keeping full-rate animation.

The room runner now requests a normal macOS quit after a completed sample.
In a separate dirty-Pak test, the timer and normal-quit paths saved the same
12,812-byte generation-1 note (CRC `a2271c6a`) and produced byte-identical
Controller Paks in ares. Wall times were 35.71 s and 4.64 s. A clean process
exit is required for the normal-quit receipt. The 31-second autosave wait
remains available when a native quit is unavailable.

### Optional room timings in ares

On macOS the Android player renderer used flat room lighting. The fixed
cartridge matched the cold host position, yaw, stage time and player pose
in each room. Both modes produced a visible framebuffer and accounted for
every measured room draw. The PIT sample covers the fall before respawn.

| Stage | Room | Frames | Fixed fps | Catch-up fps |
| --- | --- | ---: | ---: | ---: |
| Spikes | MZLEFT | 48 | 31.25 | 31.25 |
| Spikes | MZL1 | 34 | 31.28 | 31.28 |
| Spikes | MZL2 | 44 | 31.26 | 31.27 |
| Spikes | MZL3 | 103 | 31.27 | 31.26 |
| Spikes | MZHOOK | 59 | 31.26 | 31.26 |
| Rat Race | RESET | 108 | 27.92 | 31.46 |
| Lair | PIT | 31 | 31.27 | 31.28 |
| Spikes | SKALLEY2 | 409 | 31.25 | 31.25 |

### Fixed-clock timing during the earned Rat Race campaign

The New Game cartridge that earned GEMBOX also logged live frame rates
through eight normal stages in ares on macOS. Each sample matched the
ordinary host's position, stage clock and lives. The table gives the
slowest interval spent entirely in one room in each stage. These rates
include live campaign work on the fixed-clock diagnostic. Use the named
input ranges to reproduce the workload when profiling the catch-up player.

| Stage | Single-room / total intervals | Slowest room | Ordinary inputs | Fixed campaign fps |
| --- | ---: | --- | ---: | ---: |
| Temple | 179 / 249 | FLEX | 7203–7345 | 14.37 |
| Cat Caves | 186 / 226 | CCBHALLZ | 37546–37697 | 15.08 |
| Lair | 131 / 176 | CONNIE | 39013–39217 | 20.36 |
| Dragonfly | 165 / 213 | WRITE | 5988–6130 | 14.31 |
| Monkey | 147 / 184 | HUBEAST | 8358–8587 | 22.91 |
| Circus | 102 / 141 | HALLA | 9262–9443 | 18.13 |
| Spikes | 102 / 170 | SKBROOM | 50982–51167 | 18.49 |
| Rat Race | 127 / 172 | RBOSS | 44536–44698 | 16.39 |

Run `campaign_room_pacing.py` on the earned Rat campaign log and each
stage's matching host CSV. The earned-bonus diagnostic marks stage entry
and exit with images. The ending diagnostic also emits audio markers.

### Room records without a host timing window

The eight PRELOAD records have no incoming or outgoing room links. The
six scenery records each contain four triangles and have no outgoing
room links. None became the current room on the checked host traces.
Monkey's DOWNDROP has collision geometry and a finish action. Its bounds
overlap TOAPE. On the perfect host route Max is inside those bounds on
267 updates, first at tick 439 and last at tick 72734. TOAPE remains
the current room on all 267 updates. Its corridor floor is at y = −9.93.
The normal route finishes through GONER.

### Main-menu release gameplay checks

Three private room cartridges built from `137475f5` replayed the same Pak and controller inputs in ares on macOS after the title change. The fixed-tick player matched the host endpoints and player poses. Its final RGB image also matched the earlier fixed cartridge in all three rooms.

| Room | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | ---: | ---: | ---: | --- |
| RBOSS | 512 | 18.54 | 27.20 | `1260fdd509f6` |
| SKBROOM | 512 | 25.22 | 29.94 | `7bba18103d87` |
| FLEX | 512 | 25.13 | 29.25 | `dfaf1fbdf4ef` |

SKBROOM was close to 30 fps in both runs (30.14 earlier, 29.94 here). In the release interval, scene submission took 8.78 ms/frame, player updates 6.40, and waiting for graphics completion 9.51. Submitting SKBROOM objects alone took 3.90 ms/frame. Measure the individual skull and moving-object submissions before changing their draw work.

FLEX object submission took 4.48 ms/frame of the 7.70 ms/frame spent submitting the scene. Waiting for graphics completion took 9.13 ms/frame. Time the individual FLEX object draws and their state changes to isolate the largest submission cost. The full-rate RBOSS recheck measured 27.20 fps. Its earlier matched-window section and rat-limb comparisons identify the rat submissions as the next target.
