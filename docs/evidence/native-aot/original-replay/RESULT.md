# Original input recordings in the native game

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

The [native replay probe](../../../../scripts/verify_native_replays.py)
stages a private copy of `DATA` with the original `FMV=OFF` preference.
Each launch selects the matching retail level and tells the original
engine to play its own recording. The native launcher verifies the
disc image and makes it available as a read-only CD.

```sh
python3 scripts/verify_native_replays.py build/replay
```

The native arm64 build from Ghidra map v3 played all six retail recordings.
The first gameplay tick sequence in each trace matched the original
recording's frame count, then attract mode began another recording. At
the 45-second cap each original guest handled `WM_CLOSE` and called
`ExitProcess(2)`. No runtime traps or unknown targets occurred.

| Recording | Original level archive | Recorded and played ticks |
| --- | --- | ---: |
| `bonus5.rec` | `Bonus5.wpr` | 2,093 |
| `flingy.rec` | `flingy.wpr` | 9,486 |
| `platterx.rec` | `platter.wpr` | 3,218 |
| `rec.rec` | `rec.wpr` | 8,147 |
| `t1.rec` | `t1.wpr` | 5,013 |
| `unx.rec` | `un.wpr` | 2,343 |

The probe pins the guest wall clock to accelerate playback; the original
engine still consumes the recording's frame times. On the same map v3
binary, real-clock Temple playback completed all 5,013 ticks in 273.725
seconds of wall time. All 5,013 player and camera telemetry rows match
the pinned run exactly, excluding host elapsed time.

```sh
python3 scripts/verify_native_replays.py build/replay-real \
  --case t1 --seconds 285 --real-clock
```

Private evidence: `build/audit-smacker/replay-batch-v3/` (binary SHA-256,
per-case original file-open logs, traces and frames) and
`build/audit-smacker/replay-real-v3/report.json`. Playback mode returns to
attract mode before the original campaign's completion and unlock logic.
This probe does not test a campaign unlock or persistent progress.
