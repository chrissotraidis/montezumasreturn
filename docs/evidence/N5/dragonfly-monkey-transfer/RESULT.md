# Dragonfly exit to playable Monkey Madness

The assembled cartridge now accepts Dragonfly's earned WATEND result, displays the fifth map location and opens Monkey Madness in INAPE. New stage entry resets the score and gives Max three hats. The first controller sample is preserved when the loader changes scenes.

A full normal-entry Dragonfly host recording supplied the Controller Pak note after input 43,000. The instrumented 8 MiB cartridge restored the note, played the remaining 3,729 ordinary fixed-step inputs and matched every sampled host state. Results showed 32,500 points and one hat. The test selected the new map location, moved, paused, saved in Monkey and restored the new position. Extraction from the flushed Pak confirmed that the original 13,832-byte Dragonfly note was byte identical and that Monkey occupied its own 12,169-byte note. This is a late-save transfer. The uninterrupted three-stage test from New Game is recorded separately.

Repeated bumper sounds now originate at the contact position. Stage audio keeps 3 dB of mixing headroom for simultaneous voices. The transfer run in the private fifth-sparse-final directory submitted 2,825,216 stereo frames, with a peak of 31,998, zero clipped samples and zero underruns. All 153,600 audited cache samples matched.

The RDP recorder exhausted memory in a separate full-stage replay. The renderer now retains four per-vertex lighting contributions and recalculates the other active contributions in their original order. WATER saves 133,536 bytes of persistent cache. The host differential exercises all eight sources. The full-stage cartridge rerun tracks memory and pacing separately.

Two independent five-stage production builds from 90a115f reproduced both ROM byte orders. The N64-order SHA-256 is `6fe52c6370f01076946b7785e97c5b542eb69278fe5ba8c5a55ae36b10ed23fe`. The z64 SHA-256 is `d874a1576bf8e08818d9e94f84f215a0749142d83eb758bd4af335522bb5e6f2`. Both private DragonFS images contained byte-identical ending video and audio.

Reproduce the transfer with scripts/n64/lair_dragonfly_transfer.sh, using the staged campaign directory, the full normal Dragonfly recording, a fresh label, all and dragonfly. The script creates a disposable Pak and validates both notes after the emulator flushes. Physical input, sound and save compatibility remain pending.
