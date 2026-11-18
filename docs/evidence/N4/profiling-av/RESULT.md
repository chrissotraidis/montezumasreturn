# N4 — measured replay and retained audiovisual windows

**PASS for the measured full-run average, conservative memory bound,
state/event checks and four actual paired capture windows. N4 remains
partial.** This is not a continuous video or a claim of zero frame hitches.

## Inputs and reproduction

- MacBook Air M2, Mac14,2, 24 GB, macOS 27.2.1; ares 148.
- Source: `75b1db4` on `codex/n64-profile-av`; converter and normal pinned
  SDK/Tiny3D. The rejected profiling SDK copies are separate and ignored.
- U.S. V1.29W disc SHA-256:
  `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
- Command (private Python environment and Xcode SDK as in N64_RESUME):
  `bash scripts/n64/temple.sh profile-av-indexed n4_av`.
- Private artifacts: `build/n64/campaign/profile-av-indexed/`; retained
  PNG/WAV windows in its `captures/`. No game-bearing artifacts are committed.
- ROM: 4,915,200 bytes, SHA-256
  `077dfe11a134da09166cc4b385a2632bb96f75152b5e4a70eee4b361865c845e`.
  The directory's `hashes.txt` records every binary bundle/audio stream and
  controller input hash; `assets.log` records the fresh conversion budget.

The runner regenerates the host controller input, builds from fresh
conversion, runs ares with video synchronization and CoreAudio, extracts
all campaign rows and applies the existing native/order/audio gates.
[The measurement design](../../../N64_PROFILING.md) describes the probes,
allocator wrappers, sampling, capture timing and limitations.

## Gameplay and capture checks

All **25,785** campaign rows match the host with zero position error at
recorded precision (2e-6 tolerance). Native checks pass all 28 room
transitions, 14 score changes, four kills, 3 → 2 hat loss/regeneration,
preserved enemy damage and SEEYA state 4 with 12,700 points. Thirteen room
music requests and fifteen portable pickup-sound bindings pass. The route
emits 937 effect cues, eleven voice steals and zero rejected cues, matching
the preceding effects implementation.

Four completed framebuffers and actual AI-buffer windows are retained in
RAM during play and transmitted after timing/playback stop. Each window
contains 64,000 stereo frames at 31,995 Hz (2.000313 seconds).

| Window | Request tick / stage seconds | Rendered frame | AI start sample | Peak / RMS |
| --- | --- | --- | --- | --- |
| Opening | 1 / 0 | 0 | 0 | 3,990 / 361.78 |
| First enemy hit | 3,798 / 63.095688 | 1,900 | 2,027,520 | 7,562 / 1,168.90 |
| First Gog hit | 23,675 / 385.644714 | 11,844 | 12,426,752 | 10,253 / 1,968.51 |
| Exit | 25,785 / 419.386169 | 12,900 | 13,431,808 | 8,727 / 1,886.33 |

The opening request precedes the first completed frame; the metadata is
request timing, not a claim that the image precedes the first input tick.
AI generation is ahead of actual playback by the normal queue latency.
The final state is held for the exit sound window without advancing the
finished campaign. This does not claim sample-exact image/audio alignment.

All four images were inspected: CANNY opening, FLEX eagle combat, Gog in
PLACE with the checkpoint HUD, and the SEEYA completion panel showing
12,700 points/two hats. They are byte-identical to the corresponding images
from the slower `profile-av-complete` run. The treasure HUD still says 83;
the native 84 total remains an explicit fidelity issue.

The opening music matches ARRIBA's expected decoded/faded waveform:
correlation 0.983928, SNR 14.742 dB, delay -1 sample; thresholds are 0.90,
10 dB and ±64 samples. Every retained window is non-silent and unclipped.
The complete mix reports **13,495,808 frames, peak 18,062, RMS 1,698.44,
zero clipping and zero starvation**. Worst buffer pumping is 9.832 ms.
`captures.json`, `opening-waveform.json` and `audio-counters.json` contain
waveform hashes and the numeric checks.

## CPU, coprocessors and memory

The measured gameplay interval contains **12,901 rendered frames in
419.438294 emulated seconds: 30.757802 fps**. The sum of the 25,784 input
deltas is 419.433352 seconds; deadlines are accumulated without resetting
or hiding a missed deadline. Timed progress samples span 392.851 emulated
seconds and 392.027 host seconds (ratio 0.997903). The largest sampled
stage/deadline backlog is **7.938 seconds** in the demanding middle section;
it is recovered by completion. The float campaign stage clock and the
sum of deltas differ by approximately 47 ms through accumulated rounding.
These figures establish the full-run average, not sustained 30 fps in
every room or zero input-latency spikes. The instrumentation itself adds
1 ms timer sampling and a completion fence to every rendered frame.

| CPU section | Mean | Worst |
| --- | --- | --- |
| Player | 4.884 ms/tick | 17.243 ms |
| Events | 0.513 ms/tick | 0.693 ms |
| Actors | 0.620 ms/tick | 1.316 ms |
| Animation selection | 0.187 ms/tick | 0.368 ms |
| Effects | 0.672 ms/tick | 9.988 ms |
| Music/pumping in logic | 1.252 ms/tick | 38.576 ms (initial ring priming) |
| Complete logic | 8.166 ms/tick | 45.271 ms |
| Drawing, including completion fence | 11.264 ms/frame | 44.996 ms |
| Completion fence alone | 0.577 ms/frame | 3.242 ms |

The 1 ms sampler collects 419,437 samples, maximum gap 1.392 ms. RSP
non-HALT samples: 111,375, estimating 111.375 seconds active over the run.
RDP command/pipe status is active in 119,619 samples. These are sampled
activity, including waits, not microcode instruction timings. DP_CLOCK
advances at the expected 62.5 MHz. DP_BUSY only switches 0/1 and falls
13,405 times without wrapping: its accumulated-cycle timing is **invalid**
in this ares backend and is explicitly reported as null. The measured
RSP/RDP completion fence is a pipeline latency bound, including queued RSP
geometry/audio, rather than pure RDP busy time. Hardware timing remains
separate from emulator evidence.

The allocator observes 3,839 public allocation calls. Static image end:
511,800 bytes; arena reserved high-water: 5,828,808; observed live-byte peak:
5,944,536. Including top allocation and 64 KiB stack reservation, the
conservative RDRAM footprint is **6,559,744 of 8,388,608 bytes**. This includes
all retained campaign rows plus four PCM/image windows; they are absent
from `n4_play`. No claim is made that the end heap alone is high-water.
The end heap is 5,941,128 bytes. The source ROM and full-disc music/effect
budget audits remain within the cartridge allocations.

## Failed approaches and resulting change

The SDK's optional RSP queue profiler exceeds microcode memory with the
pinned codecs. Three isolated builds fail; Decision 20 records the limits
and the switch to CPU-side counters/sampling. The canonical dependencies
remain clean. The first ordinary profile retains exact gameplay but
ISViewer frame/trace output perturbs timing; the final probe defers it.

`profile-av-complete` passes gameplay/audio/capture checks but averages
**29.451343 fps**, so the performance gate correctly fails. Its effects
step costs 2.372 ms/tick. Each sound binding searches all pickups again.
A lookup built once at effects initialization reduces this to **0.672
ms/tick**, preserving cue order and all four images. `profile-av-indexed`
passes the average frame-rate gate.

`profile-av-drawlists` tries cached geometry commands for moving models.
All four images and all state rows remain identical, and scene submission
falls from 7.493 to 2.959 ms/frame. However, completion waits grow from
0.571 to 6.289 ms/frame and the full run averages **28.504470 fps**. That
approach is rejected and reverted; direct moving draws remain in the final
implementation. It is not treated as a performance improvement.

Twenty-two host tests pass, including synthetic rejection of over-budget
memory, slow completed runs, and invalid busy-register timing. These tests
are explicitly separate from gameplay evidence.

`bash scripts/n64/check.sh profile-av-final-baseline` passes all seven ROMs,
eleven deterministic binary bundles plus music/effect streams, N3 routes
5/5 and host segments 63/125. The short N4 walk averages 16.709 ms, worst
35.447 ms, end heap 2,996,472 bytes. Private log:
`build/n64/profile-av-final-baseline.log`. Both canonical dependency trees
remain clean.

## Remaining N4 work

The average target and paired captures pass; local overload/latency and the
sampling/fence overhead are visible above. Factory-produced gameplay
objects (including a gem reward and cavern guards) are omitted by the
current converter/runtime and need their own native/ROM proof. The native
84 versus converted 83 treasure total is unresolved; the preload gem is
already included in the 83, so adding one as an unexplained constant would
be wrong. Exact native AI animation selection/phase, room-residency policy,
secondary emulators and the requirement-by-requirement N4 completion audit
remain. This milestone does not establish N4 completion.
