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

With the earlier WATERX, FLINGYX and T2X runs, all nine X layouts have direct cartridge exit evidence. The uninterrupted New Game path selected the nine default records. Selection of an X layout through ordinary campaign progression remains unverified. The original Mac direct-entry inventory and native boss routes provide the reference. Host/cartridge agreement measures portable behavior. [Original Mac inventory](../../M7/retail-level-smoke/RESULT.md) · [Uninterrupted default campaign](../live-campaign-chain/RESULT.md) · [WATERX](../dragonfly-water/RESULT.md) · [FLINGYX](../circus-finish/RESULT.md) · [T2X](../factory-pools/RESULT.md)

To reproduce a route with ares, run `bash scripts/n64/alternate_exit.sh rec fresh-label` from a configured private checkout. The supported archive stems are `t1`, `rec`, `un`, `platter`, `christ` and `wood`. The script regenerates the assets, host trace and cartridge and checks the terminal marker, state parity, framebuffers and audio. The six reported measurements above came from Gopher64. Physical play remains pending.
