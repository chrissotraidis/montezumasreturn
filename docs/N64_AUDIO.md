# N64 audio

The N64 engine streams WAV64 from DragonFS through libdragon's RSP mixer.
`music.c` initializes a 32 kHz output (31,995 Hz on the NTSC test ROM), six
512-frame stereo buffers and sixteen mixer channels. Two channels serve
room music and its crossfade. Sound effects are the next slice.

## Music conversion

`xmidi.py` reads bounded IFF/XMIDI streams: delays add at 120 Hz, note-on
durations schedule note-offs, and ordinary MIDI messages retain stable
ordering. Tempo meta-events do not change this tick rate, matching the
native port. Unsupported Miles branch controllers and manufacturer sysex
fail explicitly; General MIDI reset is supported. All 121 disc XMIDI
occurrences decode, representing 91 distinct byte streams and 4,856.442
seconds of distinct music. Synthetic malformed-input tests are separate
from these disc observations.

`render_midi.c` uses the same pinned MIT TinySoundFont header and GeneralUser
GS 2.0.3 bank as the native port. It renders 24 kHz mono PCM with 18 dB of
fixed headroom, checks for clipping, and exports the second complete cycle
for looping tracks so release tails cross the loop boundary. This is an
N64 audio adaptation, not identity with the native stereo mix or its gain.
The synthesizer and bank run only on the build host. Neither occupies N64
RAM or is embedded in the ROM.

`mr64music.py` finds the Temple RAT `SOUND` room commands, writes
`music.bin` (`MR64MU01`) and converts ten tracks to 32 kbps CBR ULC WAV64.
The offline renderer uses `-ffp-contract=off`. Outputs and a hash-validated
cache live under ignored `build/n64/`. The cache key includes source event
bytes, renderer, font, synthesizer, converter binary, compiler flags and
codec settings. `assets.sh` stages only the compressed streams and metadata.
Repeated conversion compares eight binary bundles and all music files.

`music.json` records input, event and compressed hashes, lengths, clipping
counts and byte sizes. The converter prints the music allocation and fails
above 20 MB; see [decision 15](DECISIONS.md). The unchanged full cartridge
cap is 64 MB. `music_inventory.py` audits the whole disc's music without
adding support for other levels: the 91 distinct streams actually compress
to 19,352,920 bytes, with no pre-render clipping, within 20 MB. It uses
distinct input hashes, not filenames: some archives contain different music
under the same name.

## Room transitions

Absent `SOUND` keeps the preceding music. `SOUND NULL` stops it; requesting
the same track preserves its position. New tracks fade in over 2.5 seconds
as the preceding track fades out over 0.5 seconds. Native behavior study
(`0045295c`, `004acd80`, `0045f8b0`, `0045f54c`, `0045eeac`, private output)
shows that a bare `SOUND` disables the old loop before requesting its fade;
`!` retains the loop during that fade. These observations became new engine
code; no original or decompiler code was copied. Room names, track names,
flags and volume are loaded from converted data.

Restart stops the music voices and requests the starting room's track again.
Music keeps playing while the gameplay pause freezes the stage clock.
`music_pump` runs during logic, rendering and deadline waits. It reports
queued-buffer starvation, peak, saturation, RMS and worst mixing time.
The interactive ROM avoids ISViewer framebuffer transmission during play.
The pinned ULC automatic-loop path saturated isolated samples at loop
boundaries. The engine instead plays finite waveforms and restarts them on
mixer events, using the mixer's exact fixed-point step to schedule the end.
This preserves score timing without re-timing or padding the music. Opus
was tested but missed the 30 fps target; see [decision 16](DECISIONS.md).

## Capture and checks

`n4_music` normally runs the live engine for 500 ticks with no scripted movement,
captures four seconds of the actual stereo PCM submitted to N64 AI, stops
audio, then transmits PCM and a HUD frame through ISViewer. This capture
comes from the ROM running in ares, not a host-side music substitute.
It does not claim to be a recording of the Mac speakers or loopback device.

`audio_log.py` checks capture completeness and converts it to a private WAV.
`check_music_capture.py` compares it with the pre-rendered track, allowing
the output rate, 2.5-second fade and a small codec/resampler delay. Its
correlation/SNR thresholds account for the mixer's twelve-bit playback-step
quantization and describe a lossy audio comparison, not sample
identity. `check_music_order.py` checks the full route's music requests
against its room sequence and the converted RAT commands. `temple.sh`
retains the separate exact gameplay-state and native event-order checks.

Full synchronized gameplay capture, effects, saving, profiling and the N4
completion audit remain. See STATUS and N64_RESUME for the current evidence.

Run `bash scripts/n64/music.sh <fresh-label>` for the original opening.
`bash scripts/n64/music.sh <fresh-label> DANGER1.XMI 25.6 16` is a separate,
explicitly synthetic cue/timing fixture: it selects that track at CANNY,
runs 25.6 seconds and captures output seconds 16–20 across its first loop.
It is codec evidence, not a native gameplay music-order proof. Set
`MR64_VIDEO_SYNC=1` for synchronized video presentation; ares results also
record host arrival times for music and live heartbeat messages.
