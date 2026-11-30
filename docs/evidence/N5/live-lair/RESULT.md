# Full Lair from the earned Cat Caves map

The assembled cartridge completed Lair of the Lavalord from its normal ASTARTT entrance and continued through the results and map into Dragonfly Dungeon. The run starts at the Temple cover and cold-loads a private Cat Caves note. Its first 799 ordinary controller inputs earn the remaining Cat battle and ENDIT exit. The map starts Lair with three hats, zero points, zero treasures and a fresh stage clock.

The cartridge then consumed 47,863 ordinary 16 ms controller inputs without a Lair save, restore, reset or skipped room. Every input matched the independently generated host row for room, position, yaw, stage time, health, points, hats and treasure. The stage clock ended at 765.573303 seconds. Max defeated Lavalord, reached UNDONE with 20,700 stage points, 20 of 129 treasures and three hats, and earned 36,200 points after the results bonuses. The map selected Dragonfly and the next cartridge scene accepted movement in WENTER. The audited Cat Pak copy stayed byte-identical after writeback.

Nine completed framebuffer captures show the Cat results, the two map selections, the two stage entrances, three points in Lair and the Lair results. The Lair captures show the fountain room, the coin corridor and Lavalord in the boss arena. The cartridge submitted 31,187,968 stereo frames with zero clipping, underruns or mismatches in 122,880 audited samples. This instrumented run logs every Lair input and includes menu time. Use the separate pacing profiles for a frame-rate measurement.

The native normal campaign also reaches UNDONE, with 21,200 stage points and three hats in the saved reference. The two routes use different controller inputs. [Native campaign chain](../../M7/campaign-chain/RESULT.md)

Run `scripts/n64/live_lair.sh CAMPAIGN_DIRECTORY EARNED_CAT_FIXTURE LABEL` in a private checkout with the local SDK. The Cat fixture supplies `cat-earned.pak` and `cat-tail.bin`. Use optional `prepare` and `run` arguments to split host simulation and cartridge testing. The original evidence is in the continuous-lair worktree under `build/n64/campaign/contiguous-01/run.ZY8EHl`. Playback on a physical N64 remains pending.

### Camera pitch in the entrance shaft

With neutral input, the original Mac game keeps Max looking straight down until update 88 at a 16 ms step. The N64 simulation starts leveling the view on update one when Max brushes the wall and ceiling. In the first assembled ares image, eight horizontal samples across the left side placed the wall-to-floor boundary a median of 8.875 cartridge pixels away from the native reference after viewport scaling.

A host trial that waits for an upward-facing contact before leveling reproduced update 88 and reduced the mean absolute pitch error across the first 160 updates from 0.874 to 0.001 radians. The normal-entry Lair controller then stalled at the BEGIN2 guard. The trial remains experimental. The published cartridge still uses the previous camera behavior.

The guard timeout was a navigation failure. Max backed off the west ledge to Y −6.03 while BEGIN2 stayed at Y 4.27. Their horizontal separation was only 1.52 units. The opening controller now faces the approaching guard from the shaft entrance, where it has room to back up. It cleared normal Lair on the published physics in 49,242 inputs with 22,700 points and full health. The upward-contact camera experiment also cleared Lair with this approach in 49,256 inputs with 21,700 points and full health. A second run of the experimental route reproduced every input and gameplay row.
