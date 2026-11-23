# Pickup actions and directional-field enable state

Normal Cat Caves input now earns the first key and returns through the reopened
blade doorway on N64. Two independent omissions prevented that progression:
collection did not execute authored `pickup_actions`, and baked directional
force zones kept applying force after their event object was disabled.

Both full actual Temple and Spikes regressions pass. Full Cat completion, performance,
visual fidelity, Controller Pak promotion and full N5 remain open.

## Implementation

For `CAN_PICKUP` objects, a nonempty authored `pickup_actions` list compiles into
the existing runtime collection callback, EV_TRIGGER. Nonempty simultaneous
trigger/pickup lists fail explicitly rather than being silently reordered.
Existing objects without pickup actions retain their action lists.

Directional fields keep their original baked box, direction, velocity/drag or
acceleration arithmetic and query order. A new FZ02 force-metadata record maps
each baked field to its corresponding event object. Physics checks that object's
enabled state before applying the field. This handles authored disable/re-enable
messages without hardcoding any room or object name. Point-radial FZ01 records
remain readable and retain their previous bytes when no gate is needed.

FZ02 keeps the 20-byte row: event and flags are u16; flag 2 carries u16 room/zone
and twelve reserved zero bytes. Point rows retain their f32 origin/magnitude.
The loader rejects invalid flag combinations, target kinds, room bindings,
reserved bytes, duplicate bindings and missing required records. Bindings are
immutable asset metadata. Existing enabled-state snapshot fields carry the
runtime state; no new actor or save fields are added. Asset identities change,
so this is not an owner-build/save-profile promotion.

The host observer separately exposes event enabled state rather than using AI
awake status for passive generated keys. `cat_caves_n64` uses ordinary movement,
aimed step approaches and safer keyholder spacing. Its input bytes and all 7,129
states exactly reproduce the successful private diagnostic. Default native
fight spacing is unchanged. A complete-route adapter now proceeds to Turtle;
that further route remains unverified and currently fails its first shelf jump.

The generic prefix harness requests its final AV sample near the end of longer
prefixes, retaining four windows. These samples are not full-level exit claims.

## Evidence so far

Private root: `build/n64/diagnostics/cat-lava-20261122-1` in the isolated
`temple-seam-20261120-1` worktree.

- The original key record contains blade path messages and a CRUNCH disable.
  Adding that list fixes CRUNCH state but initially leaves Max unable to leave.
  Two ordinary movement/jump attempts retain the failure. Collision diagnostics
  near the stopping point find no blocking body; the authored PROTEKTOR velocity-field boundary matches
  the stopping position. Its event is disabled, while the old baked field still
  pushes Max inward. An actual diagnostic capture shows an unobstructed doorway.
- `pickup-gate-cat-ares-1` runs ordinary input through Tony, the stalactites,
  RPKING, the generated key and the blade exit: **7,129 exact host/ROM states**,
  **6,600 points / three lives / no deaths / 50% health**, ending CKWHALLZ.
  All four raw PNGs were inspected, including the late key-chamber sample.
  Audio/residency pass. **3,826 completed frames**, **28.462151 fps / 5,912,576
  bytes** do not establish full-level acceptance: the 30-fps requirement fails,
  the full profile is incomplete, and strict AV extraction rejects the silent
  opening. No gate is relaxed.
- Repeated Cat conversion preserves all **23 binary bundles** exactly.
- All **155 host tests pass** after final host/fixture changes (29.293 seconds).
  The focused loader probe also passes on actual N64, including gate enable,
  disable and re-enable, malformed metadata and legacy point-force checks.
- Host reset/restores at ticks **6000, 6900 and 7080** retain exact snapshot,
  body/draw frames, input bytes and all 7,129 replay states. Sizes are
  **13,179–13,185 bytes**. This is host evidence, not a new actual Pak write.
- Fresh Temple and Spikes host routes retain all **26,196 / 33,065 states**
  exactly. Their new asset identities are kept separate from earlier builds.
- `pickup-gate-temple-ares-1` passes all state/profile/audio/residency/AV gates:
  **26,196 exact states / 13,316 completed frames / 30.657527 fps / 7,268,352
  bytes**. All four images were individually inspected. Its native event-order
  check also passes all 28 room transitions, 14 score changes, four kills and
  the expected life change.
- `pickup-gate-spikes-ares-1` passes state/profile/audio/residency/AV gates:
  **33,065 exact states / 23,509 completed frames / 30.905525 fps / 6,313,984
  bytes**. All 55 enemy-health observations match, including 50 required changes.
  Its four actual images were individually inspected.

## Remaining work

Full-route Cat attempts reach TURTLE but fail the first shelf with both the original jump and an air-control variant. Compare
native local jump/support/phase evidence before further changes. Do not lower
the landing criterion or treat the stopped fixture's zero process exit as a pass.

Black skull limbs remain a separate visual issue: the converter reports missing
G-series limb textures and substitutes flat black surface colors. Native limbs
are gray in a different-pose reference. Read-only native inspection confirms
that missing texture names select slot 0;
a fresh stock T2 run identifies that slot as ASTON128, matching the first TXL
entry. Correct that fallback in the next slice; no invented replacement color
has been applied. Candidate 23 is unchanged, and the completed-default count remains **2/9**.
