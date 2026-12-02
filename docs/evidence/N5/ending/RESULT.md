# Campaign finale playback

The native reference plays the original FINAL.SMK through all 1,530 frames before advancing to results. The disc file contains 320×200 Smacker video and 22,050 Hz stereo sound over 101.99 seconds. [Native finale and campaign return](../../M7/native-progression/RESULT.md)

Two fresh encodes and cartridge builds included the complete movie beside the eight default and nine bonus stage records. The H.264 stream has 1,530 frames at 320×192 with pixel aspect 24:25, retaining the original 8:5 display ratio. The separate VADPCM track retains stereo at 22,050 Hz. A fixed single encoding thread made both streams and the complete cartridge byte-identical across builds. Comparing every decoded video frame with the resized Smacker reference at the same frame index gave mean SSIM 0.950683.

| Component | Bytes | SHA-256 |
| --- | ---: | --- |
| Video | 4,684,724 | 058ad0ced040668abb1b789175408df4fdb5da7ff8fa9372a81db29f3ef42b64 |
| Audio | 2,307,429 | 777427f02dc4a8f9664a9a60c5190d9a7838b62f9ea872c12ef28b28945d1adb |
| Playback diagnostic with stage filesystem | 48,283,648 | 85bb546010d5ed68dea286d9b348befa134ea95ef0468d01704dfc8258995863 |

Build with the pinned SDK and a previously assembled stage filesystem.

```sh
bash scripts/n64/campaign_ending.sh build/n64/campaign-assets/map-label-a finale
python3 scripts/n64/run_ares.py build/n64/campaign/finale/n5_campaign_ending.z64 \
    build/n64/campaign/finale/ares --audio SDL --timeout 360
python3 n64/tools/check_ending_frames.py build/n64/campaign/finale/fs/ending/FINAL.h264 \
    build/n64/campaign/finale/ares
```

The diagnostic enters the movie directly, measures presented frame order and the audio mixer position, and checks return after the last frame. The production campaign still needs an earned Halls exit to invoke the movie and return to results.

In ares v148 with 8 MiB and SDL audio the diagnostic presented all 1,530 frames in order, with zero skipped indices. Frame 1,529 was presented at 101.933 movie seconds, 101.936 seconds after the first frame on the guest clock. The stereo channel reached 102.002 seconds and stopped naturally. The original unpaced test presented the same pictures but only mixed 52.313 seconds of sound. The revised playback fills free AI buffers while waiting for each picture's sound time. Two captured N64 framebuffers were compared with independent decoding at frames 300 and 1,450. Their rendered RGB channel values differed from the desktop decoder by 0.83 and 0.72 levels on average out of 255. The private capture sheet is in the campaign-hud-integration worktree at `build/ending/n64-finale.png`.

## Finale in the normal playable cartridge

The campaign assembler now encodes the full movie into the playable filesystem. The build extracts both linked streams from the big-endian production cartridge and compares every byte against staging. The playback diagnostic reuses those staged streams. Compatibility with older private campaigns is retained by encoding the movie when their staged ending is absent.

In the build based on 2bd80ec, both byte orders were 48,627,712 bytes. The production .z64 SHA-256 was `136bba35547faf5c0cf404ffaa07bbf98801aa45b8c8f376978a4d7f646ab2c3` and the .n64 was `23b6ef3f96c9d749c39ca52574ea6807b5c105cae89d1f05f21114989aeca513`. The production and playback builds used identical 48,068,832-byte DragonFS images with SHA-256 `ab5be8d79dd88a927a407d8352eb827867c687c78e9c096ed6c888a945bc9b91`. The asset-check cartridge opened all eight included default stages and nine bonuses in ares.

Playback from that filesystem presented frames 0 through 1,529 without a skipped index. Elapsed guest time was 101.936 seconds, with stereo audio ending at 102.002 seconds. Mean absolute RGB error at frames 300 and 1,450 was 0.8334 and 0.7229 levels out of 255. The log also reports three RSP cache-coherence warnings. Both reported CPU instruction addresses resolve to the SDK decoder function `h264bsdMarkDecRefPic`. The physical-console effect remains unknown. The normal campaign still needs Halls assets, the earned exit and the return to results. Private receipts are in the assembled-finale-assets worktree under `build/n64/campaign-assets/with-finale` and `build/n64/campaign/shipping-final`.

## Earned WSTART exit, movie and return to the campaign map

