# N4 subset: Controller Pak progress

Implementation `0f83837`, proof-runner correction `6370ebe`. MacBook Air M2,
macOS 27.2.1, ares 148, libdragon `39d0d6096`, Tiny3D `49c2537`. Disc
provenance remains in [INPUTS](../../../INPUTS.md). All game-bearing data,
Pak images, ROMs, screenshots and traces remain ignored/private.

## Progress format and UI

The interactive pause menu now offers L save and R load. The ROM's advanced
homebrew header requests a Controller Pak on port 1. The first read-only
probe otherwise found a Rumble Pak; the header probe finds a formatted
32 KiB Pak with 123 data pages and sixteen note entries. No emulator
settings outside the isolated test directories were changed.

`MR64SV01` snapshots contain player/contact/rope/attack state; campaign
hats/time/regeneration; body path and enable state; event flags, counters
and pending actions; enemy state/damage; taken pickups; animation clocks,
selections and random state. They exclude pointers and padding, encode
floats/integers in big-endian order, and protect the header/payload with
CRC32. `saveid.bin` binds progress to the converted gameplay assets.
Validation completes before any state is applied. Derived transforms are
recomputed and checked against their original values in the proof.

Two owned notes, `MR64.HB-TEMPLE.A` and `.B`, alternate. Saving checks free
pages/note entries, leaves the newest valid slot untouched, writes the
inactive slot, then closes/remounts/reopens it and compares its bytes.
Loading chooses the newest valid compatible generation, with CRC fallback.
The game does not format, repair or delete unrelated notes. See
[N64_SAVES](../../../N64_SAVES.md) for the format and limits.

## Portable and actual-media checks

Nineteen tests pass. The synthetic save fixture round-trips every mutable
category, rejects a one-bit fault at each of its 601 byte offsets without
changing state, rejects a CRC-valid invalid room, rejects truncation and
wrong assets, preserves static metadata, and checks a standard CRC vector.
These are protocol tests, not original gameplay evidence.

The host integration resets/restores real Temple progress at ticks 2,500,
6,000, 10,000, 18,000, 22,000, 24,001 and 24,550. All snapshot bytes and every
body transform match after restoration. Sizes range from 10,963 to 11,017
bytes. The full 25,785-row route still matches the ordinary host run with
zero position error and finishes with native events. The input streams
are byte-identical too.

Final synthetic ares media/UI fixtures:

| Private run | Observed result |
| --- | --- |
| `pak-menu-final` | Real L-save and R-load filesystem operations restore the saved 7.199964-second progress after a synthetic session reset; pause/resume/restart pass. Saved/loaded notices fit the captured HUD. |
| `pak-missing-final` | Both buttons return missing-accessory status, show the message and preserve progress; no clipping or starvation. |
| `pak-filesystem-final` | Alternating generations 1 → 2 → 3; corrupting newest A falls back to B/2; replacing the corrupt own slot works; full data pages and full note table reject writes while keeping generation 1 loadable. |
| `pak-filesystem-final` | An unrelated 512-byte sentinel note remains byte-identical; incompatible asset IDs refuse read/write and preserve the prior notes. |

The filesystem fixture requires a fresh empty private image before writing
its synthetic filler/sentinel notes. It never tests against an existing
user Pak. These checks establish the tested payload/capacity cases, not
recovery from arbitrary electrical damage or filesystem metadata corruption.
The menu probes use synthetic pad samples; physical controller input is
still unverified and separate.

## Earned checkpoint and process reboot

```sh
bash scripts/n64/pak.sh pak-complete-proof
```

This committed run earns the boss checkpoint through the normal controller
recording, saves through the actual SI/Pak filesystem at input tick 24,000,
resets the whole session and reloads. The 11,017-byte snapshot and all body
transforms match. It restores 6,700 points, seven treasures and three hats.
The save uses 44 pages; both generations fit in 88 pages.

The run then completes Temple: **all 25,785 state rows match**, maximum
position error zero at tolerance `2e-6`. Native checks pass all 28 room
transitions, 14 score changes, four kills, 3 → 2 hats, regeneration with
preserved enemy damage, and SEEYA state 4 with 12,700 points.

The harness enables ares autosave in the private directory and waits
31.373 host seconds after completion for its thirty-second memory-save
timer. It then starts a new ares process, loads that disk-backed Pak and
continues the remaining recorded input. **All 1,785 suffix rows match** the
host, including position, facing, room, score, treasure, health, time,
checkpoint, hats and deaths. The cursor is fixture metadata, not part of
the normal save. The 32,768-byte image is byte-identical before/after the
read-only reboot proof.

| Private artifact | SHA-256 |
| --- | --- |
| Write-phase ROM | `585eb57df5b8771952ffc3945456bd70bf7a512f33917eeae71da566e6f0b3bf` |
| Reboot-phase ROM | `c7aa76e8f8452f545e9a127c358c4d49214f1422516485e8f36f600d91c32587` |
| Persisted Pak, before/after reboot | `87758aae54b425ac120c02570a98e6f3f25a00dc72daf3998a0a74cee009c299` |
| Save asset-ID file | `03b74b760357f5c8b1f8d721af31a89eac51218a97126e73b8a86e54409e03b7` |

Write-phase audio: 12,914,176 frames, peak 20,349, zero saturation and zero
starvation; worst pumping 9.669 ms. Reboot audio: 849,408 frames, peak
13,886, zero saturation/starvation; worst pumping 6.197 ms. The full run's
heap at completion is 3,272,632 bytes, not a high-water measurement.
Logic averages 9.823 ms, worst 93.760 ms; drawing averages 10.530 ms,
worst 36.510 ms. Paused save/reset/load I/O takes 1.316 seconds separately.
The suffix reports its actual 1,784 logic ticks: average 8.513 ms, worst
37.263 ms; drawing averages 11.026 ms, worst 28.887 ms.

## Failed approaches and remaining scope

`pak-checkpoint-write` and `pak-checkpoint-fixed` restored all progress and
finished with exact state parity but reported one starvation and stalled
subsequent audio pumping. Switching from the push ring to a silence
callback during filesystem work did not preserve the driver's ring
cursors. Reordering preparation alone did not fix it. The engine now
drains/closes AI during intentional paused I/O and reinitializes a clean
push ring, preserving mixer state/rate and the original buffer size.
`pak-driver-reset` passes, followed by the committed combined proof above.
[Decision 19](../../../DECISIONS.md) records that change of method.

Source inspection also corrected the earlier description of
`audio_init(..., 6)`: it means 240 ms of headroom, carved into fifteen
512-frame buffers, not six buffers. The code uses the explicit latency macro.

The first combined runner (`pak-final-proof`) omitted bridge telemetry from
its second host fixture. That route timed out at the bridge, and its parity
gate correctly stopped before booting the ROM. `6370ebe` supplies the same
bridge telemetry to both host runs; `pak-complete-proof` passes.

`bash scripts/n64/check.sh pak-final-baseline` passes: eleven deterministic
binary bundles plus music/effect streams, seven ROMs, N3 5/5 and host
63/125. The short N4 walk averages 16.700 ms, worst 35.432 ms; its
end heap is 2,996,472 bytes. Private log: `build/n64/pak-final-baseline.log`.
Profiling, synchronized audiovisual completion proof, secondary emulators,
treasure-total/animation review and the final N4 audit remain. This save
slice does not establish N4 completion.
