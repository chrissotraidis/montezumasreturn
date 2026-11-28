# Circus launcher ball on the ice ramp

## Native and portable behavior

The ordinary Aztec Circus route reaches the launcher, pushes TOSSBLOK into the basket and fires at the moving west gong. The native shot starts at (32.86, −6.96, 108.18), strikes near the top of the ramp and rolls back down. It passes z=122.42 at 235.00 s and stops on the loading floor near (37.57, −5.68, 109.41). On the previous portable build the same shot opened the gate, but the returning ball stalled at z=127.20 on the slope.

The triangle under the stalled ball is face 91 in BASHOOT2. FLINGY.TSM maps its FLOOR691 texture to FULLICE, whose FLINGY.SAT definition gives zero kinetic friction. The former movable-body integrator applied a fixed 0.5 coefficient on every surface. The converter now marks textures with authored zero kinetic friction in an optional packed ICE1 table following the existing gameplay records. The level's own TSM and SAT independently take precedence over their MONTE fallbacks. A passive movable reads the flag from its supporting room triangle. Older assets retain their established response. The table adds 14 bytes to Circus, with no change to the save asset ID (4158e75a), geometry, saved fields or record indices. Temple's freshly generated gameplay filesystem is byte-identical to the reviewed demo with the menu assets excluded from conversion.

On the revised ordinary host route, the first shot opens WLINK, the ball reaches z=127.58 and then rolls back through z=122.86. Its resting point is (27.04, −5.68, 109.39). The native ball returns on the east side of the loading floor and the portable ball returns on the west side. On a further portable-host run, Max met the returning ball on the west side, pushed it back into the basket, and hit the south gong at 263.05 s. The next ball stops near (29.26, −5.68, 108.73). Max loads it a third time and opens the east gong gate at 279.19 s. The repeatable `fixtures.aztec_n64_launcher` run ends with 17,564 controller updates and 8,500 points. The later host experiment crossed the opened passage into SQUIRTUP, defeated the guard and reached the elevator shelf.

An experimental build applied every non-default kinetic coefficient. Sticky sand in Lair changed normal controls starting at tick 15,926; the trial did not retain its established boss exit. The zero-friction subset preserves that exit. Nonzero material tuning, the player and moving-body surface material overrides remain separate work.

## West gong and return on MIPS

Ares v148 matched all 15,292 host states exactly. The cartridge asserts the west gate starts closed, opens on the ordinary shot, and TOSSBLOK reaches z > 126 before returning to rest on the loading floor. It recorded the gong at tick 14,740 and a final ball position of (27.0417, −5.6821, 109.3868), with zero velocity. Max finished with three hats, 8,500 points, 15 treasures and 40% health.

The 7,658 completed frames averaged 30.408 fps. Memory peaked at 6,248,448 bytes; all 16 room residency masks passed. The four paired framebuffer and PCM windows passed, with 8,067,584 stereo frames, zero underruns, zero clipping and zero audited mismatches. Only the full profile's 12,000-frame length requirement was unmet. The second and third gong results above are portable-host evidence.

To reproduce the MIPS check, convert normal FLINGY with scene lighting and flat room lighting. Drive `fixtures.aztec_n64_west_gong` with first-room entry and the native Circus normal-finish clock, stage its recording as `t1/temple.bin`, and build `n5_circus_west_gong.z64`. The verified receipt is under `build/ice/west-gong/long-ares` in the circus-friction worktree.

## Normal-stage regressions

| Stage | Replayed states | Final room and score |
| --- | ---: | --- |
| Temple | 26,526 | SEEYA, 12,700 |
| Cat Caves | 35,886 | ENDIT, 45,900 |
| Lair | 38,093 | UNDONE, 19,200 |
| Monkey Madness | 44,801 | GONER, 18,600 |
| Spikes | 34,836 | T2DOWN, 16,500 |
| Rat Race | 26,833 | RATEND, 16,800 |

All six reached the authored campaign-stage exit. Lair matches its existing successful cartridge trace. The other five match paired executions of their respective controller recordings on the host with and without the new table, with zero position error. All 192 host tests passed, including legacy gameplay records, bonus objective strings followed by surface flags, malformed trailers, alternate table resolution and cross-byte texture indices. Evidence is private under the circus-friction worktree's `build/ice` directory.
