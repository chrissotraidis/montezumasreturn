# Room and direct-neighbour residency

Status: **PASSED for this slice; N4 remains partial.** Engine source `7e228b4`,
based on main `ebbd269`. MacBook Air M2, macOS 27.2.1, ares 148 and the pinned
libdragon/Tiny3D. Input ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All game-bearing files, native observations, builds, traces and images stay
ignored. No original/generated engine code was copied.

## Implementation

[The loader design](../../../N64_RESIDENCY.md) keeps logical state and small
indices/joint metadata resident. Persistent payloads follow the current room
and its direct portal neighbours. Far logical/PVS queries borrow bounded
entries; GPU users finish before eviction, and no temporary payload survives
the frame boundary. Logical visibility and actor clocks are unchanged.
Static display lists cannot retain evicted resources. Collision grids follow
room eviction; triangle bounds and ordered query lists follow model eviction.
LV04, OB06, AN01 and all fourteen converted bundles retain their bytes.
SV05 is unchanged: the additional caches are derived state, not saved progress.

Collision model/current-before matrices compose once per shared pose epoch.
Nearby queries reuse an ordered triangle list only while the whole requested
volume fits inside its selection box. Otherwise it rebuilds. A padded model
box rejects empty queries. Surviving indices still run the original primitive
in original order. This preserves contact math, flags and moving-surface
velocity. Model eviction drops its bounds and all associated lists.

The interactive renderer and proof protect their two matrix sets with RSP
syncpoints and use three buffered camera/projection matrices. The production
proof counts RDP-completed frames through the normal presentation callback;
it drains all submissions before reporting. Only four requested image copies
wait on the CPU. The older serialized diagnostics remain reproducible.
Completion latency, CPU submission time and whole-run frame rate are distinct.

PCM diagnostics/captures read a cached alias after explicit invalidation of
the completed mixer output. AI receives the original unchanged uncached
buffer. The first 24 buffers are compared value for value, including ring reuse.
The audit limit is selected before mixer granularity changes, so this does
not establish two complete rotations of the final ring. Statistics
accumulate locally per buffer without changing the samples or codecs.

## Complete replay and rendering

Fresh `residency-depth-final` preserves **26,421 exact host/ROM rows**, maximum
position error zero, all 28 native room transitions/14 score changes/four kills
and the expected PLACE hat loss. SEEYA completes with **12,700 points, eight
treasures and two hats**. All 76 actual combat records and 162 actual draw
matrices match exactly. All twenty PNGs, including six death views and the
finish, are pixel identical to `strike-phase-temple`. The earlier streamed
proof `residency-temple-2` on `9ae8dab` also passes those checks.

Twelve host SV05 save/reset/load checkpoints retain every joint/draw frame
and the complete replay at 13,462 bytes. The input recording remains
byte-identical, SHA-256
`83e42b6e7d05616462f957a0dc46ea17b9079bd424cf00d645d9fcca574fa1c5`.
The file-backed animation sampler matches 5,340 raw and 5,340 blended queries
bit for bit, including eviction, empty clips and cross-clip offset rejection.

## Production timing, memory and audio

`residency-pipeline-4` passes the unchanged **30 fps gate: 30.1540 fps** over
438.349489 seconds. All **13,218 submitted frames complete**, with 13,218
completion records and exactly four retained-image waits. The four actual
AI/PNG windows pass and were visually inspected; all four images also match
the earlier serialized captures pixel for pixel.

The conservative recorder-inclusive footprint is **5,634,048 / 8,388,608
bytes**, including a 65,536-byte stack reservation. Arena peak is 4,858,360;
observed live allocation peak is 4,926,352; static image end is 556,552.
The stack reservation is not a measured stack high-water. The 4,980,736-byte
ROM has SHA-256
`d81b108ae24ccd5dfe2979e4181ece10933c5a8296f6f2fd54d12e5aabd0bf2a`.
A private copy remains beside the proof; no ROM is committed or distributed.

All 28 current/direct-neighbour set changes and 13,246 prune audits pass:

| Raw payload | Peak bytes | Limit bytes | Loads / evictions |
| --- | ---: | ---: | ---: |
| Rooms | 59,936 | 196,608 | 41 / 39 |
| Models | 109,760 | 327,680 | 128 / 125 |
| Curves | 261,776 | 262,144 | 100 / 100 |
| Decoded sprites | 95,288 | 262,144 | — |

Post-prune combined payload peak is 288,840 bytes. The individual peaks do
not describe simultaneous occupancy. Derived bounds/lists, indices, matrices
and recorder allocations count in the total footprint above. There are
559,994 collision queries/38,202 matrix-pair compositions and 1,459,148
forwarded candidates from 15,143,378 potential triangle visits. Ordered lists
rebuild 2,342 times.

