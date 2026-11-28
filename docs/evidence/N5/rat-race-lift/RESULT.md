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
