# N3: Max moves like the original

**PASS** against the tolerances below. In ares, Max keeps the original's
position, velocity and facing for 80 ticks (about 5 seconds) on the opening
fall, a jump sequence and walking with turns, each started from the
reference state and driven only by the original `t1.rec` input.

## Tolerances

Set during N3 (recorded in [DECISIONS](../../../DECISIONS.md)):

- position within **0.25** units (half of Max's 0.5 radius) on every tick;
- facing within **0.1** rad;
- velocity (average over each tick) within **1.0** unit/s, a quarter of
  walking speed. Single-tick velocity spikes of 1–5 units/s at wall and
  edge contacts occur even when position stays within 0.25, so a tighter
  velocity limit would only measure those spikes.

## Method

The reference is the native port replaying the retail `t1.rec`
(`scripts/verify_native_replays.py build/n64/ref/t1-replay-1 --case t1`),
which records Max's position and facing every tick. `n64/tools/segments.py`
starts each segment from the reference position, velocity (interpolated at
the tick boundary), yaw and yaw rate, and replays the recorded actions.
`n3_replay.z64` runs the same segments in ares from `t1segs.bin` and
prints every tick; the host build of the same `player.c` gives identical
results.

```sh
scripts/n64/assets.sh t1 && scripts/n64/build.sh levels
python3 scripts/n64/run_ares.py build/n64/rom/n3_replay.z64 build/n64/runs/n3-seg2
python3 n64/tools/segments.py --length 80 --starts 3 443 253 2443 1893 \
    --n64-log build/n64/runs/n3-seg2/log.txt
```

## Routes in ares

| Route | Ticks | Input | Worst position | Worst velocity | Worst yaw |
| --- | --- | --- | --- | --- | --- |
| Opening fall down CANNY | 3–82 | none | 0.071 | 0.03 | 0.000 |
| Jump sequence in NGCAVE | 443–522 | walk, turn, jump, punch | 0.030 | 0.22 | 0.001 |
| Walking with turns in NGCAVE | 253–332 | walk, turn | 0.020 | 0.07 | 0.001 |
| Jumping in FLEX | 2443–2522 | walk, turn, jump | 0.019 | 0.19 | 0.000 |
| Walking in FLEX | 1893–1972 | walk, turn, punch | 0.036 | 0.09 | 0.000 |

## Whole recording

Every 40-tick segment of the 5,013-tick recording, in ares
(`build/n64/runs/n3-all40`): **58 of 125 pass** all three limits; the median
worst position error is 0.19 and the 90th percentile 2.56. By input: no
input 5 of 7, walking and turning 39 of 69, jumps 14 of 49. The failures are
mostly

- contacts with edges and corners: the original rolls over edges with an
  upward push of 2–4 units/s that the N64 collision does not reproduce, and
  keeps more speed sliding along walls;
- objects the static level lacks: NGCAVE's rocking slab, FLEX's flexing
  platform, Georges and other actors (N4);
- entering the FUNNEL force zone about a tick early.

Matched exactly: straight walking (3.963 units/s top speed), starting and
stopping, turning, free fall with drag and the 25 units/s cap, jump take-off,
float and landing. The decoded rules are in [N64_PHYSICS](../../../N64_PHYSICS.md).
