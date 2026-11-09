# U.S. retail executable audit

The pinned disc contains two V1.29 game binaries. This port selects
`DATA/wmonte.exe`, the DirectDraw software renderer, with SHA-256
`14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b`.
`DATA/gwmonte.exe` has the same embedded version marker, a different image
and the separate `glide2x.dll` dependency. `wmenu.exe` and `mwsetup.exe` are
Windows launcher/setup programs. `revenge.exe` is a separate DOS LE
executable; the disc's `Dos4gw.exe` is a runtime, not evidence of a DOS build
of the 3D game.

`wmonte.exe` is i386 PE32 with image base `0x00400000`, entry
`0x004c892a`, image end `0x00840000` and no COFF symbols. The Watcom-style
layout has **zero VirtualSize in every section**. The mapped size for these
sections comes from SizeOfRawData; the uninitialized region has that
field populated with a size but no raw file offset. Treat it as zero-filled.
LLVM objdump rejects the original import RVA if used directly. The audit
reads the unchanged executable with the legacy section layout.

| Section | RVA | File offset | Mapped bytes | Purpose |
| --- | ---: | ---: | ---: | --- |
| BEGTEXT | 0x010000 | 0x000400 | 791,552 | Executable code, thunks, embedded tables |
| DGROUP | 0x0e0000 | 0x0c1800 | 104,448 | Initialized globals and strings |
| .bss | 0x100000 | — | 3,161,088 | Zero-initialized state |
| .idata | 0x410000 | 0x0db000 | 6,144 | Imports |
| .reloc | 0x420000 | 0x0dc800 | 50,176 | Base relocations |
| .rsrc | 0x430000 | 0x0e8c00 | 5,632 | Windows resources |

The base relocation directory has 24,048 HIGHLOW and 104 ABSOLUTE
entries. The PE imports 213 slots across 12 descriptors (including
case-variant USER32 and KERNEL32 descriptors), with DirectDraw for video,
DirectInput for input, Miles for sound and Smacker for movies. x87 code and
Watcom register argument conventions occur in the recovered engine paths.
The address-only map supplies instruction boundaries and indirect flow
hints; the analysis is incomplete wherever the disassembler could not
prove a code span or transfer target.

## Startup, disc and frame path

The PE entry stores the Windows startup callback `0x004af858` at
`0x008039d4` and jumps to Watcom CRT startup `0x004cbd72`. The CRT
initializes process state and calls the callback indirectly at
`0x004cbe59`. The callback creates a window, reopens `errfile.txt`, and
checks the disc before entering game initialization at `0x00443ac4`.