Actual AI output totals 14,100,992 frames, peak 19,186, RMS 1,721.0486,
with zero clipping samples or starvation events. The cached read audit covers
**24,576 values with zero mismatches**; 27,541 buffers are processed. The
isolated `residency-pcm-cache-music` waveform passes too. Opening/enemy/boss/exit
windows retain 64,000 stereo frames each at 31,995 Hz. Their generation sample
positions and framebuffer metadata are retained; normal AI queue latency
prevents a claim of sample-exact screen/audio synchronization.

This is a whole-run average, **not a sustained minimum for each room**.
Logic averages 10.063 ms, worst 57.498; CPU draw submission averages 12.196 ms,
worst 69.671 (tick 13,830). Maximum sampled deadline backlog is **12.8043 s**
at tick 5,000; final elapsed time exceeds recorded stage time by about 8.79 s.
Deadlines are not reset to hide missed time. Completion latency averages
0.319 ms, worst 2.912, and overlaps CPU work. The 1 ms coprocessor sampler's
largest gap is 1.210 ms. Activity estimates remain statistical; ares's
nonmonotonic busy counter cannot establish GPU busy nanoseconds. No physical
N64 timing or controller-input claim follows. See [N64_PROFILING](../../../N64_PROFILING.md).

## Regressions and reproduction

**Forty-three tests and all seven fresh baseline ROMs pass** (`residency-final`):
N3 routes 5/5 and host whole recording 63/125, matching the resumed baseline.
Fourteen bundles, music and effects remain deterministic. The three movement
routes retain zero floor fall-through, averaging 22.153/29.161/16.327 ms and
peaking at 32.173/32.899/31.164 ms. The legacy object-heavy short walk renders
every tick and beyond the production portal set: **37.728 ms average,
61.263 ms worst**, heap 1,374,992. This regression remains explicit and is not
represented as the production frame-rate result.

Focused actual ROM regressions pass:

- Guard: 2,334 states and 133 lifecycle records, including lineage reuse.
- Gem: 15,873 states and 484 lifecycle records, including pickup cache reset.
- Feathers: 5,001 states, 19,878 exact particle records, 39 births/expirations,
  peak 22.
- Fire: 970 states, sixty samples and 0.0144 health loss.
- Attachments: 1,251 states, 48 matrices within 0.000002.

The N1 frame 20 is pixel identical to the earlier baseline. Synthetic tests
cover cache budgets, GPU-drain refusal and safe teardown, ordered contacts,
model rotation/offset, surface velocity, contained/moving query volumes and
eviction/rebuild. The completed-frame gate rejects uncompleted submissions;
the audio gate rejects stale cached PCM.

```sh
python3 -m unittest discover -s tests
bash scripts/n64/temple.sh <fresh-label> n4_depth_temple
bash scripts/n64/temple.sh <fresh-label> n4_av_pipeline
bash scripts/n64/check.sh <fresh-label>
```

Use the SDK/private-Python environment in [N64_RESUME](../../../N64_RESUME.md).
`factory.sh guard`, `factory.sh gem`, `particles.sh`, `fire.sh` and `torch.sh`
reproduce their bounded regressions with fresh labels. The code/bundles and
all private hashes/manifests accompany each run.

## Failed methods retained

The first full-script build stopped before ares because a live reporting call
passed a pointer-to-pointer; `9ae8dab` fixes it. No emulator pass is claimed
for that attempt. After three failed synchronized methods, the resume plan
records the change of approach. Unsuccessful damage-transform, exact-joint
and segment-angle caches were removed rather than silently retained.

| Private run | Mode / method | fps | Result |
| --- | --- | ---: | --- |
| residency-av-1 | Serialized; membership fast path | 28.9289 | Failed timing |
| residency-av-2 | Serialized; damage-transform cache | 28.4358 | Failed; cache removed |
| residency-av-3 | Serialized; exact joint cache | 28.2343 | Failed; cache removed |
| residency-av-4 | Serialized; segment-angle cache | 28.7922 | Failed; cache removed |
| residency-av-5 | Serialized; collision frame reuse | 29.3162 | Failed timing |
| residency-pipeline-1 | Completed-frame callback proof | 28.9289 | Failed timing |
| residency-pipeline-2 | Cached PCM reads | 29.1048 | Failed timing |
| residency-pipeline-3 | Per-triangle bounds / buffered viewport | 28.6350 | Failed timing |
| residency-pipeline-4 | Whole-model rejection / ordered reusable lists | 30.1540 | Passed |

Earlier raw/pose-cache equality tests describe those removed experiments,
not the final implementation. The serialized diagnostics are not relabelled
as production passes. A host counting attempt omitted bridge entity telemetry
and timed out at 18,015; it is retained as `residency-collision-counts-partial.*`
and was replaced by the complete correctly configured run.

Native AI navigation/role choices and Max strike contact/recoil proxies remain
approximate. The final fidelity review, actual final SV05 Pak/reboot,
restart/controls, secondary checks and completion audit remain in N4. N5 still
requires a fresh go-ahead.
