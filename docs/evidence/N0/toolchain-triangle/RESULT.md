# N0: toolchain and ares harness

**PASS.** A Tiny3D test ROM built from a clean tree draws a triangle in
ares, and the harness captures the frame and log without anyone touching
the emulator.

Base `4b54b25` plus this change. Apple M3 Max, macOS 26.6.2.

| Tool | Version |
| --- | --- |
| MIPS toolchain | GCC 16.2.0, binutils 2.45, newlib 4.4.0.20231231, built by libdragon's `build-toolchain.sh` into `local/n64/sdk` |
| libdragon | preview `39d0d6096` |
| Tiny3D | `49c2537` |
| ares | v148 (Homebrew cask), paraLLEl-RDP on Vulkan |

Commands:

```sh
scripts/n64/doctor.sh
scripts/n64/build.sh clean && scripts/n64/check.sh n0n1-clean
```

Result: `MR64 BEGIN n0_triangle ram=8` (the Expansion Pak is present),
`MR64 DONE ok frames=31`, and `frame-30.png` shows the shaded triangle on
the clear colour. Run files: `build/n64/runs/n0n1-clean/n0_triangle/`.

Findings:

- ares has no headless mode, screenshot flag or input scripting. With
  `General/HomebrewMode` it prints ISViewer output, so the ROM reports lines
  and hex framebuffer dumps that `run_ares.py` turns into PNGs.
- Through a pipe, ares held its last lines (including `MR64 DONE`) until it
  exited. Running it on a pseudo-terminal fixed that; a run takes 2–4 s.
- The kernel.org GNU mirror stalled; the GCC, GMP, MPC and MPFR tarballs came
  from ftpmirror.gnu.org into the build directory first.
- Delta and other iPad emulators were not checked.
