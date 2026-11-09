# Original intro movie through the native import adapter

Result: **PASS for the Smacker adapter test**. The ARM64 test dispatches
all frame operations through the Win32 file-handle and Smacker import ABI
used by the original game. This test does not execute the translated
game's menu or prove a full playthrough.

- Machine: Apple Silicon ARM64, macOS 27.2 (26B123).
- Base checkout: `9612982`, toolkit
  `05392effc17c354a7315fd0102d2a304925be80d`, with
  [the Smacker adapter patch](../../../../port/smacker.patch).
- ISO SHA-256: `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
- `VIDEO/utopia1.smk` SHA-256:
  `23d08cda0d01f7e05f5183ccd3cead02beb55a40660ed61a5ed27fffbae5f7e0`.
- Native decoder: the toolkit's pinned LGPL FFmpeg 7.1.1. The reference
  frame dump used the local FFmpeg CLI 8.1.2.

The adapter decoded 159 of 159 frames at 320×200. A comparison over the
entire movie, hashing each frame's indexed pixels and RGB palette in guest
order, produced `97f9e39b81c41d6f` (FNV-1a) from both the import shim and
the independent CLI dump. The test observed the host PCM stream and
176,400 bytes queued, verified that the blit respected pitch padding, and
checked that the caller's Win32 handle position remained unchanged. The
toolkit DirectX suite also passed 141,435 checks with zero failures.

The test build uses the same `port/game.toml` but omits translated game code:

```sh
export PATH="/opt/homebrew/opt/bison/bin:$PATH"
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
local/tools/recomp-venv/bin/python - <<'PY'
from pathlib import Path
import sys

root = Path.cwd()
sys.path.insert(0, str(root / "local/tools/recomp-toolkit/tools"))
import build

out = root / "build/audit-smacker"
preset = "macos-stub"
opts = build.game_defines(root / "port", out)
build.configure(preset, opts + [
    "-DRECOMP_VIDEO=ON", "-DRECOMP_PCODE_LIB=", "-DRECOMP_PCODE_BRIDGE=",
], build_dir=out / "host")
build.build(preset, ["dx_tests"], 6, build_dir=out / "host")
PY
RECOMP_TEST_SMACKER="$PWD/local/retail-us/VIDEO/utopia1.smk" \
  build/audit-smacker/stub/recomp/dx_tests
```

Private logs: `build/audit-smacker/{media-test,regression}.log`. The
observed game mode is indexed 8-bit. Dirty regions are reported as a
single whole-frame rectangle, and this adapter selects one requested
audio track. Other codec options and the remaining retail movies are
unverified by this test.
