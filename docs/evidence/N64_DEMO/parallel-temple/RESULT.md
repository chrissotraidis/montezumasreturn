# Standalone Temple on ParaLLEl-N64

Build with `bash scripts/n64/demo.sh my-temple rdp-compat` using the existing private SDK and retail extraction. The default build remains the ares/Gopher64 review configuration. The local compatibility package is in `build/n64/review/temple-parallel-20261129/`. Its two cartridge byte orders are each 5,292,032 bytes. Two fresh builds from the integrated source reproduced these SHA-256 digests.

| Byte order | SHA-256 |
| --- | --- |
| .n64 | 8ef01a90d9b8fbff79316e4ef800acf57eb8824828d9ae650d661c64bee303fb |
| .z64 | 189fe80ad186d2e60a09af425e955e189879c8f364dd4083bcae6d1926546605 |

## Rendering and save checks

The earlier cartridge halted when reusing geometry buffers after the title. Replacing the RSP completion markers with sequence-numbered full RDP completions allowed ordinary play. A separate failure left horizontal bands across the textured scene, including in the simple triangle test. Clearing the 16-bit Z surface with an RDP fill removed the bands while preserving depth comparison, depth writes, antialiasing and perspective texturing.

The libretro frontend supplied ordinary port-one input to the production cartridge, opened the title, moved, paused, resumed and saved. A second process restored the newly written generation-one, 51-page Pak note through Load Game, with the same 12,816 bytes, CRC 6c7aac78 and stage clock 21.152092. The test used the cached interpreter, single-thread Angrylion, an 8 MiB guest and a port-one Memory Pak. Two RSP option requests on this core produced the same result in the pre-integration builds. The selected RSP implementation was not independently identified. The distributed integration build received its own fresh-process save/load check.

## Full Temple checks

The instrumented reference run matched all 26,526 states with zero position error through SEEYA. The guest completed 13,484 presented frames in 442.860403 emulated seconds, averaging 30.45 fps. Inputs 24,000–25,000 averaged 19.14 fps. Allocation footprint peaked at 7,686,144 bytes of 8 MiB. The guest RDP busy-time counter was unavailable on this core. The stereo mixer submitted 13,655,040 frames, peak 19,927, with zero underruns, clipping or checked cache mismatches.

Four retained framebuffer and PCM pairs cover opening, treasure, low health and checkpoint. The core truncates long ISViewer lines, so the test read the retained guest buffers from the libretro RDRAM interface after completion. All 960 framebuffer row prefixes, all 2,000 PCM record prefixes and all four frame numbers, ticks, audio offsets and rates matched the guest log. Each window contains 64,000 stereo frames at 31,995 Hz. The package contains the resulting PNGs and WAVs and two separate display captures from the shipped cartridge.

The fixed-clock live probe used 27,246 ordinary pad inputs, matched 55 sampled states, reached the results with eight treasures, two hats and 20,200 points, then restarted through Play Again. The initial live probe recorded one mixer underrun immediately after synchronously printing the results framebuffer. The diagnostic now retains the image until restart has been measured. The repeat preserved results frame 13,635 and all 55 state matches, then submitted 14,798,848 stereo frames with zero underruns, clipped samples or cache mismatches.

Physical controls, analog video, listening, real Pak power cycling and sustained 30 fps remain open.

## Stock RetroArch launch and cold restore

The private review now includes **Launch Temple in RetroArch.command**. It selects the Vulkan frontend display driver on the tested Apple M2, the core's Angrylion renderer and cached interpreter, the 8 MiB Expansion Pak and a port-one Memory Pak. It creates a separate writable retroarch-session directory beside the ROM. It locates an installed core in the project or the usual user core directories, with MR64_PARALLEL_CORE for other installations.

RetroArch 1.22.2 opened the exact big-endian production ROM. The screen showed textured NGCAVE and the gameplay HUD. Enter opened Pause and Q saved at 10.703919 seconds. Escape closed the first process. From a second launch, selecting Load Game at the title restored the same 12,816-byte note at 10.703919 with CRC f9780a98. The private kit includes actual window captures of the cave, save and restore. The separate exact little-endian cartridge also reached NGCAVE and saved through the libretro API. Metal frontend attempts reached the game-start log but did not produce a verified cave display during their observation windows.
