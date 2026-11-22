# Temple effect streaming and local pacing

Status: **PASSED — scoped Temple/T2 conversion, runtime, visual and save gates.**
Candidate 16 packages the verified source. This slice changes PCM effect
packing, preserving the existing VADPCM encoding and normal runtime callers.
It does not establish full-game N5 completion or physical audio quality.

## Finding and change

The accepted Temple production run completes at 31.258221 fps, but its
progress 4,000–5,000 window submits 501 frames over 17,970,633 microseconds:
27.878818 fps. The full-run average therefore hides a sustained local dip.
Private controls retain all 6,001 state rows and 3,099 completed submissions.
A linker-wrapped mixer measures only 200,634 microseconds of explicit RSP
synchronization out of 4,001,257 microseconds inside mixer calls. A 1 ms CPU
PC sample finds Huffman VADPCM decompression the largest individual sampled
symbol (658 / 4,086 samples). Interrupt masking biases sampling; these counts
are evidence for the next control, not an exact CPU-time partition.

The converter now explicitly requests `vadpcm,huffman=false` for PCM effects.
The pinned SDK streams these original four-bit VADPCM frames directly from
ROM using asynchronous PI DMA. With Huffman packing, it instead expands the
lossless layer on the CPU. No SDK, mixer, audio queue, sample rate, predictor
quality, MIDI codec or music setting changes. The PCM cache key includes the
packing choice; MIDI cache keys remain unchanged.

The private plain-frame control has byte-identical ELF `.text` to the baseline
(SHA-256 `3ce3698ecbb767d9a89e99fb10da617197bd331a221cbba390dd94abd0ddcf5e`).
Its 501-frame local window takes 15,986,859 microseconds (about 31.34 fps).
Mixer time falls to 1,600,181 microseconds. All 6,001 states remain identical;
actual AI reports zero clips, underruns or coherent-read mismatches. This is
a diagnostic prefix, separate from the full production performance gate.

Buffer-size controls at 1,024 and 1,536 frames reach only about 28.4 / 28.8
fps and increase individual pump latency. They are not adopted; production
retains its 512-frame buffers. ULC was not a dominant sampled cost, so no
speculative music-cache change is included.

## Identity and size evidence

The whole-disc PCM audit has 874 occurrences / 683 distinct source inputs.
For every input, host comparison proves identical PCM header fields,
predictor codebooks and all VADPCM residual bytes after lossless Huffman
decoding. The source extraction stays immutable. Packed PCM totals
12,854,628 bytes; plain VADPCM totals 14,145,342 bytes. The effects estimate
moves from 14 to 16 MB, taking 2 MB from optional, deferred movies (now 2–7
MB). Upper allocations still total 62 MB under the unchanged 64 MB cap.
Special MIDI effects, metadata and the assembled cartridge still need the
full-game audit; 14.15 MB is PCM-only.

`bash scripts/n64/effect_streams.sh temple-audio-streams-20261121-1` rebuilds
Temple assets, independently re-encodes Huffman references from normalized
source PCM with the same pinned encoder, and compares both ROM paths through
the actual RSP mixer. All 70 regenerated Huffman references are byte-identical
to candidate 15, so the comparison directly covers its accepted effect files.
All 70 PCM streams / 280 cases pass: native pitch,
0.75×, 1.5× and codec-adjusted midpoint seek. All 13,827,072 compared stereo
frames match bit for bit; 13,267,857 frames are nonzero on the left channel.
These 70 files contain no nonzero seek points: midpoint requests resolve
to sample zero, so that fourth case proves restart after prior playback,
not arbitrary or nonzero seeking. The game does not seek PCM effects.
This fixture does not submit AI or establish listening/hardware fidelity.
Reference fixtures use a private filesystem and cannot enter a play build.
All non-PCM candidate-15 payloads, including music, MIDI and logical bundles,
remain byte-identical; Temple save identity remains `ddb9f046`.

Private setup failures are retained: missing filesystem initialization,
incorrect DragonFS-root paths, and an unsupported arbitrary midpoint seek.
The corrected test uses public `wav64_seek`, requires the same adjusted
position for both codecs, and tests all 280 cases without weakening equality.
The production source itself does not seek PCM effects this way.

The standard four-second isolated role-13 MIDI capture fails its silent-tail
requirement because DETHSKUL is 7.592 seconds long. Correlation and SNR pass,
but no tail is observed. That failed artifact is retained. A separate private
ten-second capture with a twelve-second run passes: correlation 0.973700,
SNR 12.816 dB, 77,002 silent-tail frames, peak 13,847 and clean audio counters.
Production source and the tail threshold remain unchanged.

## Full Temple production result

`temple-audio-av-20261121-1` exits successfully with all 26,529 states exactly
matching the host replay, native event order and earned SEEYA completion.
All 13,483 submitted frames complete, with four retained-image waits:
431,342,503 microseconds / **31.258223 fps**, **6,404,096 / 8,388,608 bytes**.
The ordinary production FLEX window is **31.363085 fps** (501 submissions /
15,974,194 microseconds), versus 27.878818 in candidate 15. This is a local
submission window, distinct from the drained full-run completion result.

