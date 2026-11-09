# Montezuma's Return! for Apple Silicon

The U.S. English Windows retail software build, **V1.29W**, now runs
and plays natively on Apple Silicon. The original Temple has been played
from the campaign menu through the earned Cat Caves unlock. See
[current status](docs/STATUS.md) for the remaining campaign coverage.
The original game files are supplied locally.

The port recompiles the original executable ahead of time. The native host
handles Win32 services, DirectDraw presentation and input. The build turns
off the toolkit's runtime translation fallback; missing original code is a
visible failure. [The reference workflow](docs/GAME_BEHAVIOR.md) is separate
and exists to compare the port against the original.

On an Apple Silicon Mac with Xcode, Python 3.11+, CMake, Ninja, Rust, Bison 3,
7-Zip, and Ghidra 11.1.2 with a JDK 17:

1. Place the matching retail ISO at `ref/Montezuma's Return! (USA).iso`.
2. Run `scripts/doctor.sh`. Set `GHIDRA_HOME` if the Ghidra installation is
   outside `local/audit-tools/ghidra_11.1.2_PUBLIC`.
3. Run `scripts/build_native.sh`. Use `--regenerate` after changing the
   private code map. The first build fetches the locked toolkit and creates
   the AOT translation locally.
4. Run `scripts/run_native.py`. The launcher mounts the verified original
   disc read-only. The native app is in `build/native/MontezumaReturn.app`.
   At the map, select the gold Temple icon, then **Level Start**. Use the
   arrow keys to move and turn, Z and X to strafe, Left Control to jump,
   Space to kick, Left Shift to punch, and Escape for the pause menu.

For offscreen capture use `scripts/run_native.py --binary
build/native/recomp/recomp_headless`. Set `RECOMP_FRAMES`,
`RECOMP_MAX_FRAMES`, and `RECOMP_MAX_SECONDS` to control the run.


Run `scripts/verify_temple.py build/native/temple-check` to reproduce movement,
jump, restart, live game timing and shutdown. The
[coverage report](docs/TEST_MATRIX.md) distinguishes live gameplay, independent
level starts, and tests of the original save and completion code.
