# Dragonfly exit to playable Monkey Madness

The assembled cartridge now accepts Dragonfly's earned WATEND result, displays the fifth map location and opens Monkey Madness in INAPE. New stage entry resets the score and gives Max three hats. The first controller sample is preserved when the loader changes scenes.

A full normal-entry Dragonfly host recording supplied the Controller Pak note after input 43,000. The instrumented 8 MiB cartridge restored the note, played the remaining 3,729 ordinary fixed-step inputs and matched every sampled host state. Results showed 32,500 points and one hat. The test selected the new map location, moved, paused, saved in Monkey and restored the new position. Extraction from the flushed Pak confirmed that the original 13,832-byte Dragonfly note was byte identical and that Monkey occupied its own 12,169-byte note. This is a late-save transfer. The uninterrupted three-stage test from New Game is recorded separately.

Repeated bumper sounds now originate at the contact position. Stage audio keeps 3 dB of mixing headroom for simultaneous voices. The transfer run in the private fifth-sparse-final directory submitted 2,825,216 stereo frames, with a peak of 31,998, zero clipped samples and zero underruns. All 153,600 audited cache samples matched.

The RDP recorder exhausted memory in a separate full-stage replay. The renderer now retains four per-vertex lighting contributions and recalculates the other active contributions in their original order. WATER saves 133,536 bytes of persistent cache. The host differential exercises all eight sources. The full-stage cartridge rerun tracks memory and pacing separately.

Two independent five-stage production builds from 90a115f reproduced both ROM byte orders. The N64-order SHA-256 is `6fe52c6370f01076946b7785e97c5b542eb69278fe5ba8c5a55ae36b10ed23fe`. The z64 SHA-256 is `d874a1576bf8e08818d9e94f84f215a0749142d83eb758bd4af335522bb5e6f2`. Both private DragonFS images contained byte-identical ending video and audio.

Reproduce the transfer with scripts/n64/lair_dragonfly_transfer.sh, using the staged campaign directory, the full normal Dragonfly recording, a fresh label, all and dragonfly. The script creates a disposable Pak and validates both notes after the emulator flushes. Physical input, sound and save compatibility remain pending.

The standalone Temple live-loop regression included the four-contribution cache. It completed 27,246 ordinary controller inputs through SEEYA, matched all 55 scheduled states, retained two hats, showed 12,700 stage points and 20,200 total points, then restarted through Play Again. Its 15,079,424 stereo frames had zero clipped samples and zero underruns. Two independent standalone production builds from 90a115f produced identical 5,292,032-byte images. The little-endian SHA-256 is `e3c9e20d129807835c5a4f9e164552e6c79bb17f203013ad8bf6bf2c6187dee9`. The big-endian SHA-256 is `69e92cce8f69efe8e28fa753fa46d8ed2f10d2a789d6079e80e3b56024d0ced4`. The live regression used a separate instrumented cartridge. Both production images accept ordinary port 1 input.

The complete 8 MiB ares rerun reached WATEND with all nine boss targets defeated, 32,500 points and one hat. All 46,730 states matched the host recording with zero position error. It presented 24,599 frames and finished within an observed 8,292,352-byte footprint. All four capture waits completed, and the asset residency checks passed. The mixer submitted 27,977,728 stereo frames, peaked at 16,951 and reported zero clipping, underruns or cache mismatches. Frame rate remains below the milestone threshold: 28.15 fps overall and 20.25 fps between inputs 44,000 and 45,000. The pacing check was the only failing profile gate. Private receipts are under `build/verify/memory`.

### Playing both historical Dragonfly saves on the current core

The portable simulator loaded two original Controller Pak notes from the cartridge transfer tests. The route fixtures used ordinary controller inputs from each saved position through the nine-target arena fight and the WATEND exit. Both finishes earned 32,500 points with 24 treasures and one hat.

| Original note | Current route | Save size across every state | Fresh-process resume |
| --- | --- | --- | --- |
| WENTER after Lair, generation 1, 13,608 bytes, CRC `edbc712f` | 49,708 inputs from 0.480000 seconds. Max finished with 10% health. | 11,893–14,292 bytes across 49,709 states | Saved underwater in PLUNGE at 384.166931 seconds. The 13,690-byte note (CRC `abb575a9`) reproduced all 30 recorded fields through the remaining 25,726 inputs. |
| BMIKES before landing, generation 43,001, 13,832 bytes, CRC `19ecbcc8` | 3,261 inputs from 727.008057 seconds. Max finished with 20% health. | 13,828–13,912 bytes across 3,262 states | Saved after the first score increase at 735.803223 seconds. The 13,860-byte note (CRC `690e3b5b`) reproduced all 30 fields through the remaining 2,711 inputs. |

The earlier 3,729-input boss recording lost the last hat on input 1,428 on the current core. The new fixture starts from the identical note, aims after landing and changes the fighting distance. The historical completion above applies to the earlier build.

To repeat either route with the staged WATER assets, use the host feedback runner with `MR64_START_FIRST=1`, `MR64_TREASURE_ENTITIES=1`, `MR64_LEVEL_NAME=water` and `MR64_SNAPSHOT_IMPORT` pointing to a private copy of the matching extracted note. Select `fixtures.dragonfly_earned_opening` or `fixtures.dragonfly_earned_arena`, a neutral recording, a 0.016-second step and `--max-ticks 85000 --require-clear WATEND`. Both routes stayed below the 14,336-byte note limit. These measurements cover the portable simulator. Phone and physical Controller Pak checks remain open.
