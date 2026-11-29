# Direct alternate boss exits

Gopher64 v1.2.2 ran six separately converted retail X records from their authored entrances. The cartridges used the shared game loop, recorded ordinary controls, flat room lighting and an 8 MiB configuration. Each route earned its boss award and reached its authored exit with hats remaining. Independent host runs reproduced the exact inputs. Every recorded cartridge state matched the host comparison.

| Record | Exit room | Inputs | Score | Hats | Deaths | Guest fps | Peak bytes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T1X | SEEYAX | 2,445 | 6,000 | 2 | 1 | 31.34 | 4,012,032 |
| RECX | ENDITX | 4,915 | 15,000 | 3 | 0 | 31.29 | 3,848,192 |
| UNX | UNDONEX | 10,636 | 5,000 | 3 | 0 | 31.26 | 4,265,984 |
| PLATTERX | GONERX | 1,274 | 6,000 | 3 | 0 | 31.40 | 3,614,720 |
| CHRISTX | RATENDX | 2,814 | 5,000 | 3 | 0 | 26.11 | 3,930,112 |
| WOODX | WSTARTX | 2,290 | 11,000 | 3 | 0 | 31.19 | 3,938,304 |

Each run captured four completed framebuffers and four audible, unclipped two-second stereo windows at the opening, quarter, halfway and approach points. The whole-run mixer counters passed. CHRISTX averaged 26.11 fps against the 30 fps target. T1X recovered from one death. WOODX earned the boss key, carried it back and finished in WSTARTX. Autonomous boss throws still need separate verification.

With the earlier WATERX, FLINGYX and T2X runs, all nine X layouts have direct cartridge exit evidence. The uninterrupted New Game path selected the nine default records. The later original-game Boss Start comparison appears below. Cartridge map selection was outside the direct-entry check. The original Mac direct-entry inventory and native boss routes provide the reference. Host/cartridge agreement measures portable behavior. [Original Mac inventory](../../M7/retail-level-smoke/RESULT.md) · [Uninterrupted default campaign](../live-campaign-chain/RESULT.md) · [WATERX](../dragonfly-water/RESULT.md) · [FLINGYX](../circus-finish/RESULT.md) · [T2X](../factory-pools/RESULT.md)

To reproduce a route with ares, run `bash scripts/n64/alternate_exit.sh rec fresh-label` from a configured private checkout. The supported archive stems are `t1`, `rec`, `un`, `platter`, `christ` and `wood`. The script regenerates the assets, host trace and cartridge and checks the terminal marker, state parity, framebuffers and audio. The six reported measurements above came from Gopher64. Physical play remains pending.

## Boss Start from the original campaign map

The original Mac game offers Boss Start in the stage submenu after a qualifying checkpoint. Each run copied the same earned Halls profile, selected a stage with ordinary menu input, chose Boss Start and inspected the first gameplay state. All eight available entries opened the alternate layout with one hat, restored the saved score and treasure counts, and resumed the saved whole-second clock. The game reported campaign mode enabled, level mode 1 and replay off.

| Layout | Starting room | Score | Treasures | Saved seconds |
| --- | --- | ---: | ---: | ---: |
| T1X | PLACEX | 6,700 | 7/84 | 359 |
| UNX | SURFACEX | 16,200 | 20/129 | 605 |
| WATERX | DROPITX | 28,500 | 27/60 | 775 |
| PLATTERX | GONE2X | 9,600 | 18/113 | 661 |
| FLINGYX | KGROOMX | 16,000 | 21/99 | 669 |
| T2X | SWITCHDX | 16,500 | 20/109 | 810 |
| CHRISTX | RBOSSX | 15,300 | 20/84 | 490 |
| WOODX | MROOMX | 20,500 | 17/69 | 564 |