Actual AI: 13,876,736 frames, peak 18,776, RMS 1,703.2703, zero clipping,
underruns or coherent-read mismatches (30,720 audited values). All four actual
opening/enemy/boss/exit images were inspected and match candidate 15 pixel
for pixel. Worst draw remains **42.608 ms at input 16,608** (previously
44.850 ms). A sampled late backlog remains near tick 24,000. These are still
local stalls; neither the 30 fps average nor the FLEX improvement proves an
every-frame 33.3 ms deadline.

## Shared T2 production result

`temple-audio-t2-20261121-1` freshly converts T2 and proves all 100 non-effect
asset files identical to the accepted source. It reuses that source's exact
controller recording and staged non-effect payloads, replacing effect files.
All three MIDI effects remain byte-identical. The recording SHA-256 is
`240dbce362eda263b69dc0bc679b0f02ff78b1a2a07ac3d50616929c3e3e30fc`.
A separate unchanged component replay is not repeated: the fresh full
`temple-audio-t2-av-20261121-1` ROM supplies current runtime coverage.

That full AV/Pak run passes all **33,927 states exactly**, **23,937 / 23,937
completed frames**, **30.846978 fps**, **6,223,872 / 8,388,608 bytes**. The two
earned 11,707-byte saves, generation-2 reload and unrelated 512-byte sentinel
pass. Actual AI totals 24,764,416 frames, peak 20,929, RMS 1,525.7733, zero
clips/underruns/coherent-read mismatches (61,440 audited values). All four
retained images were inspected and are pixel-identical to the accepted T2
proof. Worst draw is 26.774 ms at tick 31,635; later accumulated stalls remain.
This preserves the prior portable T2 behavior, including its documented
native differences; it is not a new native-parity claim. Fresh-process newest
and corrupt-newest fallback continuations each pass all **7,080 states**,
clean audio and unchanged media. Both physical generations have asset ID
`78d03c25`, 11,707-byte snapshots and feature flags 31. All sixteen reader
images were inspected: they match the prior readers and each other exactly.

## Regression coverage and remaining work

Private diagnostics: `build/n64/diagnostics/temple-flex-20261121-{1..7}`,
`temple-audio-equality-20261121-1` and `temple-audio-source-20261121-1`.
The final directory contains the 683-input identity report, frozen source
hashes and serialized validation scripts. All runs are terminal. Source is
based on merged `555f32b`, with all 628 frozen public source and fixture
files unchanged throughout validation. The shared pinned SDK remains clean
at `39d0d6096130836a65710da6730290701d060272`; protected root source hashes
remain unchanged. Game data and builds stay ignored.

All 107 host tests and fresh baseline/control/media checks pass, including
seven baseline ROMs, five N3 routes, synthetic rendering, transient memory
and early/live local performance. Three isolated PCM AI captures (roles
0/5/17) and full Temple AV pass. The full Temple Pak writer/round trip also
passes: all 26,529 writer states
and 2,529 fresh-process continuation states match, and the read process leaves
media unchanged. The 1.5× pitched WHOOSH capture and longer MIDI capture
also pass. Legacy and camera-feature Pak readers each finish all 2,529
remaining states exactly and leave their media unchanged. All 529 dense main
images and camera metadata match candidate 15 exactly, transferring its prior
visual review without claiming a new native-fidelity result. All 26,529 main
diagnostic states match. All 246 side images and camera records also match,
with 21,922 exact states and no exposed background. Main retains only the
known 29-pixel TREASURE source opening at tick 26,077. Shared T2 full AV/Pak
and fresh-process newest/fallback readers pass.
Native fidelity, physical controls/listening, owner acceptance and the full
N5 audit stay open.

## Candidate 16 owner package

Private package `build/n64/playtests/temple-polish-20261121-16` comes from clean
source `c6c934f3f8cbe404af30cb8431eca49283929f46`, merged in
[PR #76](https://github.com/chrissotraidis/montezumasreturn/pull/76) as `b26787e`.
All 582 package source hashes match that commit, current source and merged
main. ROM size is 5,046,272 bytes; SHA-256 is
`4e05ce5b3acacf51070198717fc5fcbd1d37fa089138232c312fe2cf3dc8d683`.
The root checkout has a Finder shortcut at the same relative playtest path;
candidate 15 and its saves remain intact.

The Finder shortcut launches the actual ROM into NGCAVE at TIME 0:13 after
focusing the viewport, without a ROM reload. The saved screenshot at 23:44:04
(TIME 0:35) was inspected. Normal Quit first unloads the game, then closes ares;
the final app inventory confirms it stopped. An extra empty observer instance
was closed normally before inspecting the actual ROM process. This verifies
launch/render/shutdown, with physical controls, listening, GUI save/load and
owner acceptance separate and unverified. No full-game N5 completion claim.
