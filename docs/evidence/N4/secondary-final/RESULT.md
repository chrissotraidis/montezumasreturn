# N4 secondary emulator checks

Status: **CHECKED; compatibility does not pass.** ares remains the primary
N4 proof. MacBook Air M2/macOS 27.2.1, universal RetroArch Metal 1.22.2
(`69a4f0ea`), arm64 libretro nightly ParaLLEl-N64 and Mupen64Plus-Next.
No ROM, screenshot, core binary or game-bearing log is committed. Private
`build/n64/secondary/final-manifest.json` retains log/core hashes and image lists.

| Private run | Result |
| --- | --- |
| `n4-final-parallel` | Prior null-menu configuration reports a menu initialization error and stalls; terminated this owned process, no image. |
| `n4-parallel-ozone` | Ozone lets the ROM boot, but the prior option gives only 4 MiB; CPU exception followed by a Metal texture-size assertion, exit 134. Invalid configuration for the required Expansion Pak, not a compatibility pass. |
| `n4-parallel-8mb` | Residency proof ROM, 8 MiB confirmed in core and ROM telemetry. Ari64 reaches texture-upload CPU exceptions and frontend segmentation fault, exit 139; no screenshot. Historical source, not final-engine proof. |
| `n4-final-parallel-cached` | Final engine `3e40560` draw-proof ROM, 8 MiB confirmed, cached interpreter/ParaLLEl RSP/RDP/Vulkan. Reaches texture-upload CPU exceptions and aborts, exit 134; no screenshot. |
| `n4-mupen-ozone` | Final-engine ordinary Temple ROM, 8 MiB reported, cached interpreter/ParaLLEl RSP/RDP/Vulkan. No retained frame in about 155 seconds; owned process terminated, exit 143. Boot/render/gameplay are not established. |

The ParaLLEl logs include invalid-memory CPU exceptions while uploading
textures. MoltenVK also warns that Metal cannot disable primitive restart;
one backend assertion requests a 19,200-pixel texture exceeding the 16,384
limit. These observations do not establish the root cause or prove that the
ROM works on those cores. No image comparison or complete run is claimed.
After the failed configuration/CPU attempts, further investigation needs a
different backend or focused emulator reproducer rather than repeating them.

The runner now isolates save, state, system and screenshot directories,
disables history and audio/microphone capture, uses a supported menu driver,
and enforces a bounded process timeout. Current ParaLLEl requires
`parallel-n64-disable_expmem = "enabled"` for 8 MiB despite the historical key
name. This matches the [official core option definition](https://github.com/libretro/parallel-n64/blob/master/libretro/libretro_core_options.h)
and [Libretro documentation](https://docs.libretro.com/library/parallel_n64/).
The runtime's reported memory size, not the option's name, is decisive.

Reproduce with a fresh isolated directory and final locally built ROM:

```sh
MR64_RA_CPU=cached_interpreter MR64_RA_TIMEOUT=120 \
  bash scripts/n64/run_retroarch.sh build/n64/rom/n4_depth_temple.z64 \
  parallel_n64 180 build/n64/secondary/<fresh-label>
```

## simple64 availability

**NOT RUN — no runnable official macOS build established.** The former
[official repository](https://github.com/simple64/simple64) and
[release page](https://github.com/simple64/simple64/releases) return 404 in
this session's web/API checks. The indexed former README says development
stopped and lists Windows/Linux distribution. A
[preserved fork README](https://github.com/simple64-vault/simple64)
says macOS has no release/requires a maintainer; that fork's ownership is
not established as the original official project, and its releases are empty.
No unverified substitute was installed or counted as a simple64 test.
This explicit availability result satisfies checking availability, not boot,
render or gameplay compatibility. Physical N64 and other platforms remain
outside this N0–N4 run.
