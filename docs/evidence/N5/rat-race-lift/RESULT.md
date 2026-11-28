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
