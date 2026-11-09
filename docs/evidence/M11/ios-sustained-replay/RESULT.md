# Sustained Aztec Circus playback in the installed Simulator app

The standard app played the original disc's `flingy.rec` in Aztec Circus
with a window, Metal rendering, and live audio. This is the longest of the
six retail recordings: 9,486 ticks and 298.808 seconds of recorded timing.
The original engine controls the replay. The test leaves the native wall
clock unpinned and uses no automated touch input or campaign verifier.

The test used Apple M2, Xcode 26.6, iOS 26.5 Simulator, and the standard
ARM64 build from `4abb7d4` (UUID `b703287f-7464-3966-a051-9f061b2241eb`).
The original U.S. V1.29W ISO SHA-256 was
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`;
the recording SHA-256 was
`71aa3c6ceeb1d1930b2a5038baa52fe483dc2649247d402b9a16fc8ebf0a695c`.

| Simulated device | Original replay ticks | Replay wall time | Resident memory during replay | Whole-run 95th-percentile completion gap | Late / starved audio pulls |
| --- | ---: | ---: | ---: | ---: | ---: |
| iPhone 17 Pro | 9,486 | 299.172 s | 287.1–290.2 MiB | 19.92 ms | 0 / 0 |
| iPad Air 11-inch (M4) | 9,486 | 299.814 s | 303.0–311.3 MiB | 25.55 ms | 0 / 0 |

Each run visited 16 original rooms, ended the recording at a score of
19,000 and at 298.807983 seconds on the original stage clock, then advanced
into the next original attract-mode recording. All 34 recorded game fields
matched tick for tick after removing the host wall-clock timestamp. The
existing iPhone `MAX` save remained byte-identical. All 154 imported disc
files matched the audited extraction after each run.

Renderer gaps come from completed submissions throughout the windowed
run, including repeated frames and transitions. The backend did not
report display acknowledgements, so these values do not measure screen
refresh or input-to-display latency. The resident memory range samples
the macOS Simulator process every five seconds after startup, while the
first replay is active. It excludes the memory for the next recording.
Neither run logged a presenter fault. The longest gaps between completions
were 147.1 ms on iPhone and 283.8 ms on iPad; the iPad gap was 4.7 seconds
after the first completed submission.
This baseline does not establish physical-device memory, thermal, battery,
or frame-pacing behavior.

With the game closed and the pinned ISO already imported on a booted
test simulator, run:

```sh
./scripts/measure_ios_replay.py "$SIM_UDID" build/mobile/sustained-replay-check
```

The script preserves the traces, resource samples, and logs. It reports
the complete first replay only if the exact number of original ticks
and the recording's stage time match. At the end of the 340-second run,
the original guest handles the host close request via `ExitProcess`.
The raw data and screen captures are under
`build/mobile/iphone-sustained-replay-01/` and
`build/mobile/ipad-sustained-replay-01/`. The 9,486-tick comparison is in
`build/mobile/sustained-replay-comparison.json`.
