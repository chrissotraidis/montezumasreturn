# Aztec Circus boss and exit

Both shipped layouts reach ENDIT with ordinary controller input on the host simulator. The normal cartridge reaches ENDIT after three hammer strikes. The alternate cartridge reaches ENDIT after four.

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

The alternate 8 MiB cartridge reproduced all 3,457 controller states with zero position error. All 2,006 submitted frames reached the presentation fence. Four completed-frame captures with paired audio cover the opening, first hammer, last hammer and exit. The route produced 2,060,288 stereo frames, zero underruns, zero clipped samples and zero mismatches among 30,720 audited samples. The full allocation footprint peaked at 4,159,488 bytes.

The fixed alternate recording covers 64.151634 stage seconds and 3,456 input steps. Its profile requires the 5,000-point completion marker and every player step, at least 1,925 presented frames (30 per stage second), and at least 63,511 timer samples (990 per stage second). The sampling rate must also fall between 990 and 1,010 samples per measured second with a maximum gap below 5 ms. The cartridge recorded 64,153 samples in 64.153380 measured seconds (999.994 samples/s), with a 1.131 ms maximum gap. Presentation averaged 31.268812 fps. The existing long-route profile thresholds apply to normal Circus.

## Save/restore and existing routes

The host reset and restored live saves at ticks 36,780, 37,400 and 39,200. Those points fall before the first hammer strike, between strikes and after the kill. Payload sizes were 13,318, 13,312 and 13,318 bytes. The resumed route reproduced all 39,639 original host states with zero position error through campaign completion.

In the alternate layout the host restored saves three ticks after the first, third and final damaging hits. Each payload occupied 2,538 bytes. All 3,457 compared player states matched with zero position error. The per-tick exported actor records were byte-identical to the uninterrupted run.

After integration with main at `7f69132`, all 199 host tests passed, including synthetic area-file parsing, malformed grid rejection and a save round trip for a walker's target, random state and retreat timer. The Temple, Cat, Lair, Monkey, Spikes and Rat Race input recordings still reach their previously verified exits, with 26,526, 35,886, 38,093, 44,801, 34,836 and 26,833 matching states respectively. Their save asset identities are unchanged.

## Current-main cartridge preparation

Both diagnostic cartridges activate the same retail HUD artwork and fonts as the interactive campaign. DragonFS extraction from the compiled cartridges matched all nine required art and font assets against the current campaign staging. The normal and alternate ROM SHA-256 values are `6f2a45ff2db231e278d2e0376a5ec5ef8bf6c140bbfe8aa348ebf0fb3239512c` and `03595e028b494a1e2dee1b9756528b499ad4be28d8909dc98187e7ce48a7639f`. Both host routes reproduced every state on this integration. The native alternate trace transitions to ENDIT state 4 at tick 2,868, with 5,000 points, three hats and 20% health.

The production converter enables spherical directional force falloff on the three WATER layouts. A separate host conversion enabled all four such fields in normal Circus. Running the same inputs first diverged at tick 2,459 and finished the recording in TURNCAN with 5,000 points. The two integration cartridges use the production level selection.

## Reproduction

Use the normal FLINGY conversion, first-room start and original normal-finish clock described in the [arena entry receipt](../circus-arena/RESULT.md). Generate live controller input with `fixtures.aztec_n64_finish`. Stage the campaign’s `t1/menu` assets and the recording as `t1/temple.bin`, build `n5_circus_finish.z64` and run in Ares with SDL audio. Check the log with `campaign_log.py`, `compare_replay.py`, `check_residency.py`, `check_audio_counters.py`, `av_log.py --circus-finish` and `check_profile.py --completion 'ok normal Circus exit'`. For the alternate layout, use FLINGYX, `fixtures.aztec_n64_alternate`, `n5_circus_alternate.z64`, `av_log.py --circus-alternate` and `check_profile.py --circus-alternate --completion 'ok alternate Circus exit'`. Host recordings and comparisons are under `build/ice/finish-proof.*`, `complete-host.*`, `alt-complete.*` and `alt-save.*` in the circus-friction worktree.

## Verified full cartridge runs

The normal retail HUD cartridge reached ENDIT with 18,500 points, 21 of 99 treasures and one hat. All 39,639 states matched the independently generated host route with zero position error. The 8 MiB ares run presented all 21,505 submitted frames at 31.096 fps. Its 15,000–18,000 input interval averaged 24.27 fps. The allocation footprint peaked at 7,636,992 bytes. Residency covered 33 rooms. Across 22,154,240 stereo frames the mixer reported zero clipped samples and underruns, and 30,720 audited samples matched. The four framebuffer/audio captures cover the opening, west key, hammer fight and exit. The walls and nearby hammer occupy much of the view in the two intermediate captures.

The rebuilt alternate reached ENDIT with 5,000 points and three hats. All 3,457 states matched. Its 2,006 frames averaged 31.269 fps and the footprint peaked at 4,159,488 bytes. All four audiovisual windows, residency and the 2,060,288-frame audio gate passed. The opening capture shows King George facing Max.

The normal and alternate SHA-256 values for these runs are `22095b43643d82d67359677c91f7357397f14889a84eebf728a0f67615cdff7b` and `68f071cf775f5030476d5b8dce28395859e045f98645fc871ce7bf329a145ad0`. The private outputs are in the circus-cartridge-check worktree under `build/verify/normal` and `build/verify/alternate`. These normal-entry runs used dedicated cartridge drivers. The assembled map transition and physical play remain open.
