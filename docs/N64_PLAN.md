# N64 port plan

Gopher64 and ares have cleared all nine bonuses with perfect collections from their ordinary entrances. Bonus 8 finished with 48/48, 30,000 points, one hat and 1.770 seconds left. [Perfect bonus results](evidence/N5/bonus-stages/RESULT.md#perfect-collections-in-all-nine-bonuses)

Execution loop and accepted scope/decisions: [N64_GOAL_LOOP.md](N64_GOAL_LOOP.md).
Current implementation/proofs: [STATUS](STATUS.md) and [resume plan](N64_RESUME.md).

Goal: a locally built `.z64` ROM of Montezuma's Return! from the player's
own disc, fitting in a 64 MB cartridge and playing in N64 emulators. Utopia
announced an N64 version in 1998 and cancelled it; this is a new take on that idea. PadMint remains a separately authorized
later phase. The goal loop records the accepted decisions; the original
estimates below are planning allocations, not a built full-game cartridge.

## Approach

Write a new N64 engine that plays the original levels; do not shrink the
current port. The Apple port translates the Windows executable into about
26 MB of native code, and the game's address space spans about 8.4 MB before
it allocates anything. The N64 has 4 MB of RAM (8 MB with the Expansion Pak)
and a 93.75 MHz CPU, and the original draws everything in software on a PC
CPU. A MIPS build of the translation would exceed every one of those limits.

- **Engine:** new C code on [libdragon](https://libdragon.dev/) with
  [Tiny3D](https://github.com/HailToDodongo/tiny3d) for 3D, lighting and
  skinned animation. Nintendo's libultra is out: it is the library behind the
  Portal 64 takedown.
- **Build model:** the same as Portal 64, which converts the player's own game
  files into a ROM at build time. The repository holds only new engine code and
  conversion tools; every ROM is built locally from the player's disc and never
  distributed.
- **Reference:** the current Mac and iPad port. It can record Max's position,
  physics and trigger events, and the N64 engine is checked against those
  traces.

## Emulators

libdragon recommends ares and warns that HLE emulators built around
Nintendo's commercial microcode may fail; Tiny3D uses its own RSP microcode,
which needs low-level RSP emulation.

| Emulator | Expectation |
|---|---|
| ares | Primary target |
| simple64 | Likely (ParaLLEl plugins) |
| RetroArch with ParaLLEl-N64 | Verified standalone Temple compatibility build with Angrylion and CXD4 on Apple Silicon |
| RetroArch with Mupen64Plus-Next | Apple Silicon test stops before the first frame. [Startup diagnostics](evidence/N64_DEMO/cartridge/RESULT.md#mupen64plus-next-startup-on-apple-silicon) |
| Project64, Mupen64Plus with GLideN64 HLE | Unreliable without an accurate RSP plugin |
| Delta, Provenance (iPhone and iPad) | Untested; check early |

The release names the supported emulators and ships tested settings.

## Size budget (64 MB cartridge)

The disc's 19 level archives decode to 143 MB: 48 MB of 3dfx Glide textures
the software renderer does not use, 37 MB of sound, 29 MB of software
textures, 10 MB of animation, 9 MB of text geometry, and about 10 MB of
music and other files. The movies take another 150 MB.

| Content | Estimate | Notes |
|---|---|---|
| Geometry, collision, scripts | ~4 MB | Binary instead of text |
| Textures | ~8–10 MB | The 4 KB texture cache limits each to about 64×64 at 4 bits or 32×64 at 8 bits |
| Animation | ~4 MB | |
| Sound effects | ≤16 MB | 22 kHz, 4-bit VADPCM without optional Huffman packing; whole-disc PCM 14.15 MB; 21 November audio-pacing decision |
| Music | ≤20 MB | 32 kbps mono ULC, pre-rendered from XMIDI; decision 15 |
| Engine | ~1 MB | |
| Movies (optional) | ~2–7 MB | Low-resolution key cutscenes; deferred to N5 |
| **Total** | **~50–62 MB** | 64 MB hard cap |

RAM is the real limit: load the current room and its portal neighbours only.
The texture cache limit, compressed audio, and libdragon video playback are
recorded from background knowledge and still need checking.

## Repository layout

- `n64/engine/`: the libdragon and Tiny3D engine.
- `n64/tools/`: the converter. It reuses the existing WPR, LEV, POR, VRX,
  TXL, palette, WAVE and XMIDI decoders, writes N64 assets, and assembles the
  ROM.
- `docs/N64_PLAN.md`: this plan.

## Milestones

1. Walk a Temple room in ares at 30 fps with original geometry, textures,
   camera and collision; measure frame time and memory.
2. Max moves and jumps like the current port, checked against its traces.
3. All of Temple: objects, enemies, triggers, sound and music.
4. All nine levels, bonus rounds, and Controller Pak saves.
5. A PadMint recipe. Adding a game to PadMint needs Chris's explicit go-ahead.

Temple KIP curves and RAT/OAT behavior now run; the evidence distinguishes
native-measured behavior from the remaining AI/contact approximations. Other
levels, menus, progression and movies belong to N5 and need a new go-ahead.

## Decisions and later questions

- ares is primary; simple64 and RetroArch are checked with failures or
  unavailability recorded. Delta, Project64 and hardware come later.
- Expansion Pak required; current/direct-neighbour payload residency.
- Movies deferred to N5; the accepted music/effects budget takes priority.
- Real hardware/flashcart support remains future work.

## Sources

- libdragon: https://libdragon.dev/
- Tiny3D: https://github.com/HailToDodongo/tiny3d
- Portal 64: https://github.com/notOrrytrout/portal64 and
  https://arstechnica.com/gaming/2024/01/valve-request-takes-down-portal-64-due-to-concerns-over-nintendo-involvement/
- Portal 64 library notes: https://github.com/mwpenny/portal64-still-alive/blob/master/documentation/n64_library_usage.md
- ParaLLEl-N64 RSP handling: https://github.com/libretro/parallel-n64/blob/master/libretro/libretro.c
- simple64 FAQ: https://github.com/simple64/simple64/wiki/simple64-FAQ/d9943344c83d1a558aa5b027d9550c9cbff2c24c
- Mupen64Plus HLE note: https://github.com/mupen64plus/mupen64plus-core/issues/738
- Cancelled N64 version: https://en.wikipedia.org/wiki/List_of_cancelled_Nintendo_64_games and
  https://www.unseen64.net/2008/04/03/montezumas-return-64-cancelled/