The normal-entry host route defeated the Halls boss and carried his key to the west exit. The 8 MiB assembled diagnostic cold-loaded its private 14,046-byte Halls note through the ordinary title selector and consumed the last 50 controller samples at 16 ms each. The authentic WSTART completion event opened the finale. At release, the cartridge had 31,500 points, 17 treasures and one hat.

All 1,530 pictures arrived in order. The last presentation was at 101.933 seconds. The stereo cursor reached 102.002 seconds and the mixer reported the channel had stopped. After the movie, the cartridge reconstructed Halls, restored its earned state and displayed the real results panel. It showed 17/69 treasures, 31,500 stage points, a 5,000-point health bonus, zero spare-hat points and a final score of 36,500. The ordinary Stage Map choice selected Halls in the ninth position with that same score.

Four RSP cache-coherence warnings occurred during movie playback. Three point to the SDK's h264bsdMarkDecRefPic and one to allocator bookkeeping at startup. Physical decoder behavior remains unverified. The native boss's autonomous attacks and damage windows remain separate from this earned-exit integration check. The two reviewed cartridge framebuffers are next to the private nine-stage preview, and the full log is under `build/earned-finale/ares` in the nine-stage-integration worktree.

## Coherent ending playback from the earned Halls exit

The pinned decoder’s RSP reads a rectangular reference block before filling pixels beyond the picture edge. The assembled build now supplies dedicated uncached space on both sides of each reference picture. The allocator change applies only to the decoder’s pixel storage. Its movie, soundtrack and all eighteen stage datasets are byte-identical to the Roller campaign filesystem.

On ares the earlier standalone playback reported three dirty-cacheline reads and the earned Halls exit reported four. Both paths now complete with zero such reports. The playback diagnostic showed all 1,530 pictures with zero skipped indices, the last at 101.933 seconds and the stereo finish at 102.002 seconds. Mean RGB errors at pictures 300 and 1,450 remained 0.8334 and 0.7229. Run `n64/tools/check_ending_frames.py MOVIE ARES_CAPTURE_DIRECTORY --require-coherent` to include the new log check. The previous warning-bearing log fails this gate.

The earned diagnostic loaded a private copy of the Halls note, accepted all 50 ordinary inputs to WSTART, played the movie, restored 31,500 stage points, 17 treasures and one hat, and returned to the ninth map slot. Its results and map screenshots matched the prior captures byte for byte. Console playback still needs a physical test.

Two fresh 53,526,528-byte production builds reproduced the SHA-256 hashes `448d77d18bf8108c645bac70fe3bb86801dda5bdb14ff4f070863d84ad1c1846` (.n64) and `b3e42449a49ebad2cdce4d1bff980bb0c93941d692ab94c4300ace5c4ee15014` (.z64). Gopher64 opened all eighteen stage datasets in the asset audit. The production ROM saved through Pause and loaded the same 12,812-byte note in a new process, CRC 87ccc8d9 at 1.728001 stage seconds. The private handoff is in `build/n64/review/campaign-finale-20261129`. Detailed receipts are under `build/final` in the finale-dma worktree.

### Fidelity to the retail finale

The 7409724 production campaign's linked movie and stereo audio were extracted
with `dumpdfs -e` and compared with the original FINAL.SMK. All 1,530 pictures
were compared in presentation order after resizing the retail 320×200 picture
to the cartridge’s 320×192 output with bicubic sampling. Mean absolute RGB
error was 4.59 levels out of 255 across the movie. Picture 1,372 had the
largest per-picture mean error at 7.04 levels. The two captured ares
framebuffers at pictures 300 and 1,450 differed from the resized retail images
by 5.59 and 6.16 levels. The captured diagnostic used the exact same movie
bytes as the production cartridge.

The SDK reference decoder’s uncompressed audio came from an encode that
reproduced the linked WAV64 byte for byte. Both the original and the decoded
ending contained 2,248,858 stereo frames at 22,050 Hz. Compared at the same
sample index, the signal-to-noise ratio was 27.41 dB on the left and 25.81 dB
on the right. These figures measure source conversion. The campaign mixer and
physical listening have separate checks.

Run `python3 n64/tools/check_ending_source.py FINAL.SMK LINKED_ENDING_DIR ARES_CAPTURE_DIR --converter PATH_TO_AUDIOCONV64`
with the project’s Python environment, FFmpeg and the pinned SDK. The existing
`check_ending_frames.py --require-coherent` also checks the ares log and its
rendered captures against a desktop decode of the encoded movie.

