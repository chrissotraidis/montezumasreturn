# Relocation-backed callback coverage

`scripts/audit_callbacks.py` compares the 32-bit retail image's PE HIGHLOW
relocations with a private Ghidra instruction map. It only considers
relocations that exactly cover the immediate operand of a decoded
`MOV dword ptr [memory], immediate` instruction, where the value points into
a file-backed executable section. An optional generated dispatch table
distinguishes functions already available to the AOT host from raw Ghidra
instruction-boundary gaps.

```sh
local/tools/recomp-venv/bin/python scripts/audit_callbacks.py --show-covered \
  --dispatch-table build/native/recomp/gen/table.c \
  local/retail-us/DATA/wmonte.exe \
  local/audit-ghidra/wmonte-map-v2/spans.tsv \
  > build/native/callback-audit.json
```

On the map-v2 and explicit-0x0046e224 build, the tool found 79 unique
relocation-backed stored code pointers. Fifty lacked a raw Ghidra
instruction boundary, but only three lacked explicit entries in the
generated dispatch table:

| Candidate | Store instruction | Initial evidence |
|---|---|---|
| 0x00450724 | 0x00450751 | Single RET inside an existing routine |
| 0x00451150 | 0x0045124e | Normal function prologue, object slot zero |
| 0x0046b420 | 0x0046ba11 | Normal function prologue, object slot zero |

The auditor also confirmed explicit entries for the previously observed
runtime targets 0x00469500, 0x0046bcf0, and 0x0046e224. These matches are
review candidates, not proof that the code is ever reached or callable on
each path. The search does not cover register-computed pointers, the
contents of relocated static tables, or callback arguments passed through
other instructions.
