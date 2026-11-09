# Original object position and health

Set `MONTE_ENTITY_TRACE` to a new CSV path. With no filter it records
named objects selected by the original active flag. Set `MONTE_ENTITY_IDS`
to comma-separated IDs to include those objects even when inactive. A
trailing `*` matches a prefix, so `EAGLE*` includes both the fixed path
markers and the birds. Empty fields mean the object has no audited
transform or health layout. This trace is separate from the motion and
campaign traces and does not call guest code or write to guest memory.

```sh
MONTE_ENTITY_TRACE="$PWD/build/temple-entities.csv" \
MONTE_ENTITY_IDS='EAGLEX*,WATGEO,GOG,PLAYER' \
python3 scripts/run_native.py
```

The object list head is at `0x007152a8`. Its 8-byte nodes hold the next
pointer and an object pointer. The original ID lookups `0x0046b260` and
`0x0046b338` compare the object's inline ID at `+0x10`. The original active
array builder `0x004a88c0` tests the object field at `+0x38`. The object
stores its assigned home room pointer at `+0x50`; it can move away from
that room. This is distinct from `room`, the player's current room.

The method table pointer at `+0x40` identifies the original transform
getter. Method `0x004465b4` returns object `+0x25e` (body), and method
`0x00454afc` returns object `+0x2f1` (player). The trace reads each of these
offsets directly. They contain three world position floats followed by
three velocity floats. The body constructor `0x004466e2` copies the AI
controller pointer to `+0x25a`. Its first callback identifies the layout:

| AI | First callback | Current and initial health offsets |
| --- | --- | --- |
| Land | `0x0049b130` | `+0x415`, `+0x411` (initialized by `0x0049bf6a` and `0x0049bf7c`, damage at `0x00494d3a`) |
| Air | `0x00481f90` | `+0x49e`, `+0x4a2` (initialized by `0x0048275a` and `0x00482754`, damage at `0x004818ad`) |

An Apple Silicon headless replay on original U.S. V1.29W data confirmed
two moving birds (`EAGLEX1`, `EAGLEX2`, 2 HP each), `WATGEO` (6 HP), and
the dormant Temple boss `GOG` (10 HP). The original replay moves and
defeats both birds and WATGEO, which disappear from the object list after
their health reaches zero. GOG remains dormant because the replay ends
before its room. All 5,013 Temple campaign rows match the prior replay
with object tracing disabled, excluding host elapsed time. The original
guest handled shutdown via `ExitProcess(2)`.

Private evidence: `build/audit-smacker/entity-trace-proof/` contains the
binary hash, object and campaign CSVs, and native run log.