### Playing the soundtrack through the final black picture

The last encoded picture is black. The retail soundtrack still has signal in both channels over the last 50 milliseconds before 102 seconds. After resampling to 22,050 Hz its peak magnitudes in that interval were 2,193 on the left and 1,854 on the right. The mixer cursor can reach the end of the file while the audio interface still has buffers to play. The SDK disables the refill interrupt when closing audio and waits for DMA already submitted to hardware. The player now waits for the software queue to empty before closing audio and restoring Halls. A stalled device has a two-second timeout. The ending diagnostics report how many buffers remained when the movie returned and how many remained after the wait.

The new player and the ordinary campaign build produced the same 62,373,888-byte big-endian ROM (SHA-256 `b3fe397426c0c09542a7a73b97f0d4c096b8babe481aa6e687047505e276cd9b`). All 2,736 files matched staging. The 1,530-picture movie and stereo WAV64 also matched both New Game replay ROMs byte for byte. A fresh retail comparison reproduced mean RGB error 4.59 and stereo signal-to-noise ratios of 27.41 and 25.81 dB. A host test exercised an empty queue, four draining buffers and the timeout. A fresh process loaded a copy of the 14,046-byte Halls Pak and replayed the final 50 inputs to WSTART, earning 31,500 points, 17 treasures and one hat.

The ending diagnostic now retains a moving grid of 48 RGB pixels from every rendered picture, alongside the two complete framebuffer captures. After an ares run, use `python3 n64/tools/check_ending_pixels.py LINKED_FINAL.h264 ARES/log.txt` for the grid and `check_ending_frames.py --require-coherent` for the full pictures. The grid comparison rejects missing picture indices, a mean error above two RGB levels across the movie or a mean error above 16 in one grid. A desktop reference with the two actual cartridge captures inserted passed. Inverting one reference grid failed at the affected picture, and removing a grid also failed. The newly instrumented cartridge playback and the earned-exit queue-drain measurement are pending.

### Virtual Android ending from the earned Halls save

A single Android New Game cleared all nine regular stages and then stopped at the diagnostic's frame-order check just after movie frame zero. In the separate movie-only test on the same virtual Android 15 ParaLLEl-N64 core, the original player presented 1,526 of 1,530 pictures. Its largest forward skip was one frame. The SDK's default frame-skipping decision uses the mixer cursor, including samples still in the playback queue. The game's own picture callback already waits against the audible position.

The campaign and movie diagnostic now disable the SDK's additional frame skipping. The same movie-only test presented all 1,530 pictures in order. A separate cold launch loaded a copy of the earned Halls Pak (generation 26,850, CRC `5871b6a2`). Fifty ordinary inputs reached the exit. The ending presented 1,530 pictures, audio ended at 102.002 seconds, and all eight queued buffers drained. The results retained 31,500 points, 17 treasures and one hat. The ninth map slot reopened. The device log supplied complete results and map framebuffers. This corrected cartridge still needs a continuous Android New Game run.

The movie-only diagnostic still missed its elapsed-time target of 101–103 seconds: both configurations measured 105.960 seconds. Against the encoded reference, the corrected Android framebuffer at picture 300 differed by 14.70 RGB levels on average and picture 1,450 by 33.22. The target is at most two levels. The same two pictures on desktop ares previously met that target. Full-grid diagnostics now write each set of 48 RGB samples as two short messages to fit the Android logging limit. The checker continues to accept complete older logs and rejects missing, duplicated or truncated halves.

### Uninterrupted virtual Android New Game through the ordered ending

The assembled diagnostic on virtual Android 15 with ParaLLEl-N64 started at New Game and played through all nine regular stages, the ending, Halls results and the map. All 1,755 scheduled gameplay states, 170 music requests and 373 pickup sounds matched the host route across 435,510 controller inputs. Halls finished with 32,000 points, 18 treasures and one hat. The movie presented 1,530 pictures. Its last picture timestamp was 101.933 seconds, its final audio timestamp was 102.002 seconds and its audio queue drained. The game restored the earned results and selected location nine on the map. This run used the corrected ending build before the later first-person falling animation changes.

