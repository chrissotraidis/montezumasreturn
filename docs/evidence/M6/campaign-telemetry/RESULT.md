# Original room, combat, and campaign state

Set `MONTE_CAMPAIGN_TRACE` to a CSV path when running the native game.
The CSV is line buffered for a live reader and contains the existing
motion columns followed by the level, room, input, and campaign columns.
`MONTE_GAMEPLAY_TRACE` keeps its original numeric schema. Each sample is
taken after the original gameplay update returns; the diagnostic reads
the guest arena without changing it. It samples gameplay ticks, including
the tick that sets an exit state, rather than sampling menus.

For a private direct-level check with an FMV-off play directory:

```sh
MONTE_CAMPAIGN_TRACE="$PWD/build/temple-campaign.csv" \
RECOMP_GUEST_ARGS='-wt1.wpr t1' \
python3 scripts/run_native.py
```

| Columns | Original location and verification |
| --- | --- |
| `level`, `room` | Level stem at `0x00794b04` written by `0x004a9d08`. Room stem is inline at the pointer in `0x00714de0`; movement updates it at `0x0045c562` and the original debug HUD reads it at `0x0045c954`. |
| `active_scans`, `pressed_scans` | Hexadecimal scan codes separated by colons. The original keyboard queries `0x004b2070` and `0x004b20ac` read masks `3` and `2` respectively from the byte table at `0x00796750`. |
| `locomotion`, `combat_phase`, `combat_type` | Player mode at `[0x00714ebc] + 0x168`; phase/type bytes at `0x00714ec0`/`0x00714ec6`. The type retains its last value while the phase is zero. |
| `health`, `air`, `lives`, `score` | Original HUD and game globals `0x00794a9c`, `0x00794aa0`, `0x00794aa4`, and `0x00794a90`. |
| `treasure`, `treasure_total`, `timer` | Collected treasures at `0x00794ab4`, level total at `0x00794ba8`, and timer at `0x00794ba4` (`-1` for untimed). |
| `stage_seconds`, `sim_dt`, `next_dt` | Accumulated stage time at `0x00794ab0`, simulation delta saved before physics at `0x00714b9c`, and the delta for the next update at `0x00714b4c`. The original death/reset path can reset both delta fields. |
| `campaign_index`, `campaign_enabled`, `level_mode`, `state`, `exit_flag`, `replay` | Original globals `0x00791a84`, `0x007920e8`, `0x0079211c`, `0x004efc08`, `0x004efc04`, and `0x00714d1c`. `campaign_enabled` and `replay` report whether the original values are nonzero. |
| `checkpoint`, `best_time_recorded` | Current main-level record: flag bit at `0x007928c6 + 0x19 * index`, and presence of a time at `0x00792158 + 0x51 * index`. See the [binary audit](../../../BINARY_AUDIT.md). |

Apple Silicon, macOS 27.2 (26B123), original U.S. V1.29W data and AOT map
v3. A live input script entered `CANNY`, `FUNNEL`, and `NGCAVE`. Left Shift
(`2a`) and Space (`39`) activated two distinct combat types on the same
ticks that the original keyboard reported the presses. The original
Temple replay crossed 12 named rooms, collected 9 of 84 treasures,
earned 7,700 points and took damage. Its 5,013 original motion rows
matched the earlier replay without the campaign diagnostic exactly,
excluding host elapsed time. The direct-level test does not award a
campaign completion.

Private evidence: `build/audit-smacker/campaign-trace-final/` contains
the binary hash, input script, logs and both CSV schemas. The additional
timing probe in `build/audit-smacker/campaign-trace-timing/` observed
255.462341 stage seconds in the Temple replay, within 0.00008 seconds
of the sum of the original replay's frame times. The unpaced live run
advanced 33.799 stage seconds over 14.185 wall seconds with the original
minimum simulation step of 1/120 second. Both runs shut down through
the original guest `ExitProcess(2)`.