- Disc scan: `0x004aaa00 → 0x004b1290`. The scan uses
  `GetLogicalDrives`, `GetDriveTypeA` (expects CD-ROM for `X:`),
  `GetFileAttributesA` (checks root `X:\.`), and
  `GetVolumeInformationA` (expects the case-normalized label `MONTEZUMA`).
  Failure leads to a retry/cancel dialog at `0x004b139c`. Success sets
  the movie directory `X:\VIDEO\` and data directory `X:\DATA\`
  at `0x00794c70` and `0x00794d70`. The archive-opening path
  `0x004723c4` uses the disc data directory when local search fails.
- Game init: `0x00443ac4` initializes engine services, opens `main.wpr`
  at `0x00471bd4`, and begins the menu flow. The DirectDraw setup function
  at `0x004b5898` uses the requested mode, cooperative level and surfaces.
- Frame dispatch: the event loop at `0x004af9b3` drains Windows messages
  and calls the game state dispatcher `0x004442a8` while the window is
  active. State 1 calls the level loader `0x004a9d08` through
  `0x004a9f70`; `0x004a9ac4` loads the level script and sets the starting
  position. State 3 calls the original gameplay tick `0x00443cbc`,
  incrementing frame counter `0x00714b58`. This calls the physics step
  `0x0045ae3c`, timed events `0x00466264`, and rendering `0x004451c0`.
  The menu loop `0x0048a0e0` is distinct and does not prove gameplay.
- Player and camera tracing: `0x00714ebc` holds a pointer to the original
  player object. The spatial origin starts at object offset `0x2f1`
  (three unaligned little-endian floats); `0x0045afe4` reads those values
  into the camera origin at `0x006fdc78` before applying the eye offset.
- FMV: `0x0048dc18` passes a Win32 file handle to `SmackOpen`;
  `0x0048e448` reads the original record's palette/frame fields and
  drives indexed frame copies, dirty rectangles and timing. These nine
  middleware imports are independent of the DirectDraw engine path.

## Campaign checkpoints and exits

The original game action handler at `0x0046b744` handles both room exit
and boss checkpoint actions. A room's bare `TYPE GAME` sets the exit
flag at `0x004efc04`. In live play, state 4 uses `0x004ac4f4` and
`0x004ac040` to record main-level completion, then `0x004a2cd8` selects
the next main level or `0x004a2b58` checks for a bonus round. The original
treasure counters at `0x00794ba8` (picked up) and `0x00794ab4` (total)
determine perfect completion.

`TYPE GAME` with `CONTENTS BOSS_SAVE` writes the checkpoint record at
`0x007928ae + 0x29 * campaign_index` and invokes the original profile
saver (`0x004a5958`). For Temple, the checkpoint is in `PLACE.RAT` and
the end trigger is in `SEEYA.RAT`. The original replay path uses a live
handle at `0x00714d1c`; it returns to attract mode before recording
campaign completion and skips the boss checkpoint write. The retail
Temple recording stops earlier in the level, near `WATERWAY`.

## Watcom instruction boundaries

The original nonlocal return `0x004c8875` restores ES, FS and GS and
uses three `VERR` checks before loading the selectors. The native
translator computes the flag against its modeled Win32 descriptors.
It also records a host continuation at Watcom setjmp call sites, so
the original restored guest state resumes in the correct host frame.
The Watcom sorting helper `0x004c64c4` uses an actual level-zero
`ENTER 0x148, 0` at `0x004c64cc` after saving its registers; the
translator now builds that stack frame ahead of time. Both instruction
changes passed ARM64-vs-Unicorn differential tests. See
[the Watcom instruction evidence](evidence/native-aot/watcom-instructions/RESULT.md).

## Reproduce

Run from the checkout after extracting the pinned disc:

```sh
mkdir -p local/audit-ghidra
python3 scripts/audit_binary.py local/retail-us/DATA/*.exe local/retail-us/DATA/*.dll \
  > local/audit-ghidra/audit.json
scripts/analyze_wmonte.sh local/retail-us/DATA/wmonte.exe local/audit-ghidra/wmonte-audit
```

The wrapper verifies the executable hash, uses Ghidra 11.1.2 by default,
and installs its verified archive into `local/audit-tools` when absent.
If required, supply `GHIDRA_JAVA_HOME` (ARM64 JDK 17) or `GHIDRA_HOME`.
The pinned Ghidra run mapped 2,166 functions, 174,545 instructions and
29 computed jump tables. Separate runs produced byte-identical translator
inputs. Ghidra 12.1.3 on JDK 21 mapped 2,236 functions but recovered no
jump tables with this input and default analysis; the tested default
remains 11.1.2. Both warn about truncating .bss in analysis. The native
loader and the PE report use the actual zero-filled mapped size.

Use the existing Ghidra project for focused decompilation (outputs are
private; pass additional virtual addresses as needed):

```sh
"$GHIDRA_HOME/support/analyzeHeadless" local/audit-ghidra/wmonte-audit.project \
  Montezuma -process wmonte.exe -noanalysis -readOnly -scriptPath scripts/ghidra \
  -postScript InspectMontezuma.java "$PWD/local/audit-ghidra/startup-focus.txt" \
  4c892a 4cbd72 4af858 4aaa00 4b1290 443ac4 4442a8
```
