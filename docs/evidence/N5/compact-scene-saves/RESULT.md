# Lossless scene-light snapshot zero masks

Status: **HOST/MIPS CODEC, RETAIL PAK AND FRESH-READER CHECKS PASS.**
Temple candidate 21 packages the merged foundation; its first launch and normal
quit pass. Earlier candidate folders and saves remain preserved. See the
[playtest guide](../../../N64_TEMPLE_PLAYTEST.md) for save compatibility and remaining checks.
Private evidence is `build/n64/diagnostics/cat-lava-20261122-1`.

## Reproduced failure and unchanged budget

`point-basis-t2-pak-av-ares-1` reaches the earned input-26,847 checkpoint, then
fails its first Pak write. It is a failed run, not a full AV/Pak pass. The
accessory contains the unrelated 512-byte sentinel and no snapshot note.
The same host checkpoint successfully round-trips **14,788 bytes**, exceeding
the existing **14,336-byte** two-generation cap by **452 bytes**
(`point-basis-t2-size-check-1.log`). Neither the Pak cap nor retention policy is
relaxed. Two owned generations and unrelated notes must remain protected.

## Encoding and compatibility

SV05 feature **512**, requiring scene feature 256, identifies zero masks in
scene light scalar groups. Only an exact positive-zero f32 bit pattern can be
omitted. Signed zero and every other finite scalar retain their original bits.
Each group starts with one mask byte, followed by its present f32 fields in
existing order. The groups are fraction/target/rate (3), position/intensity/
direction (7), and RGB (3). The default source also uses the seven-field group.
Flicker and color-program state retain their previous encoding.

Unused mask bits and explicitly stored positive zero are noncanonical and
reject. NaN/infinity still reject by their IEEE bits before ordered comparisons.
The decoder validates the entire record before applying state. Previous scene
records remain readable. The writer preserves previous byte layouts whenever
they fit, and selects masks for oversized records only when the masks shrink
the record. Caller capacity does not change the selected canonical layout.

The actual Spikes checkpoint becomes **14,131 bytes** / features **799**.
A host diagnostic loads the older 14,788-byte / features-287 record with the new
reader, reproduces the current compact snapshot, verifies restored poses and
continues through all **33,927** route states exactly
(`compact-checkpoint-compat-1.json`). The final-selector repeat also passes
(`compact-final-checkpoint-compat-1.json`). The full Temple route retains identical lengths and SHA-256 hashes
for all **26,528** per-tick records (`compact-scene-t1-snapshot-parity-2.json`).
The final no-expansion selector also preserves every hash
(`compact-final-t1-snapshot-parity-2.json`).

## Tests and current runtime scope

All **145 host tests pass** in 27.901 seconds
(`host-tests-compact-scene-2.log`). The new 256-light fixture checks exact
signed-zero preservation, seven checksum-valid malformed records, transactional
failure and 20-update continuation. Its final case ensures that a nonzero-heavy
scene keeps its legacy layout if masks would enlarge it.

The initial compact codec passes on N64: **13,539 bytes**, 256 lights, seven
malformed cases and signed-zero retention, zero graphics frames
(`compact-scene-ares-2`). Initial test assumptions for the existing fall-view
flag and scene-prefix offsets were corrected; the first N64 wrapper also lacked
DFS initialization. Failed logs remain retained. The final selector's additional
no-expansion case is built as `compact-scene-3.z64` and also passes its serial run (`compact-scene-ares-3`).

`compact-save-t2-pak-av-ares-1` ran the real earned route with the initial
compact codec. Its source provenance is
`compact-save-t2-prototype-source-1.json`; the final selector adds a separate
no-expansion guard, which does not change this checkpoint's encoding. Its completed route,
two actual generations, fresh readers/fallback and final-source control fixtures
are recorded below. The prototype retains its separate source attribution.

Rebuilding the Temple AV ROM after the final selector yields exactly the already
measured ROM bytes, SHA-256
`92d0d66f6e043175a810c86178675d370bd33d8c798132a8210be96a7f288e10`
(`compact-save-temple-final-av-identity-1.json`). Its existing 30.292087-fps /
7,256,064-byte proof therefore remains a proof of that exact ROM. Save-containing
live/control ROMs pass their own fixtures below.
Broader fidelity, local hitches, owner acceptance and full N5 remain open.

## Completed retail and final-selector checks

The compact-codec prototype completes Spikes with **33,927 exact states**, all
**23,937 submitted/presented frames**, **30.7825604 fps** and **6,400,000 /
8,388,608 bytes** conservative footprint. Audio/residency assertions pass.
All four actual AV images are pixel-identical to the prior no-controller baseline
and were inspected (`compact-save-t2-audit-1.json`). Its source remains explicitly
attributed to the pre-no-expansion-guard prototype.

The actual Pak has two **14,131-byte / 56-page** records, generations 1 and 2,
asset ID `f5adf628`, features 799, plus the preserved 512-byte unrelated note.
The writer verifies reset/load snapshot bytes and body transforms at its earned
checkpoint, then reaches the ending. The Pak SHA-256 is
`2338e592ec978881be88bd844d4c40802757229c2bbd5f7d7d09694a033ef37c`.
A copy with one generation-2 payload byte changed has SHA-256
`d8eafd72fe34fcb975c268da21ead0c46362bc5ff45e62e4e133ff8ae2f740f8`.

The final-selector decoder loads generation 2 in a fresh process and generation
1 after corrupt-newest fallback. Each matches **7,080 continuation states**
exactly, with clean audio, two unrelated-note preservation checks, and unchanged
input Pak bytes. All eight reader images agree between the two continuations
(`compact-save-t2-readers-audit-1.json`). The final MIPS probe also passes its
additional non-expansion case (`compact-scene-ares-3`).

The final selector again passes the old 14,788-byte checkpoint import and full
Spikes host continuation, writes 14,131 bytes, and retains all 26,528 Temple
snapshot hashes (`compact-final-checkpoint-compat-1.json`,
`compact-final-t1-snapshot-parity-2.json`). Final-source Temple pad/menu,
save/load, missing accessory and fresh full-space/full-note-table/durability
fixtures pass, including the three reproduced CANNY camera views and clean audio
(`compact-save-controls-audit-1.json`). These are virtual-Pak/synthetic-input
checks, not physical hardware or owner acceptance. Temple candidate 21 packages the merged source, with its first-load scene and
normal quit verified. GUI Pak interaction and owner acceptance remain open.

## Later final-selector full runtime

The [object pose/alignment slice](../object-pose-prewarm/RESULT.md) supplies a
new full actual Spikes writer using the finalized selector: 33,927 exact states,
23,937 completed frames, 30.717955 fps / 6,445,056 bytes and four unchanged
inspected AV images. Both 14,131-byte notes and the entire earned Pak equal the
prototype's media. Its fresh newest/fallback readers each retain 7,080 states,
eight unchanged images and all media bytes. This closes the prior full-writer
binary attribution gap while preserving the older prototype's provenance.
