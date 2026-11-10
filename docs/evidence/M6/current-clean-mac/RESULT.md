# Current native macOS rebuild and Temple check

A fresh checkout of `98c482b` rebuilt the original U.S. retail V1.29W game
on Apple Silicon, macOS 27.2 (26B123), and Xcode 26.6. It used the supplied
ISO, SHA-256 `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`,
and the locked toolkit. It extracted the same 154 files and regenerated
the Ghidra code map byte for byte. All 46 generated translation files
matched the mobile build inputs.

The first host configure was stopped during a slow SDL download. The
isolated build resumed with SDL 3.4.16 at the pinned commit and fresh
extractions of the verified Vulkan shader and SPIR-V archives. The same
FFmpeg archive hash was verified before CMake used it. Neither compiled
objects nor generated translation output were copied into the checkout.

The regular ARM64 macOS bundle passed `codesign --verify --strict`; its
executable UUID was `2a459f22-65e7-32b5-9595-d10650fe172a`. The headless
test executable UUID was `a8ae4390-50f8-34a7-ab9f-bc3a2709bf3e`. It ran
`scripts/verify_temple.py` from the clean checkout with its own read-only
disc mount and writable test profile. The original engine recorded 1,148
ticks, 1.041 radians of turning, 2.618 world units of movement, and a
0.711-unit jump. Restart returned to the original opening spawn. The
sampled clock advanced 4.491 game seconds in 4.491 wall seconds; the guest
processed the close message and called its original `ExitProcess(2)`.

`scripts/verify_native_profile.py` created and reopened a fresh original
profile through the game's menus. Its 2,434 bytes matched the archived
Mac run, which matched the Windows reference. The existing Mac app and
its player profile were left in place. No Simulator was opened.

Private build logs, traces, frames, and profile reports are under
`build/native/current-clean-check/`.
