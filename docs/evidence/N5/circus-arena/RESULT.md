# Aztec Circus arena entry

The normal FLINGY route starts in FIVEJUMP, earns and spends the west key, solves the three-button puzzle and arrives in King George's room. Swing Hall's wall bumper gives Max the return speed to jump onto the central pad. In HELP the three buttons XOR their masks into BLOKCOUN. The sequence reaches seven, raises the blocks and resets the counter to zero after the authored delay. The port now executes the original XOR and SET messages.

The directional field above the blocks belongs to GONE2. Its lower end extends into HELP, an additional active room named by the original object. The conversion now copies a directional field into intersecting additional rooms with the same event enable state. Max catches the field below the portal, rises past Y = 30, walks through TOBOSS and SHORT and collects enough health to enter the arena at full strength. The route uses stick steering in the shaft. The separate axis-radial centering field remains outside this measurement.

## Cartridge measurements

Ares v148 matched all 36,753 host states with zero position error. The instrumented cartridge presented 20,022 frames in 641.270335 emulated seconds, averaging 31.222 fps. The launcher interval from ticks 15,000 to 18,000 ran at 24.37 fps. Peak RDRAM footprint was 7,243,776 bytes of 8 MiB. Residency passed across 32 rooms. All four paired video and audio captures passed. The audio path produced 20,547,072 stereo frames with zero underruns, clipping or audited mismatches. Physical N64 testing remains open.

## Native route and regressions

Both routes visit SWINGHAL, TOCHICK, HELP, GONE2, TOBOSS, SHORT and KGROOM in that order, with one hat and full health at KGROOM. The portable run takes 44.056 stage seconds from Swing Hall to KGROOM, versus 43.744 in the native run. The portable run enters KGROOM at tick 36,671, stage time 639.102 s, with 13,500 points. The native run enters at tick 38,545, time 669.081 s, with 16,000 points.

All 193 host tests pass. Newly converted assets and the shared host reach the previously verified exits in Temple (26,526 states), Cat (35,886), Lair (38,093), Monkey (44,801), Spikes (34,836) and Rat Race (26,833) with zero position error. These six stages retain their established save identities. The Circus campaign asset identity changes to 69ea342d because the saved gameplay includes new counter actions and field records.

## Boss and exit

Native Max operates the original hammer switches and kills King George. The native trace records three damaging passes, with health progressing from 10 to 7.4 to 2.2 and then below zero. Native reaches ENDIT at stage time 728.992 s. The final room and exit still require a portable replay. The exported hammer collision mesh uses the original DAMAGE material, but the current portable export gives that material zero contact damage. The walker also stops beyond its attack range. In the native trace King George keeps moving across the arena at that distance and can run into the hammer sweep. In a separate original-engine run of the shipped alternate boss layout, the king generally approaches Max when in land-controller state 0 and runs away in state 47. A private host experiment with separate approach and retreat states plus positive contact damage used both original switches, earned the 5,000-point kill and fell through ENDIT with 18,500 points. That experiment used provisional retreat timing and a private damage conversion. The cartridge result covers entry to KGROOM.

## Reproduction

Follow the [normal west-key run](../circus-west-key/RESULT.md) with the feedback module `fixtures.aztec_n64_arena`. Stage its controller recording as `t1/temple.bin` and build `n5_circus_arena.z64`. Check the emulator captures with `av_log.py --circus-arena` and the profile completion string `ok normal Circus arena entry`. Private replay and cartridge outputs live under `build/ice/normal-arena.*` and `build/ice/arena-cart` in the circus-friction worktree.
