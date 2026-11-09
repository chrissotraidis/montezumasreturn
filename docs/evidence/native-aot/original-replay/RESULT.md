# Original Temple input recording in the native game

The translated original engine consumes the retail game's shipped
input recordings. This is useful as a longer deterministic gameplay
probe independent of keyboard timing in the host or UI automation.

- Machine: Apple Silicon ARM64, macOS 27.2 (26B123).
- ISO SHA-256:
  `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
- `DATA/wmonte.exe` SHA-256:
  `14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b`.
- `DATA/t1.rec` SHA-256:
  `397765a0edde98a0b1de963379fe9f4ebeaa10b7b11f924866c6e0bd689a9091`.

The independent [WM13 audit](../../../../scripts/audit_replay.py)
read all six retail recordings. Temple has 5,013 frames, 255.46 seconds
of recorded frame timing, and 883 keyboard events. The parser verifies
the WM13 signature, record boundaries, start/end frame numbers and
finite recorded time; the engine itself interprets the original inputs.

```sh
python3 scripts/audit_replay.py local/retail-us/DATA/*.rec > local/audit-ghidra/replays.json
```

For the native playback probe, use a private writable copy of `DATA`
with the original `FMV=OFF` preference, so cinematics do not affect the
run duration. The command line enters the first retail level and asks
the original engine to play the original replay file. The input disc
remains mounted and checked by the native launcher.

```sh
RECOMP_GUEST_ARGS='-wt1.wpr -pt1.rec t1' \
RECOMP_EXE="$PWD/local/audit-verr-play/wmonte.exe" \
RECOMP_PROFILE_DIR="$PWD/build/replay/profile" \
RECOMP_FRAMES="$PWD/build/replay" \
MONTE_GAMEPLAY_TRACE="$PWD/build/replay/trace.csv" \
RECOMP_MAX_SECONDS=295 RECOMP_MAX_FRAMES=0 RECOMP_FRAME_EVERY=500 \
python3 scripts/run_native.py --binary build/native/recomp/recomp_headless
```

The earlier short probe recorded player motion and yaw changes from the
original replay without host input. A longer run on the first code map
advanced to 333 gameplay ticks before an indirect object callback
(`0x0046bcf0`) hit a bad function boundary. See
`build/audit-smacker/full-t1-replay/{run.log,trace.csv}`. The same callback
was independently observed on another retail level path. The improved
map was selected for a complete replay attempt.
