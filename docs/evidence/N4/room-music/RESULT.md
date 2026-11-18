# N4 subset: original room music

Implementation: `e8d5aa8`, corrected loop/capture path `d27f460`.
MacBook Air M2, macOS 27.2.1, ares 148; libdragon `39d0d6096`, Tiny3D
`49c2537`. Disc provenance is in [INPUTS](../../../INPUTS.md); all source
assets, converted music, PCM, ROMs and screenshots remain ignored/private.

## Conversion and budget

The new bounded XMIDI reader decodes every music occurrence on the disc:
121 files, 91 distinct byte streams, 4,856.442 seconds. It preserves stable
event ordering and schedules duration-based note-offs at the native port's
120 Hz tick rate. Four synthetic protocol tests cover timing, IFF track
selection, reset, truncation and unsupported/bounded inputs; they are not
gameplay evidence. All fifteen format/host tests pass.

The offline renderer uses the same pinned TinySoundFont and GeneralUser GS
2.0.3 bank as the native port. Music is adapted to 24 kHz mono with 18 dB
fixed headroom and compressed as 32 kbps CBR ULC WAV64. No synthesizer or
SoundFont occupies N64 RAM. The ten Temple room tracks take 1,559,040 bytes.

```sh
python3 n64/tools/music_inventory.py local/retail-us/DATA \
  > build/n64/music-inventory-final.json
```

The complete music size audit produces **19,352,920 bytes**, within the
20,000,000-byte allocation, with no clipping in any pre-rendered track.
This audits music from other archives for size; it does not add other levels
to the engine. [Decision 15](../../../DECISIONS.md) moves 5 MB from the
optional, deferred movie estimate to music; the projected upper allocations
total 62 MB and the cartridge cap remains 64 MB. Other content allocations
remain estimates rather than a claim of a built full-game cartridge.

`build/n64/music-repeat-proof/` independently recompiles the renderer,
re-renders ARRIBA and re-encodes it without reusing the rendered/compressed
cache files. Both byte comparisons pass:

| Artifact | SHA-256 |
| --- | --- |
| PCM reference | `63953d34dad1bb3a7f29182accc2698484e396a8cea478f33b6bec9cdef592c0` |
| Compressed ARRIBA | `45977a9595b97ad945a7d574e0874405d9c457477a40060e6a55c90dc9110bd6` |

Dependencies, licences and hashes are in `third_party/deps.lock.json` and
the private conversion reports. [N64_AUDIO](../../../N64_AUDIO.md) describes
the format, build cache, runtime transitions and capture boundaries.

## Live music, continuity and wall-clock pacing

```sh
MR64_VIDEO_SYNC=1 bash scripts/n64/music.sh music-sync-proof ARRIBA.XMI 25.6 0
bash scripts/n64/music.sh music-loop-proof DANGER1.XMI 25.6 16
```

Both pass. The first uses the native opening's ARRIBA cue and runs the live
engine for 25.6 seconds; the test settings only cap its duration. It falls
from CANNY through FUNNEL into NGCAVE with no scripted movement. The second is an explicitly
synthetic codec fixture: it selects DANGER1 at CANNY and captures output
seconds 16–20 across that track's first loop. It is not evidence that the
native game plays DANGER1 in CANNY.

The ROM captures actual stereo samples submitted to N64 AI while running
in ares with CoreAudio. It then stops audio before transmitting PCM and its
final HUD frame. This is not a substitute host synth or an OS/speaker
loopback recording. Captures are in each run's `ai.wav`, with completeness,
hash and amplitude reports in `ai.json`. Each contains 128,000 stereo frames
at 31,995 Hz (4.000625 seconds). Both channels match the mono source routing.

| Check | ARRIBA opening | DANGER1 loop seam |
| --- | ---: | ---: |
| Waveform correlation | 0.985750 | 0.990858 |
| SNR | 15.376 dB | 17.339 dB |
| Residual delay | −1 output sample | −1 output sample |
| Saturated samples in full probe | 0 | 0 |
| Buffer starvation | 0 | 0 |
| Worst pump time | 3,611 µs | 4,001 µs |

The comparison accounts for the 2.5-second fade, output rate and the pinned
mixer's twelve-bit frequency-step quantization (0.75 source samples per
output frame). Its stated thresholds are correlation ≥0.9, SNR ≥10 dB and
residual delay within 64 output samples. These are lossy audio checks, not
identity with the native stereo mix or its gain.

