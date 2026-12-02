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

The first-tooth route continues through UPHEAD, takes the spearhead, rides three lifts and engages both pit lizards using ordinary movement and kicks. Their deaths open the gate. The pickup adds 100 points and Max returns to UPHEAD carrying the tooth. The cartridge matched all 23,152 host states with zero position error. The 11,585 rendered frames averaged 31.26 fps with 6,215,680 bytes peak RAM. Four paired AV windows and residency passed. It submitted 11,870,208 stereo frames with zero clipping or underruns. The run fell short of the 12,000-frame profile length. The portable fixture is `fixtures.monkey_n64_first_tooth`. The longer portable-host route jumps between the Hub ledges and rides the wedge through HUBSOUTH. Leaving the LONGPOKE lift at a player height below −5.45 lets Max earn the second spearhead and return to HUB at 421.90 seconds with 9,900 points. Use `fixtures.monkey_n64_spearheads`. The next fixture, `fixtures.monkey_n64_cannon`, returns across the lava for the third spearhead, opens SPDOOR, climbs all nine alternating spinning decks and reaches CIRCDRP at 609.91 seconds with 10,000 points and full health on the portable host. The full cartridge route below also verifies the return across the lake and nine-deck climb.

## Normal campaign-stage exit

The native run touches the right CIRCDRP reverser once on the rope dismount. The portable dismount briefly crosses its upper edge twice. Stepping off the plate and back on from the ledge reverses the orbit for the westward ride. Max presses the timed left switch, climbs the rope again, takes the second tooth, returns through SANDLAND and seats both teeth in the jaw. He defeats Taylor with ordinary kicks, earns 5,000 points and drops down GONER for the authored completion event.

Ares v148 matched all 44,801 portable host snapshots at zero position error. The `n5_monkey_complete` gate requires earned and consumed arrow inventory, the three socket recipients, Taylor dead, the boss award, checkpoint, a living player and the actual completion in GONER. It finished with 18,600 points, 19 treasures and one hat after two deaths. All 22,411 completed frames averaged 31.25796 fps, using at most 7,251,968 bytes. Residency, full profile, the four opening/shore/arrow/socket video and audio windows and all 22,955,520 submitted stereo frames passed. No underruns or clipping. The boss and ending are verified by live state and the cartridge gate.

The native route ended with 15,600 points, 19 treasures and one hat. Both visited the same 30 distinct rooms and crossed the final 14 room entries in the same order. The portable route also defeats two early guards for 3,000 extra points. Native finish health was 5%, portable 40%. The portable run comprised 47 contiguous room visits and the native run 51.

Reproduce with `fixtures.monkey_n64_finish`, ordinary first-room mode, the native Monkey opening clock and `sim_feedback.py --max-ticks 80000`. Stage the recording as `temple.bin` for the `n5_monkey_complete.z64` target. Decode paired AV with `--monkey-socket`. Private receipts and traces are in the campaign-links worktree under `build/links/Monkey-Madness/full-route`. The separate stock-emulator interactive build is described above.

## Other affected stages

The four-room FLINGYX alternate now converts and stages its zero-track music catalogue and 31 sound effects. Its Aztec-Circus-Alternate.n64 cold-booted into KGROOMX in Gopher64, paused and resumed. SHA-256 is d4faf3b03d79c68d11df9e5b012da092b6e89ee353e4d2300b49e53d05f9fab4. Four missing source textures still use the converter fallback. This is a direct alternate cartridge. Campaign entry and completion remain open.

The default Circus record reaches THWACK, whose five nested transforms combine a bounce, three sinusoidal translations and a final rotation. WATERX reaches the finite factory-product conversion gate. Neither stage has a verified normal N64 exit.

### Gold floor tile at the normal Monkey entrance

Mac presentation 57 is the first nonblack gameplay picture in the INAPE
capture. Max's right boot overlaps the right side of the gold floor tile.
Use the unobstructed left half for comparison. The left, top and bottom
edges measured 143, 103 and 140 in the scaled Mac viewport and 143, 104
and 140 in the earlier assembled cartridge on both ares and virtual Android.
The boot was absent in that cartridge picture. Inside the same 544-pixel
tile region, mean absolute RGB errors were 86.97, 59.13 and 19.59. The
cartridge tile was visibly darker. Repeat with `check_shaft_openings.py
platter NATIVE.ppm CARTRIDGE.png`. A same-image control gave zero error,
and shifting the control down five rows failed the geometry check.

Rays from the cartridge camera hit SAND3 on the APE floor, material 17,
at all 544 pixels. The first simulation update selected two point lights.
A host calculation using the cartridge palette shader yielded a mean red
shading value of 116.04 when interpolated from the original corners and
241.04 when evaluated at the sample positions. Splitting each of the two
floor triangles into four raised the interpolated mean to 206.51. These
numbers describe light modulation before texture sampling.

Two private 4 MiB diagnostic ROMs use the current renderer, the same ten
ordinary entrance inputs, and 171 individually audited files apiece.
The finer floor adds three packed vertex pairs and 112 bytes of mesh data.
All 45,118 host states through GONER, entity output and the end-of-route
save matched with both room meshes. The picture comparison is queued.

### Lighting at the Monkey Madness entrance

The first presented native fall frame is 57. On virtual Android the original
and subdivided cartridge meshes placed the left, top and bottom edges of the
shaft tile within 0, 1 and 0 pixels of that frame. Across the same 544 interior
pixels, the mean absolute errors in red, green and blue fell from 86.97,
59.13 and 19.59 levels to 20.11, 13.34 and 6.11. These measurements cover
the first entrance view.

The flat-lit production converter now bisects the two upward-facing sand
triangles in this room. A decoded comparison of all 37 rooms reproduced every
trial triangle in draw order, including position, texture coordinates, color
and light material. Collision, force zones and the save identity matched the
previous assets. The PLATTERX layout kept its previous mesh size and save
identity. The converted regular route reproduced all 45,118 host gameplay
states and the end save. A fresh capture from the production converter build
is queued behind the full campaign replay.
