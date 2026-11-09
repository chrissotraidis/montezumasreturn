# Release selection

| Release | Input | Verified |
| --- | --- | --- |
| U.S. English Windows retail, software | Supplied ISO; DATA/wmonte.exe | PE32 x86, DirectDraw/DirectInput; log V1.29 and original menu V1.29W. Primary. |
| U.S. English Windows retail, Glide | Same ISO; DATA/gwmonte.exe | PE32 x86; present and fingerprinted. Runtime not tested. |
| DOS 3D edition | No 3D DOS executable identified on this ISO | NOT RUN. DOS4GW and revenge.exe are present, for the separately named Revenge program. |
| European English Windows, German, demo, later reissues | No local input | NOT RUN; no cross-region compatibility claim. |

The original software renderer and early DirectDraw interface are a useful
starting boundary for ARM64. Do not infer relative game completeness from
disc size, packaging labels or matching version text alone. Installer
DATA.TAG declares 1.00.000; the running game identifies the executable separately.
See [INPUTS](INPUTS.md) for exact fingerprints.
