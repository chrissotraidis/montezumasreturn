# Live gameplay timing on Apple Silicon

The original live update computes the next physics delta from its
performance counter and passes it through `0x45cefc`. The comparison at
`0x45d089` uses the double at `0x4e441f` (1/120 seconds); the lower-bound
branch writes its single-precision equivalent. Running live updates
faster than 120 Hz made the original clock advance by that minimum per
tick, even though much less real time had passed.

The ARM64 host now schedules live gameplay updates no more than 60
times per second. The original engine still computes its own deltas and
handles all movement and physics. Recorded playback uses its own frame
times and skips host pacing, as does the pinned-clock diagnostic.

On Apple M2, macOS 27.2 (26B123), with retail disc SHA-256
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`:

| Build | Real time sampled | Original stage time | Update rate |
| --- | ---: | ---: | ---: |
| Unpaced `b13c094` | 4.494 s | 12.400 s | 331.1 Hz |
| Paced ARM64 host | 4.480 s | 4.481 s | 53.1 Hz |

The paced controls probe also confirmed turning, 2.644 world units of
planar motion, a 0.742-unit jump, restart to the Temple spawn, and original
`ExitProcess(2)` in response to close. Its opening wait allows the
original fall to finish at the corrected speed.

```sh
scripts/build_native.sh
scripts/verify_temple.py build/native/pacing-check
```

Private captures: `build/audit-smacker/campaign-trace-timing/live/campaign.csv`
and `build/native/pacing-controls/campaign.csv`. After pacing, the Temple
recording still matched all 5,013 prior player and camera rows exactly,
excluding wall time (`build/native/pacing-replay/`).

The earlier controls baseline also rebuilt from a detached checkout of
`d500993` with the pinned ISO and Ghidra provided locally. The clean ARM64
build passed movement, jump, restart, and guest shutdown in 4,887 original
ticks. Private build log: `build/clean-checkout.log`; controls trace:
`local/repro-clean/build/native/clean-temple-controls/`.
