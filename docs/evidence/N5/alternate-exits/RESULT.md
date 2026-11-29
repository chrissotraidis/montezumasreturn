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
