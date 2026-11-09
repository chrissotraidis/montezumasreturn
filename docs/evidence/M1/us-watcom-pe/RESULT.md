# U.S. retail PE, call-path audit

Result: the original software-renderer PE and a reproducible analysis map
are usable for AOT translation. The static map by itself does not prove
coverage of all gameplay paths or indirect targets.

- Machine: Apple Silicon ARM64, macOS 27.2 (26B123).
- Base checkout: `9612982`; working tree adds the audit and exporter.
- ISO SHA-256: `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
- `DATA/wmonte.exe` SHA-256: `14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b`.
- Tools: Ghidra 11.1.2 PUBLIC / ARM64 OpenJDK 17.0.13; independent Python
  PE parser. Neither is linked into the game.

```sh
python3 scripts/audit_binary.py local/retail-us/DATA/*.exe local/retail-us/DATA/*.dll \
  > local/audit-ghidra/audit.json
scripts/analyze_wmonte.sh local/retail-us/DATA/wmonte.exe local/audit-ghidra/wmonte-final
```

The report reads all 213 imports without changing the original file; LLVM
objdump fails to map the import RVA because every section has VirtualSize
zero. Ghidra exported 2,166 function entries, 174,545 mapped instructions
and 29 computed jump tables. The five translator map inputs from the
original export and the clean second project compare byte for byte.
Private evidence: `local/audit-ghidra/wmonte-final.project/headless.log`,
`local/audit-ghidra/{startup,paths,check,scene-flow}.txt`. Address map
and exact disc/Win32 boundary are in [the binary audit](../../../BINARY_AUDIT.md).
