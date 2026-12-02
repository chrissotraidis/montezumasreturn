# Rat Race normal entrance and lift

The native Rat Race route begins in WELCOME and visits F, FLEFT, DROPS,
TOVAT and VATOR. In the portable route Max jumps past the opening guards,
takes off from the third ramp while it is still underfoot, and waits for
the three moving leaves to line up. The first weight holds the floor
switch and lowers the cage. The reference continues through the two-weight
puzzle into TOPVAT. [Native route](../../M7/live-rat-race/RESULT.md)

Convert `christ CHRIST.LEV` with scene lighting. Drive the host with
`n64/tools/sim_feedback.py fixtures.rat_n64_lift_entry`, `MR64_START_FIRST=1`
and `MR64_LEVEL_NAME=christ`. Use the native normal Rat Race campaign CSV
for the input tick intervals. Stage the applied recording as `t1/temple.bin`
beside the converted level and build `n5_level_prefix_av.z64`.

The private run at `build/rat-first-lift` matched all 3,625 states, from
WELCOME through the first lowered lift, in ares. Max arrived with three
lives, 70% health and zero points. The cartridge rendered 1,819 frames in
60.216 seconds (30.21 fps), peaked at 4,892,672 bytes and submitted
1,934,336 audio frames with zero underruns, clips or audited sample
mismatches. The shorter opening in `build/rat-north-fork` reached DROPS
with 2,115 matching states.

## Second weight, ascent and placement key

The cage stayed at the bottom after both weights cleared it. The original
switch sends +1 on entry and -1 on exit; the prior converter emitted +1
for both. Counter additions now carry their signed authored delta. The
legacy +1 encoding is preserved. The complete source corpus also contains
-2, +2 and +5. The portable controller first moves the second weight south
to the angled wall, rolls it onto the lift, clears the first weight, boards
and pushes the second out. This fires the zero-counter action and sends
the lift upward. The native route also uses this zero-counter return.

With `fixtures.rat_n64_complete` the host reached TOPVAT, climbed the
WASHER platforms, rode the SWEEP rope, crossed its beams and collected
ATEKEY in PURDIE. In `build/rat-key`, the N64 ROM matched all 8,254 states
through the key, finishing this prefix with 2,000 points, three lives
and 20% health. It completed 4,260 frames in 146.251 seconds (29.13 fps),
peaked at 5,191,680 bytes and submitted 4,687,872 audio frames with no
clips or underruns. Conversion of Temple produced byte-identical event
and save-identity files. The native guard reference in
`build/rat-native-guards` entered PURDIE with 54% health and returned to
the high DROPS ledge. On this portable run Max lost a life leaving PURDIE.

## Ring, rocking plank and flower key

The placement key survives the authored regeneration on the west DROPS ledge. The controller returns through FLEFT, installs the key at SPIRAL, crosses the timed SPINDY ramps and collects the CIRCK ring. After installing the ring in LOCRICK, it waits to land and follows the north lip of the shaft to the rocking plank. From the rising west end it jumps to the flower key and rides the return lift.

The cartridge replay in `build/rat-conch` matched all 15,269 host states. At 280.801 seconds Max was riding the KEY1 lift with 10,400 points, 13 treasures, 40% health and two hats. In ares it rendered 8,778 frames in 280.802 seconds and peaked at 5,654,528 bytes. There were zero audio underruns, clipped samples or audited mismatches.

The next cartridge replay in `build/rat-island` carried the key back through SHOOT, the MRBUMP platforms and SPIRAL, installed it, crossed the FLOWER petals and mounted the normal boss island. The entrance through RBOSS matches 25,103 consecutive host states at zero position error. It ended with 11,800 points, 13 treasures, checkpoint set, two hats and 40% health. The cartridge completed 15,291 frames in 497.278 seconds, peaked at 6,100,992 bytes and submitted 15,923,712 audio frames without underruns or clipping. The host simulator now reports the player's actual attack phase.

In the native reference, all 1,898 sampled Boss Rat centers in the RBOSS room lie between y=6.626 and 6.818. The portable boss can walk off the island and settle below y=4.95, out of reach of Max's kicks from the upper edge. A private experiment limiting walker support depth to one radius kept the rat at island height, but Max lost the fight. That change remains experimental. The normal boss award, hatch and exit are still open.

## Normal boss and hatch exit, 28 November 2026

The normal-entry controller now follows the boss onto the arena floor, attacks from the west and remounts the island after the kill. The hatch opens and Max falls through RATEND. The fixture waits for completed level state 4. The native recording fought on the island, so the portable boss walker's ledge behavior remains an open fidelity issue.

Build the normal controller trace with `fixtures.rat_n64_complete` and the CHRIST combat simulator, using the native campaign timing input. Put the resulting recording in the level filesystem as `t1/temple.bin` for target `n5_rat_complete.z64`. Run it in ares and compare the emitted trajectory with the host trace using `campaign_log.py` and `compare_replay.py`. Check the log with `av_log.py --rat-exit` and `check_profile.py --completion "ok normal Rat Race boss and exit"`. The separate interactive target `n5_level_play.z64` uses the same level files without the recording.

In ares v148 all 26,833 records agreed with zero position error. Max traversed 47 room changes across 32 rooms, entered RBOSS at 11,800 points, earned the 5,000-point boss award and finished at 16,800 points with 13 treasures, two hats and 60% health after one regeneration. Stage time was 521.574829 s. The cartridge completed 16,306 frames in 547.435650 emulated seconds, or 29.786149 fps. Frame rate misses the 30 fps requirement. Peak memory was 6,187,008 bytes. Residency passed. All 17,528,832 stereo frames passed the audio counters with zero underruns, clipping or audited mismatches. Paired framebuffer/audio windows passed at opening, placement key, boss hit and boss award.

Private results and playable cartridge are in `build/rat-finish/` in the evidence worktree. The little-endian interactive Rat-Race.n64 has SHA-256 `54ff8bddb191f1819563699a3178143d90129fbb22d2f7a9e0d44b6933b32e8e`. Assembled campaign transitions and physical play remain unverified.

Stock Gopher64 v1.2.2 cold-booted the interactive .n64 into WELCOME. Start opened the pause panel and resumed play, with the room, approaching rats and running stage clock visible. The three window captures are in the private gopher subdirectory.

### Normal Rat Race with retail landing damage

On the signed-material build, Max kept the flower key after dying in the fork and regenerating at the earned SPINDY checkpoint. Ordinary controls took him back up the timed spiral, through the south fork and flower room, past Boss Rat and into RATEND. Two fixed-clock runs from WELCOME matched all 35,417 inputs and all 35,418 host states. Max finished with 17,300 points, thirteen treasures, one hat, two deaths and 0.70 health. The input SHA-256 is `db3a798999ac34f825db9f4d67aadd1977b920ce3018938406f923f9eef298df`.

To regenerate, use `fixtures.rat_n64_landings` with the ordinary CHRIST feedback simulator, GP02 assets, named entities from the fixture and a fixed 0.016-second clock. The updated cartridge diagnostic can select Stage Map after perfect Temple and Dragonfly clears to exercise all nine regular levels in one run.
