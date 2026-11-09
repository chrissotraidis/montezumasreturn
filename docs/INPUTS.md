# Local inputs

The user supplied the U.S. English Windows retail image in `ref/`.
It is the only game input tested. No public download is needed.

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Montezuma's Return! (USA).iso | 255111168 | 9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af |
| DATA/wmonte.exe | 958976 | 14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b |
| DATA/gwmonte.exe | 860160 | fd0b7d495c10dc308f3292dab4d09ce90e207655b09fbd30b957f1efe186d1c4 |
| DATA/revenge.exe | 239051 | 7e50fd7e30c16e19df8fdd57c50b948bf743b18800f3df517735496c0b6c5811 |

`scripts/inventory_inputs.py --extract local/retail-us` verifies the disc,
produces file hashes and protects the extraction against accidental drift.
The game runs against a separate writable install, `local/play-us`. The
optical drive is backed by the original ISO mounted read-only by macOS.
