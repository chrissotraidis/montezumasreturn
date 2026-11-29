# Aztec Circus boss and exit on the host

Both shipped layouts reach ENDIT with ordinary controller input on the host simulator. The last completed cartridge check reaches KGROOM in the normal layout. Full boss-to-exit MIPS replay checks for both layouts are pending.

## Route

Max starts in FIVEJUMP. The route crosses the [launcher and elevator](../circus-shaft/RESULT.md), earns the [west key](../circus-west-key/RESULT.md) and solves the [three-button block puzzle](../circus-arena/RESULT.md). It reaches King George at full health with one hat. Max operates the original south, north and south switches while the king crosses the hammer sweep. The third blow triggers the king's death actions, awards 5,000 points and opens the floor. Max walks through that opening into ENDIT.

## Original and portable behavior

The normal retail trace shows the king taking 10 → 7.4 → 2.2 → 0 health in three hammer passes. A repeat of the original keyboard recording with land-controller state tracing matched the 42,017 observed original states through the fall. The king was in his ordinary walking state at the start of all three damaging passes. The original transitions to state 4 at tick 42,030, stage time 731.663 s, with 21,000 points, one hat and 60% health.

The portable host reaches the arena at tick 36,671, stage time 639.102 s, with 13,500 points. Its three hammer passes take the king to 7.5, 2.3 and zero health. Entry to ENDIT is at tick 39,468 and 685.045 stage seconds. The authored completion event fires at tick 39,639 and 687.779 stage seconds, with 18,500 points, one hat and 50% health. The 2,500-point difference was already present when the two runs entered the boss room. The arena-to-completion interval is 48.677 portable stage seconds versus 62.582 native. Boss goals and contact duration vary.

## Walker navigation and contact damage

The stock level index links the arena to a version-5 area header and a packed navigation grid. The king selects plane 6. Each cell's low three bits give the usable plane, and the high bit can block passage. The conversion retains the authored cell origin and spacing. The portable scared-enemy controller chooses walkable destinations inside the area. It samples sixteen retreat headings when Max comes within the authored retreat distance plus their radii. The implementation supports direct walkable segments. The king resumes ordinary walking when retreat expires or a retreat destination is unavailable.

A separate native observation of the shipped FLINGYX boss layout recorded the king's actual map cell, path index, current goal, retreat goal and retreat timer. The ordinary controller kept visiting interior destinations while Max stood at a switch beyond the king's walking area. In one sample Max stood at cell (62,20) and the king's targets were (39,110) followed by (32,66). The king entered its explicit retreat state near Max. The first measured retreat started with 11.439 s remaining and ended early at the map boundary. The portable random number stream is deterministic across replay and save/restore. It is local to each walker.

The hammer's triangles use a material that the normal FLINGY surface table assigns a 0.1 contact penalty. FLINGYX assigns 3 to the same material. For a walker configured to lose health through texture contact, the portable controller computes the normal-layout loss during ten sphere-motion substeps. Revising the player contact table at the same time changed health in four established routes and prevented one Monkey Madness finish, so player contact behavior remains a separate comparison. The existing non-enemy torchbearer controller continues to run its verified Temple route.

## Alternate boss layout

The alternate FLINGYX layout puts Max near the boss. Its hammer contact exceeds the original land controller’s measured 0.5 threshold for entering the hit animation. During that animation each pass inflicts damage once. The original alternate run took the king from 10 to 7, 4, 1 and −2 health on separate passes. The host reproduces those four health changes at ticks 438, 1,106, 1,736 and 2,652. It completes ENDIT at tick 3,457, stage time 64.152 s, with 5,000 points, three hats and 60% health.

## Save/restore and existing routes

The host reset and restored live saves at ticks 36,780, 37,400 and 39,200. Those points fall before the first hammer strike, between strikes and after the kill. Payload sizes were 13,318, 13,312 and 13,318 bytes. The resumed route reproduced all 39,639 original host states with zero position error through campaign completion.

In the alternate layout the host restored saves three ticks after the first, third and final damaging hits. Each payload occupied 2,538 bytes. All 3,457 compared player states matched with zero position error. The per-tick exported actor records were byte-identical to the uninterrupted run.

All 197 host tests passed, including synthetic area-file parsing, malformed grid rejection and a save round trip for a walker's target, random state and retreat timer. The Temple, Cat, Lair, Monkey, Spikes and Rat Race input recordings still reach their previously verified exits, with 26,526, 35,886, 38,093, 44,801, 34,836 and 26,833 matching states respectively. Their save asset identities are unchanged.

## Reproduction

Use the normal FLINGY conversion, first-room start and original normal-finish clock described in the [arena entry receipt](../circus-arena/RESULT.md). Generate live controller input with `fixtures.aztec_n64_finish`. Stage the recording as `t1/temple.bin`, build `n5_circus_finish.z64` and run in Ares with SDL audio. Check the log with `campaign_log.py`, `compare_replay.py`, `check_residency.py`, `check_audio_counters.py`, `av_log.py --circus-finish` and `check_profile.py --completion 'ok normal Circus exit'`. For the alternate layout, use FLINGYX, `fixtures.aztec_n64_alternate`, `n5_circus_alternate.z64`, `av_log.py --circus-alternate` and completion marker `ok alternate Circus exit`. Host recordings and comparisons are under `build/ice/finish-proof.*`, `complete-host.*`, `alt-complete.*` and `alt-save.*` in the circus-friction worktree.