Cat Caves had no earned Boss Start in this profile. Its separate direct-entry RECX cartridge starts in ZX. The original profile retained SHA-256 `bff0ab2adbadbd53b1dcb69c852b5f48fd8c0b0f1526babde9d0e6063264a9a7`. Reproduce any available entry with `scripts/verify_native_boss_start.py STAGE PRIVATE_PROFILE FRESH_OUTPUT --host NATIVE_HOST`. [Assembled cartridge inventory](../campaign-assets/RESULT.md#optional-boss-start-layouts)

## Earned Temple Boss Start on the cartridge

From New Game, ares v148 and Gopher64 v1.2.2 each played 27,246 ordinary controller inputs through SEEYA. All 110 sampled states matched the independent host. Both used the stage map to return to Temple, pressed L and entered PLACEX with the checkpoint's 6,700 points, 7/84 treasures, 391 seconds and one hat. Both saved after moving and cold-loaded the same 2,907-byte note, CRC `427e7c53`, at 391.383789 seconds. The original Mac reference above reached the same room with the same score, treasure and hats on its own route at 359 seconds.

A separate Gopher64 run paused after the first checkpoint, before the stage clear. It saved the regular game at 391.203064 seconds, returned to the map with only Temple unlocked, entered Boss Start and saved again. Two fresh Gopher64 processes ran the production ROM with copies of this Pak. A in the title stage selector restored the 12,841-byte regular note in PLACE (CRC `fbbeed51`). L restored the 2,907-byte boss note in PLACEX (CRC `ae5426d4`). Both accepted ordinary movement and pause. A further production check reopened the earned map from pause and reentered PLACEX with L.

Two independent 27-layout conversions and production builds produced identical 62,242,816-byte ROMs. The private review directory is `build/n64/review/campaign-boss-start-20261129/`. Its big-endian SHA-256 is `faac9a1f21a78dca8bf5b4567bd1a38c490df5bd828609cd104524948315c2e7`. The little-endian SHA-256 is `fcc6ec2790ae8f616afecb2f3c08d6a6bbbfd636693548b4193325ff607ae551`. The review includes the play guide and both byte orders. The optional record preserves earned score, treasure, total and time. Original checkpoint enemy counts, physical Pak persistence and ordinary map entrance to the other eight cartridge layouts remain open.

Reproduce the cartridge check with `bash scripts/n64/earned_boss_start.sh CAMPAIGN_27 TEMPLE_ROUTE FRESH_LABEL`. Append `early` to leave Temple at the checkpoint. Both modes use fresh Pak directories.

## Cleared Cat Caves from the original and cartridge maps

The original Mac game can open a cleared stage’s Boss Start even when the profile has no saved checkpoint for that stage. Opening the stage submenu creates a record with all six counters zero. The copied Halls profile had a Cat clear and no Cat checkpoint. Ordinary map input opened RECX in ZX with zero score, 0/0 treasures, 0/0 enemies, one hat and a new clock. A separate original Cat run replayed its recorded ordinary keys through the first Z entrance, walked back from z=329.99 to 326.63 in BALLY, and crossed to z=331.56 in Z. That second crossing also left the Cat checkpoint flag clear. Neither check modified the source profile.

The original-engine map checks now cover all nine boss layouts. Eight restored their previously saved records. The original enemy counters, sampled on the first playable tick, were:

| Stage | Killed | Total |
| --- | ---: | ---: |
| Temple | 3 | 7 |
| Cat Caves, cleared-stage entrance | 0 | 0 |
| Lair | 1 | 13 |
| Dragonfly | 5 | 12 |
| Monkey | 2 | 8 |
| Circus | 2 | 11 |
| Spikes | 2 | 5 |
| Rat | 0 | 14 |
| Halls | 3 | 11 |

The assembled cartridge derives earlier clears from the furthest unlocked stage and records a completed Halls separately. A saved checkpoint takes priority. Gopher64 loaded a copy of the Halls note earned by the earlier Rat-to-Halls transfer (13,858 bytes, CRC `e34dc51f`). From pause, the controller returned to the map, selected Cat and pressed L. The diagnostic reached ZX at 0.032 seconds with zero points, 0/0 treasure and one hat. It moved, paused and saved. The production ROM repeated that route and wrote a 1,737-byte Boss Start note, CRC `f681a172`. A new production process restored it by selecting Cat and pressing L at the title. The older Rat and Halls notes extracted from the resulting Pak both matched their original contents.

The two independently staged 62,242,816-byte production builds matched. The private review with both byte orders is `build/n64/review/campaign-cleared-boss-20261129/`. The big-endian SHA-256 is `09ab7004e585b21a38194a4d5a7cd282bdd1dcac682b5e51cedbe780aedf7dc8`. The little-endian SHA-256 is `13da28d8f0d2309f029701a0807ff402e2c34696c0b3c574b37a245e7cb44ffc`. To repeat the instrumented route, build `n5_cleared_boss_start.z64` against the 27-layout staging and use a copy of the earned Rat-to-Halls Pak. The cold cartridge checks cover score, treasure, time, controls and persistence. Restoring the original enemy statistics on the cartridge remains open.

## Enemy counters at an earned checkpoint and after cold load

From New Game, 24,452 ordinary inputs brought the cartridge to Temple’s regular checkpoint. It matched every one of 98 host samples. The original Mac and cartridge both entered PLACEX with 3 enemies defeated out of 7 spawned, 6,700 points, 7/84 treasures and one hat. The N64 route stored 391 whole seconds. Its new 2,925-byte Boss Start note (CRC `6c434fed`) restored 3/7 at 391.383789 seconds. A separate cold process loaded the older 2,907-byte note, CRC `ae5426d4`, and accepted ordinary movement with its historical enemy counts marked unknown.

The optional 27-layout campaign stores known enemy pairs for the current layout and earned checkpoints. A regular legacy note can reconstruct counts from surviving actor records when their lifetimes are unambiguous. Older boss notes lack the pre-entrance encounter history. Notes written by the standalone Temple keep their existing format. The original and cartridge direct Dragonfly boss runs started in DROPITX with one enemy and finished in WATENDX with all nine defeated. Both recorded total births of 1, 3, 6 and 9. The native route reached the authored exit after 10,882 states. The portable route took 3,409 states and the cartridge identified all nine defeated actors. Their combat timing differs. Use `n64/tools/check_swarm_counts.py` with the original campaign CSV, portable CSV and cartridge log to check both exits.

Every pre-existing host field matched across all 27,247 ordinary Temple states, 59,094 perfect normal Dragonfly states and 3,409 alternate Dragonfly states. Normal Temple ended at 4/7 and Dragonfly at 16/20. The exact production image loaded the new regular note (12,859 bytes, CRC `1d713705`) and the boss note in separate Gopher64 processes. Both accepted movement and pause. The donor Pak remained byte-identical.

Two independent builds of the 27-layout campaign reproduced both byte orders. The private review is `build/n64/review/campaign-enemy-counts-20261129/`. Big-endian SHA-256 is `62ccb01e2b013c2bc9b8b21cfaa54de36fc1eb45698841df0dec7e0169625708`. Little-endian SHA-256 is `76ab3d6fd2209a10dbdb8c11e3bd53e362cb15029d086bfa7e806f4fbe110fae`. Physical Pak recovery and the other eight stage-specific cartridge enemy checkpoints remain open.

## All nine Boss Starts after one New Game

The 27-layout diagnostic ran from the title through the nine normal stages, the 1,530-frame ending and the Halls results in Gopher64. All 1,490 sampled states from 369,027 gameplay inputs matched the independent host traces. All 18 regular stage entry and exit captures matched the earlier assembled run pixel for pixel.

From the earned map, standard controller inputs opened every Boss Start in reverse campaign order, moved, paused and returned to the map. Each entrance retained the normal stage checkpoint's score, treasure and whole seconds, and opened with one hat. Spikes used the later SWITCHD checkpoint (16,500 points, 20/109 treasures, 722 seconds). The mixer produced 201,479,168 stereo frames through the return to the map, with zero clipped frames, underruns or mismatches among 307,200 audited samples.

Repeat with the boss-starts assembly and the nine normal host traces using the `boss-map` mode of `scripts/n64/live_campaign_ending.sh`. This result covers emulator play through the map. Physical console acceptance remains open.
