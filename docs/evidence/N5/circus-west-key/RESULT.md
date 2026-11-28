# Aztec Circus west key and return gate

The normal FLINGY run crosses FANBOUNC and PADKEYHA, raises the lava cage, draws its guard off the bridge, picks up DUHKEY and returns through the arm swings and FLING. The original lock consumes that key and opens SWINGHAL.

## Guard and bridge

The original LAGLEN walker starts at zero health. The native trace shows its activation, the cage lifting it, and its pursuit across the bridge while its reported health remains zero. The port previously triggered its death on the first visible update, before the player reached the cage. The shared controller now tests health when an accepted strike actually delivers damage. Deferred damage already has a separate delivery check.

The first correction let the guard rise with the cage, but its support probe stopped it near x = −40.72. A second probe checks one radius farther in the direction of travel when the first finds empty space. This allows walking over the joint between the platform and bridge while preserving the existing guard's braking at an unsupported edge. Max still needs his earned lava flag. In this run the guard cost a second hat and Max drew it into the gap from the east before jumping back to the western bridge and taking the key.

## Cartridge measurements

Ares v148 matched all 34,558 host states with zero position error. The cartridge checked zero key stock at entry, the original pickup in LAVA at tick 29,178, and zero stock after the lock accepted it. It presented 18,622 frames in 595.889560 emulated seconds, averaging 31.251 fps, and used 7,137,280 bytes of 8 MiB at peak. The launcher interval from tick 15,000 to 18,000 ran at 24.06 fps. Residency passed across 26 visited rooms. All four paired audiovisual windows passed. The 19,079,680 stereo frames had zero underruns, clipping or audited mismatches.

## Native route comparison

The native and portable routes visit the same fourteen consecutive rooms from FANBOUNC to SWINGHAL. Both reach Swing Hall with one hat and 70% health. The native run arrives at stage time 625.337 s with 14,000 points. The portable run arrives at 595.046 s with 11,000 points. The native lava fight awards 2,500 points which the portable checkpoint-and-lure route does not earn. Another 500-point difference predates the elevator.

The six existing full-stage controller recordings still reach their previously verified exits. All 26,526 Temple, 35,886 Cat, 38,093 Lair, 44,801 Monkey, 34,836 Spikes and 26,833 Rat Race states match the reference, with zero position error. The 192 host unit tests pass. The walker and strike changes use the existing assets and save layout.

## Reproduction

Use the normal first-room conversion and native clock from the [shaft receipt](../circus-shaft/RESULT.md). Generate the recording with `fixtures.aztec_n64_west_key` and stage it at `t1/temple.bin`. Build `n5_circus_west_key.z64` and check the emulator log with `av_log.py --circus-west-key` and profile completion string `ok normal Circus west key`. The private receipts are under `build/ice/westkey*` in the circus-friction worktree.
