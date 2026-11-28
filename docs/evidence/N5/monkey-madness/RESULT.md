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

## Other affected stages

The four-room FLINGYX alternate now converts and stages its zero-track music catalogue and 31 sound effects. Its Aztec-Circus-Alternate.n64 cold-booted into KGROOMX in Gopher64, paused and resumed. SHA-256 is d4faf3b03d79c68d11df9e5b012da092b6e89ee353e4d2300b49e53d05f9fab4. Four missing source textures still use the converter fallback. This is a direct alternate cartridge. Campaign entry and completion remain open.

The default Circus record reaches THWACK, whose five nested transforms combine a bounce, three sinusoidal translations and a final rotation. WATERX reaches the finite factory-product conversion gate. Neither stage has a verified normal N64 exit.