The gameplay mixer submitted 235,200,512 stereo frames with zero clipped samples and zero mismatches across 328,704 audited samples. The strict audio gate failed on 18 underruns. Each followed a diagnostic capture at a stage entrance or results screen. Measuring the same route without synchronous framebuffer dumps remains necessary to distinguish capture overhead from gameplay audio problems. Physical Android controls and physical N64 completion remain open.

For an independent audio check, set `MR64_CHAIN_AUDIO_ONLY=1` when building the `n5_full_campaign_ending.z64` diagnostic in a fresh object directory. It still requests the same draws and reports the stage audio boundaries. It omits the eighteen serial framebuffer transfers. The default and audio-only variants of the authored-fall build contain byte-identical DragonFS data. Both retain the audio-boundary markers, and only the default executable contains the framebuffer marker. Run the ordinary ending-chain and chain-audio checkers against the completed log.

### Android decoder color planes

A ParaLLEl-N64/CXD4 diagnostic sampled the decoder's output buffers at
128 positions on each of pictures 300 and 1,450. A desktop decode of the
linked H.264 movie supplied the same Y, Cb and Cr coordinates. The average
absolute errors in 8-bit levels were:

| Picture | Y | Cb | Cr |
| --- | ---: | ---: | ---: |
| 300 | 1.52 | 0.00 | 19.33 |
| 1,450 | 29.91 | 0.04 | 12.18 |

The discrepancy is visible in the decoded samples as well as in the final
RGB pictures. On picture 300 all 128 Cb samples matched exactly, while only
two Cr samples matched. On picture 1,450, 125 Cb samples and two Cr samples
matched. An all-intra encode also exceeded the two-level RGB target at both
pictures when compared with its own desktop decode.

Set `MR64_ENDING_PLANE_TRACE=1` when building `n5_campaign_ending.z64` in a
fresh object directory. Run `python3 n64/tools/check_ending_planes.py MOVIE LOG`
to measure the three planes. The checker rejects missing, duplicate and
truncated rows. This diagnostic measures two pictures. The all-picture RGB,
playback timing and earned-exit checks remain separate.

Across all 1,530 Android pictures, 1,528 sampled grids exceeded a mean error
of two RGB levels. The mean was 30.05 and the worst grid was picture 32
(155.33). The all-intra encode had a mean of 28.15 and every sampled picture
exceeded two. Both tests already diverged on picture zero. That picture
decodes on desktop to uniform Y=0, Cb=128, Cr=128 across the full image.
Both Android captures produced the same grayscale ramp on all six sampled
rows, with column values 0, 80, 110, 121, 127, 128, 128 and 128. This gives
a first-picture test that can distinguish decoder changes without playing
the whole movie.

The grid checker reports color measurements whenever all 1,530 grids are
complete. It still returns failure if either the playback check or color
check fails. The standard New Game and Boss Start tour command also verifies
that the ending soundtrack drains before Halls is restored.

### Uninterrupted Android campaign audio through the final map

The screenshot-free campaign diagnostic on virtual Android 15 with ParaLLEl-N64
and CXD4 passed the complete New Game, gameplay mixer and ending-drain checks.
All nine regular stages cleared on 435,510 controller inputs. All 1,755
gameplay checkpoints, 170 room music requests and 373 pickup sounds matched
the host. Across all nine stages, all 15,199 effect requests matched the
earlier screenshot-enabled Android run, including their gains and pitch.

The gameplay mixer submitted 235,041,792 stereo frames with zero clipped
samples and zero underruns. All 319,488 samples audited against the AI buffer
matched. Peak magnitude was 18,971 and RMS was 1,030.8493. Halls accounted
for 17,827,840 stereo frames between its first and last inputs.

The ending presented all 1,530 pictures in order. On its final picture, movie
time was 101.933 seconds and the audio cursor was at 102.002 seconds. All
eight remaining audio buffers drained. Halls results reopened with 32,000
points, 18 treasures and one hat, followed by the ninth map slot. This run
establishes gameplay audio continuity for this virtual-device configuration.
The separate ending color measurements and physical-device checks remain open.

### Ending color with ParaLLEl-RSP on virtual Android

Switching the RSP backend in the Android ParaLLEl-N64 core changed the result
for the same diagnostic cartridge (SHA-256
`ed22fa4037b73586b3af9caf2e24059f1d6b9579856df41f96cb5a2539e7520e`).
ParaLLEl-RSP reproduced all 768 Y, Cb and Cr reference samples from pictures
300 and 1,450 exactly. Across the 1,530 RGB grids its mean absolute error was
0.66 levels, compared with 30.05 using CXD4. Its worst grid averaged 3.79
levels on picture 429. This passes the movie color thresholds.