The solo synchronized run reports 31.10–31.39 fps on the emulated clock.
Host heartbeat arrival intervals are 4.994637, 5.005963, 4.981335 and
5.003897 seconds while stage time advances about 5.008 seconds per window.
This confirms normal wall-clock pacing with video synchronization enabled;
unthrottled emulator runs can intentionally run faster. The run's total
28.98 seconds includes boot and final capture transmission. The HUD and
scene are in `ares/frame-800.png` in each private directory.

## Failed experiments and corrections

- The 24 kbps and first 32 kbps implementations booted, rendered and
  finished Temple, but the automatic ULC loop path saturated isolated
  samples at DANGER1 loop boundaries. The host decoder did not clip.
- `danger-loop2` captures the failure directly. Aligning the whole score
  to ULC blocks (`danger-loop-aligned`) did not fix it and was reverted.
- Long captures initially compared against an ideal fractional rate;
  accounting for the actual twelve-bit mixer step corrected that separate
  comparison-model error. It did not remove the observed saturation.
- Opus first hit the mixer's default frequency limit; explicit 48 kHz
  channel limits fixed that assertion. It then avoided saturation but ran
  around 25–26 fps, below the target (`danger-loop-opus2`).
- The selected path plays finite ULC waves and restarts them on exact mixer
  events. `danger-loop-scheduled` first proved the fix; the committed
  `music-loop-proof` repeats it with no saturation or starvation and retains
  the original score timing. See [decision 16](../../../DECISIONS.md).
- During `music-route-first`, editing the launcher while its Bash process
  awaited ares interrupted post-processing after the ROM completed. The
  saved logs were processed manually: gameplay parity, native event order,
  regeneration and music-order checks passed. The final pipeline is rerun
  without editing its active scripts.

## Full route and regression

```sh
bash scripts/n64/temple.sh music-fixed-route
bash scripts/n64/check.sh music-loop-fixed
```

Both pass on `d27f460`. All 25,785 gameplay-state rows still match the host
exactly, and native order remains 28 room transitions, 14 score changes,
four kills, one hat loss and SEEYA completion with 12,700 points and two
hats. The native regeneration/health/inventory/preserved-enemy checks pass.
All thirteen music requests match the converted RAT cues along that route,
including preserving tracks across rooms and stopping at PLACE's `NULL`.

The full ROM produces 10,381,824 stereo output frames, peak 14,564, no
saturated samples and no queued-buffer starvation. The worst audio pump is
4,672 µs. Heap use is 3,178,344 bytes; logic averages 6,794 µs (worst 25,394),
drawing averages 10,431 µs (worst 30,660). ares finishes in 208.99 wall
seconds; this event/state replay is deliberately accelerated, while the
separate synchronized live probe above verifies real-time pacing. These
are CPU-side measurements, not the remaining RSP/RDP/high-water audit.

The baseline boots and passes all seven ROMs, compares eight binary bundles
and the streamed music byte-for-byte, retains N3 5/5 routes and host
63/125 segments. The `n4_walk` informational diagnostic's 35.491 ms worst
frame remains above 33.3 ms and is carried forward for final profiling.

| Tested ROM | SHA-256 |
| --- | --- |
| Synchronized opening/duration probe | `9cab756ef7bc6df52aa857514d0b885d79fd5c91792f8e0f08fc534be3e73baf` |
| Synthetic DANGER1 loop probe | `faf42b9bb69b55df2063e7fc6e7122feb1d06a3970c5ea1fb9a65e8c76da53a8` |
| Full controller route | `03fcde9cb3195a860b3df6ed3d137001257edc1055389e6c42e14f8d0a41ca2a` |

The run directories retain complete input/converted hashes, logs, state
CSVs, source comparisons, audio counters, PCM and HUD captures. The
synchronized final frame in NGCAVE was visually inspected.
`build/n64/campaign/music-controls/` also repeats the synthetic controller
pause/resume/restart probe with CoreAudio and video synchronization. It
passes frozen stage time and full restart state, and the music requests the
starting track again after restart without an assertion or crash. Its
internal pause-frame transmissions are diagnostics, not the normal live
ROM's frame-pacing measurement.

N4 remains partial until effects, Controller Pak progress, full synchronized
capture, final profiling, secondary emulators and the AI/treasure-total
completion audit pass.
