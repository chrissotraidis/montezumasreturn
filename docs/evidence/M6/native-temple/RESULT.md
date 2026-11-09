# Native Temple gameplay

Apple Silicon, macOS 27.2 (26B123), Xcode macOS SDK 26.5. Exact U.S.
V1.29W game inputs are listed in [INPUTS](../../../INPUTS.md).
Build: pinned toolkit, patched host, Ghidra map v3, no JIT/p-code fallback.

Normal macOS window flow: name entry → map → Temple → Level Start →
the original `maxint2.smk` → live Temple. The first windowed run
advanced gameplay and accepted movement and pause. Subsequent tests
verified full-frame presentation (including the original HUD), restart
and shutdown after correcting two missed indirect destructor entries.

```sh
scripts/build_native.sh --regenerate
scripts/verify_temple.py build/native/temple-check
```

The timed diagnostic uses the original direct-level command and FMV-off
configuration. It reads the original simulation after each state-3 tick.
The run observed 5,166 ticks, turning, 8.825 units of horizontal displacement,
a 1.048-unit jump after settling, and restart to the initial high spawn with
a reset tick counter. The original guest handled the close message and called
ExitProcess with its status 2; no unknown calls or runtime abort occurred.

Private evidence: `build/native/window-temple/run.log` (normal start),
`build/native/presenter-verify/game.png` (complete windowed framebuffer),
and `build/native/temple-control-verification-v3/` (input script, ticks,
frames, audio, call observations and log). No complete campaign run is
claimed by this test.
