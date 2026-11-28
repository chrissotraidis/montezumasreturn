# Monkey Madness from normal entry

## Source and runtime checks, 28 November 2026

The native loader resolves a room name against the rooms declared in the current level. Lookup at 00452b48 returns a null pointer on a miss. The caller at 004a9220 stores the result and formats a diagnostic for the missing name. The N64 converter now emits that diagnostic and writes an empty neighbor in precisely that slot. Declared neighbors, order, placement and collision stay intact. The strict source parser remains available. The private instruction study is in build/links/native-lookup.txt.

The source inventory reads all 28 level records in 18 archives. Exactly four have unresolved links.

| Record | Declaring room | Missing neighbor | Slot (zero-based) |
| --- | --- | --- | --- |
| PLATTER | DOWNDROP | PLATEND | 5 |
| FLINGY | BUFTRICK | TRAPSEC | 5 |
| FLINGYX | SHORT | TOBOSS | 2 |
| WATERX | DROPITX | DROPINX | 4 |

Default PLATTER now converts with 37 rooms, 61 textures, eight music streams and 70 sound effects. WAXOFF contains two draw triangles with exactly zero area. The flat room renderer omits those two and reports the count. The canonical save geometry and authored collision still include the original records. The Temple filesystem, including the save asset ID, reproduced byte for byte against the reviewed demo.

The playable Monkey-Madness.n64 cold-booted in stock Gopher64 v1.2.2. A window owned by the process running that exact ROM showed APE, its pause panel and resumed play. SHA-256 is 531389deace5d69a3692315d4e9884edc0351aef3afdb7d714b0d48b4433057f.

The first ares v148 replay used the same ordinary control fixture as the native Monkey opening. Max dropped from INAPE to APE, climbed five ledges in FIRSTUP and reached PLATRO with three pearls. All 1,693 records matched the host exactly. A longer run crossed the lava on the right float, hopped onto four overhead beams and reboarded between them. At HUBEAST Max had 3,500 points, seven treasures, three hats and 20% health. All 6,971 records matched at zero position error. Four paired framebuffer and PCM samples passed. Audio submitted 3,583,488 stereo frames with no clipping, underruns or audited mismatches. Memory peaked at 5,416,960 bytes. The replay averaged 31.2445 fps over 3,491 completed frames. It is shorter than the full 12,000-frame profiling requirement.

The private campaign-links worktree contains build/links/Monkey-Madness, including the playable cartridge, converted filesystem, host traces and opening and lava-test ares receipts. To repeat these routes use the normal first-room mode, the Monkey native opening clock, fixtures.monkey_opening or fixtures.monkey_platro, and the n5_level_prefix_av cartridge target.

## Earned arrow and first tooth

The next ordinary route defeats ACHUCK and HCHUCK, earns the double arrow in GLASSES and crosses the four moving ledges to LOWUPTRI. All 13,273 cartridge records matched the host at zero position error. The run averaged 31.03 fps and used 5,715,968 bytes. It submitted 6,859,776 stereo frames without clipping, underruns or audited mismatches. Max reached the tower with 6,600 points and 10% health. The native reference reached this point with 60% health. Use `fixtures.monkey_n64_arrow` to reproduce the input.

The portable route then times five tower lifts, crosses the upper platforms and uses the earned arrow at the TOOTHBAR socket. The `n5_monkey_socket` target checks the starting inventory, the earned item, consumption and activation of all three authored recipients. Run `fixtures.monkey_n64_toothbar` from normal entry and pass the resulting recording to the test cartridge. Decode its paired captures with `av_log.py --monkey-socket`. Ares recorded the earned inventory at tick 10,737 and its consumption and all three enabled recipients at tick 16,412. All 16,583 host and MIPS states matched. The death-free run finished with three hats, 13 treasures and 9,600 points. It averaged 31.26 fps across 8,299 frames with 5,908,480 bytes peak RAM. Four paired frame/audio windows, residency and all 8,504,320 stereo frames passed.

The first-tooth route continues through UPHEAD, takes the spearhead, rides three lifts and engages both pit lizards using ordinary movement and kicks. Their deaths open the gate. The pickup adds 100 points and Max returns to UPHEAD carrying the tooth. The cartridge matched all 23,152 host states with zero position error. The 11,585 rendered frames averaged 31.26 fps with 6,215,680 bytes peak RAM. Four paired AV windows and residency passed. It submitted 11,870,208 stereo frames with zero clipping or underruns. The run fell short of the 12,000-frame profile length. The portable fixture is `fixtures.monkey_n64_first_tooth`. The longer portable-host route jumps between the Hub ledges and rides the wedge through HUBSOUTH. Leaving the LONGPOKE lift at a player height below −5.45 lets Max earn the second spearhead and return to HUB at 421.90 seconds with 9,900 points. Use `fixtures.monkey_n64_spearheads`. The next fixture, `fixtures.monkey_n64_cannon`, returns across the lava for the third spearhead, opens SPDOOR, climbs all nine alternating spinning decks and reaches CIRCDRP at 609.91 seconds with 10,000 points and full health on the portable host. The second tooth, Taylor and the earned stage exit remain open.

## Other affected stages

The four-room FLINGYX alternate now converts and stages its zero-track music catalogue and 31 sound effects. Its Aztec-Circus-Alternate.n64 cold-booted into KGROOMX in Gopher64, paused and resumed. SHA-256 is d4faf3b03d79c68d11df9e5b012da092b6e89ee353e4d2300b49e53d05f9fab4. Four missing source textures still use the converter fallback. This is a direct alternate cartridge. Campaign entry and completion remain open.

The default Circus record reaches THWACK, whose five nested transforms combine a bounce, three sinusoidal translations and a final rotation. WATERX reaches the finite factory-product conversion gate. Neither stage has a verified normal N64 exit.
