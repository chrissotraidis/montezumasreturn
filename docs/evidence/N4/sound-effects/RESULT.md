# N4 subset: script-bound sound effects

Implementation: `48ffa14`. MacBook Air M2, macOS 27.2.1, ares 148,
libdragon `39d0d6096`, Tiny3D `49c2537`. Disc provenance remains in
[INPUTS](../../../INPUTS.md). All source/converted audio, captures, traces,
ROMs and behavior studies remain ignored and private.

## Conversion and budget

Temple effects have 73 streams, 97 descriptors, 21 player bindings, 125
object bindings, 71 animation frame cues and 22 ambient sound factories.
Streams take 1,294,496 bytes and metadata 6,000 bytes. PCM is 22.05 kHz mono,
four-bit VADPCM with default Huffman packing. Special MIDI effects are
pre-rendered using the same pinned synth/bank as room music, at 24 kHz mono
with 18 dB headroom, then encoded to ULC. See [N64_AUDIO](../../../N64_AUDIO.md).

The whole-disc PCM audit (`effects-inventory-final.json`) finds 874 WAV
occurrences and 683 distinct inputs, actually compressing to 12,854,628
bytes. This disproves the former 8 MB estimate. [Decision 17](../../../DECISIONS.md)
keeps four-bit quality and moves 6 MB from optional, deferred movies to
effects. The new 14 MB cap leaves about 1.15 MB for special MIDI effects and
metadata; N5 must audit those too. The projected upper total stays 62 MB,
below the unchanged 64 MB hard cap. This audit adds no other-level support.

The first audit failed on a WAV editor skip point after resampling.
Conversion now validates the original WAV and writes a private PCM-only
container before encoding. The original/audited data are untouched.
An independent re-encode in `effects-repeat-proof` reproduces the jump
WAV64 bytes without reusing its encoded cache:
`17e49a921aa79d574d8c59c4d4b28916887236bdc44a4dfd161ecff565fb8e3b`
(3,774 bytes).

## Captured playback

`effects.sh` invokes a single cue in an explicitly synthetic ROM fixture,
captures actual stereo N64 AI-buffer PCM and compares it to the private
source at its loaded gain/pitch. This proves codec/playback behavior, not
native gameplay event order. All checks allow up to 64 samples of delay,
require correlation ≥0.9 and SNR ≥10 dB, and require an observed silent tail.

| Private run | Cue class | Correlation | SNR | Delay | Tail peak |
| --- | --- | ---: | ---: | ---: | ---: |
| `effects-jump-isolated` | PCM jump | 0.999314 | 28.562 dB | -1 sample | 0 |
| `effects-punch-fixed` | PCM punch, pitch ×1.5 | 0.996060 | 20.500 dB | -1 sample | 0 |
| `effects-jingle-fixed` | MIDI life jingle | 0.971720 | 12.470 dB | -1 sample | 0 |

All have equal centered stereo channels, nonzero output and no saturation
or starvation. The opening synchronized music probe, `effects-opening`,
also passes with live ambient effects enabled: correlation 0.963365,
SNR 11.124 dB and about 31 fps. The first four seconds include wind;
later gameplay produces landing/step sounds. It is a live engine capture,
not a prerecorded host substitute.

`effects-controls` passes the synthetic pad pause/resume/restart path with
the effects snapshots and voices reset. Physical controller input remains
separate and unverified. Eighteen host/format tests pass, including frame-cue
selection, wrap, frozen-frame and finite-end cases; these are synthetic tests.

## Full route and failed prototype

The first run, `effects-first-route`, reached Gog's defeat and asserted at
tick 24,793: `usable >= ub` in libdragon's samplebuffer margin calculation.
Switching a channel from ULC's large append margin to VADPCM's unit width
can assert before its new margin is installed. The owned ares process was
stopped and its failed result/log retained. No libdragon source was patched.
[Decision 18](../../../DECISIONS.md) separates two MIDI effect channels
from twelve PCM channels, alongside the two room-music channels.

`effects-split-route` then finishes all 25,785 rows without the assertion.
The committed `effects-final-route` repeats the complete proof:

- Zero host/ROM position error at the recorded precision, tolerance `2e-6`.
- Native 28 room transitions, 14 score changes, four kills, 3 → 2 hats,
  preserved boss damage/regeneration and SEEYA state 4 with 12,700 points.
- All thirteen room music requests and all fifteen portable host pickup
  sound bindings match. The latter accounts for the host's next-tick
  observation; it does not claim a native audio-event trace.
- 937 cues: steps 414, animation 161, landing 81, injury 73, jump 67,
  strikes 40, impacts 27, factories 24, objects 21, pickups 15, rope 13,
  regeneration 1. Eleven lower/equal-priority voices are replaced; none
  are rejected for lack of a suitable voice.
- Audio: 12,874,752 frames, peak 19,223, zero saturation, zero starvation,
  worst pumping 10.167 ms. Heap at completion 3,272,080 bytes, not a
  high-water measurement. ROM is 4,898,816 bytes.
- Logic averages 9.838 ms, worst 79.962 ms; drawing averages 10.333 ms,
  worst 42.366 ms. These CPU spikes are an outstanding profiling gate.
  RSP/RDP times and heap high-water remain unmeasured.

| Final private artifact | SHA-256 |
| --- | --- |
| Effects metadata | `dd6449d9efdbe9a98dfd8515833c378bc04ae7203c8c9a7d89cf3ced5c2b5ba7` |
| Full replay ROM | `71948285f2d9faa1e4618401ce97c8cb445f2c8cd496ba24f31e0effd03884bc` |

```sh
python3 -m unittest discover -s tests
python3 n64/tools/effects_inventory.py local/retail-us/DATA
bash scripts/n64/effects.sh effects-punch-fixed 4
bash scripts/n64/effects.sh effects-jingle-fixed 19
bash scripts/n64/check.sh effects-split
bash scripts/n64/temple.sh effects-final-route
```

The baseline passes all seven ROMs, deterministic ten-bundle conversion
plus music/effect streams, N3 5/5 and host 63/125. Its diagnostic `n4_walk`
still has a 35.402 ms worst frame. Effects are integrated and captured;
Controller Pak saves, synchronized gameplay completion capture, profiling,
secondary emulators, treasure-total/animation review and the N4 audit remain.
