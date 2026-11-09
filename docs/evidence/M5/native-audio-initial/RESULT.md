# Original retail audio before first Temple frame

**PARTIAL.** The native host played the title/menu sequence and sound effects.
The game opened its original `t1.wpr` and stopped on a then-unimplemented
x86 `ENTER 0x148,0` in the translated Watcom runtime before a Temple frame.
This is not evidence of Temple soundtrack timing or complete sound fidelity.

- Apple M2, ARM64; macOS 27.2 (26B123).
- Toolkit base `05392eff` with local patches including
  `port/miles-xmidi.patch`, headless synth startup and corrected
  `GetWindowPlacement`.
- Original U.S. V1.29W `wmonte.exe` SHA-256:
  `14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b`.
- Original ISO SHA-256:
  `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
- Run files: ignored `build/native/audio-temple/{run.log,input.txt,audio.wav}`.
  The staged retail files had only FMV disabled in the game configuration
  and a preexisting player name. Input pressed Space, then Return through
  the menus. No game asset or original executable was modified.

The game opened TinySoundFont, initialized an original XMIDI track with
5,596 events / 10,618 ticks, started it at volume zero, and raised its volume
to 127 during the menus. The synth logged 60 note-ons before Miles closed
during the level transition. The original effects also exercised the PCM
path: the first active buffer was 22,050 Hz stereo, 15,369 frames. The
windowed native test `build/native/window-placement/run.log` independently
logged 1,526 note-ons and a 44.1 kHz Smacker soundtrack buffer.

The offline mixer emitted 7.048 seconds of 48,000 Hz stereo PCM, including
258,995 nonzero signed samples. The process trapped before finalizing the WAV
header; `build/native/audio-temple/audio-final.wav` contains the same samples
with the header repaired. This is the combined game mix, so it does not
isolate the MIDI signal from sound effects.

```sh
RECOMP_EXE="$PWD/local/play-us-midi/wmonte.exe" \
RECOMP_RESOURCES_DIR="$PWD/build/native/MontezumaReturn.app/Contents/Resources" \
RECOMP_INPUT_SCRIPT="$PWD/build/native/audio-temple/input.txt" \
RECOMP_FRAMES="$PWD/build/native/audio-temple" RECOMP_FRAME_EVERY=150 \
RECOMP_MAX_FRAMES=50000 RECOMP_MAX_SECONDS=52 \
RECOMP_HOST_AUDIO_CAPTURE="$PWD/build/native/audio-temple/audio.wav" \
RECOMP_LOG=2 RECOMP_TRACE_IMPORTS=AIL \
scripts/run_native.py --binary build/native/recomp/recomp_headless
```

## Follow-up: Temple music isolated

A later build rendered Temple directly with
`RECOMP_GUEST_ARGS="-wt1.wpr t1"`, FMV off, and digital master volume zero
(`S0`, verified by the imported `AIL_set_digital_master_volume` argument).
The synth logged 172 note-ons while the game presented 10,519 frames and
the offline PCM contained 1,020,194 nonzero samples over 12.600 seconds.
This confirms audible MIDI in the original Temple game state without the
digital effects or cinematics. The ignored proof is
`build/native/audio-temple-music-direct/{run.log,audio-final.wav,profile/errfile.txt}`.
The WAV is the original rendered samples with its container header repaired
after the then-known close/unwind fault. Exact SoundFont timbre and timing
relative to an original period sound card were not compared.