Both backends presented the entire sequence in order, ended the soundtrack at
102.002 seconds and drained all nine queued audio buffers. Both measured
105.945 seconds elapsed, outside the 101–103 second playback gate. A separate
CXD4 first-picture test serialized decoder macroblocks and reproduced the
same incorrect grayscale ramp in the decoded luma and RGB samples.

The two interactive production ROMs in the aca8a62 ZIP also booted, entered
the Temple cave and reopened their own Controller Pak notes in fresh Android
ParaLLEl-RSP processes. Temple restored 15.199862 seconds and delivered 55,458
stereo frames after loading. The campaign restored 15.167862 seconds and
delivered 55,390. The notes had the same sizes and CRCs as the corresponding
CXD4 runs. These tests cover normal entry and save/load with ParaLLEl-RSP.
The uninterrupted nine-stage Android campaign replay used CXD4.

The ending diagnostic now records guest elapsed time every 150 pictures,
the longest interval spent outside the picture callback, the AI output rate
and queue depth. It counts callback arrivals with a still-playing channel and
an empty queue. After the final picture it separately times the return from
movie playback and the final audio drain. The same ordered-frame, soundtrack
and 101–103 second playback checks still apply.

Two independent controls can distinguish soundtrack drift from time spent
decoding or draining the movie. Build the game-data-free audio clock cartridge
with `bash scripts/n64/build.sh n5_audio_clock.z64`. It submits a known count
of silent stereo samples at the ending's 32 kHz setting, waits for the last
DMA buffer to drain and reports the guest microseconds, actual sample rate
and observed empty queues. The expected duration in seconds is the reported
sample count divided by the reported rate. Its Android run is queued.

`n64/tools/measure_ending_soundtrack.py ORIGINAL_MOVIE CAPTURE.wav` searches
for two-second passages from the original audio in the frontend's recorded
stereo output. It reports a position and correlation for each passage at
20 ms resolution. This comparison uses audio received by the frontend rather
than game-reported mixer positions. In a control with 600 ms of added silence
and half gain, all twenty passages matched the expected position exactly.
A second control slowed the soundtrack by a factor of 22,050/21,225 and added
the same silence. All twenty positions fell within 30 ms of the expected
passage-center timing. An actual Android soundtrack capture is queued for the
ROM that passed the ParaLLEl-RSP color check.

The paired desktop ares replay of the revised ending cartridge completed
the first seven stages from New Game and entered Rat Race. All 1,471
scheduled checkpoints across 365,251 controller inputs matched the host,
along with 142 room-music events and 320 pickup sounds. The fifteen complete
entrance and exit pictures matched the virtual Android replay pixel for
pixel. The ending drain on this desktop run remains pending.

### Retiring the last soundtrack buffer on desktop and virtual Android

On the focused desktop ares movie test the soundtrack reached 102.002 s
and the last frame was number 1,529. All 1,530 frames were presented in
102.056 s. The software FIFO retained one submitted silent buffer, with all
soundtrack data retired. The moving grid averaged 0.66 RGB levels of error
against the encoded movie over 73,440 sampled pixels. Complete frames 300
and 1,450 averaged 0.83 and 0.72 levels respectively.

The focused Halls return cartridge cold-loaded the same earned note on ares
and on virtual Android with CXD4. After 50 controller inputs both played the
movie, drained eight queued buffers down to the single silent buffer, restored
31,500 points, 17 treasures and one hat, then accepted the final map selection.
The two complete 320 × 240 pictures of the results and map matched between
emulators at every pixel. The revised full New Game replay is a separate test.

Android's CXD4 movie-only run still missed the pace and color targets. It
showed all 1,530 pictures in order but measured 105.960 s, with 30.01 levels
of mean RGB error on the moving grid. In the earlier ParaLLEl-RSP frontend
stereo capture, the initial sample-rate estimate changed to 32,006.451 Hz
before the first sample. Decoding all 3,367,360 stereo frames at the rounded
rate adds less than 1.5 ms of duration error. All twenty source passages
matched within 40 ms of their original positions (lowest correlation 0.777).
The separate AI-only control took 20.767 guest seconds for 640,000 samples
at a reported 31,995 Hz, with zero observed queue gaps. The guest stopwatch
and the frontend audio capture measure different clocks.
