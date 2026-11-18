# N4 — named room entries and the 84-treasure census

**PASS for initial object coverage and the named golden pearl. N4 remains
partial.** The converter now agrees with the native initial census in every
Temple room. Factory-produced objects remain separate work.

## Inputs and commands

MacBook Air M2 (Mac14,2), macOS 27.2.1; ares 148 and the pinned normal
libdragon/Tiny3D toolchain. U.S. V1.29W disc SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.

Implementation: `9fb1e7c`; complete replay and Bash compatibility correction:
`9f5009a`; tracked native census fixture: `9a52476`.

```sh
MONTE_ENTITY_OBJECT_AUDIT=1 python3 scripts/verify_native_feedback.py \
  build/n64/ref/temple-object-census-2 \
  --route scripts/fixtures/object_census.py --entity-ids '*' \
  --clock-step 8 --seconds 24 --close-on-stop
python3 n64/tools/check_object_census.py \
  build/n64/ref/temple-object-census-2/entities.csv build/n64/assets/t1
bash scripts/n64/temple.sh named-room-objects-fixed
```

Use the private Python environment and Xcode SDK described in N64_RESUME.
The census command creates an isolated writable play/profile directory;
it never changes the audited extraction. It closes through the original
message loop after three untouched gameplay ticks. Telemetry only reads
objects; it never calls their callbacks or writes their state.

## Discovery and fix

The original game's counter is 84, while the converter previously found
83. Read-only enumeration of dormant as well as active objects finds 430
initial native objects, including PLAYER. Excluding that separately
implemented player leaves **429 objects, seven enemies and 84 treasures**.
The only treasure-count discrepancy is DRUM: thirteen native versus twelve
converted. The preload gem is already included in both counts and was not
the cause.

DRUM's extra object is the named `PEARLY` block, a golden pearl. Unlike
anonymous `?` entries it was filtered out by `script.objects`. Room object
blocks can be named, so the decoder now preserves both kinds in source
order. It does not invent an ID from the block label: the native object's
ID is empty too. The converter loads its geometry, pickup properties and
sound descriptor through the existing data path; no total or coordinates
are hardcoded into the engine. This is the sole named top-level object
block in Temple's RAT files.

The native audit flag bypasses the ordinary active/ID filters and adds
base-object enabled/enemy/treasure flags and vtable identity. Without the
flag, the existing telemetry format/filtering remains unchanged. A
synthetic parser regression checks named and anonymous entries, ordering
and comments without embedding retail data.

## Results

`build/n64/ref/temple-object-census-2/conversion.json` passes exact per-room
object, enemy and treasure counts across all 34 rooms:

| Initial census | Native | Converted |
| --- | --- | --- |
| Non-player objects | 429 | 429 |
| Enemies | 7 | 7 |
| Treasures | 84 | 84 |
| DRUM objects | 34 | 34 |
| DRUM treasures | 13 | 13 |

The initial exploratory census (`temple-object-census-1`) gave the same
counts. The converted pickup array now has 99 entries (previously 98).
Count agreement establishes initial entry coverage, not the semantics of
every interaction or the later production of factory objects.

The fresh complete ares run matches **all 25,785 host rows with zero
position error** at recorded precision (2e-6 tolerance), and also matches
all 25,785 rows from the preceding implementation. Native room/score/life/
kill ordering, regeneration, music requests and pickup-sound bindings all
pass. Temple still ends in SEEYA state 4 with 12,700 points, eight collected
treasures and two hats after one death. The route does not collect the
newly included optional golden pearl, matching the native reference.

The initial framebuffer was inspected: its HUD now says `TREASURE 0/84`.
The final panel and trace confirm completion. Actual private frames/logs
are in `build/n64/campaign/named-room-objects-fixed/ares/`.

ROM SHA-256:
`a99c5000cf8f241b9f80cbb5bd370a071c4ec1fccbf033e76a46ba057b9ca2e0`.
The proof directory's `hashes.txt` records all fresh bundle/stream/input
hashes. Converter output still reports 34 rooms, 2,756 triangles, 6,932
vertices, 89 textures and zero warnings; music streams total 1,559,040
bytes and effects 1,294,496 bytes, within their allocations.

The full mix reports 11,164,672 AI frames, peak 22,526, RMS 1,673.09 and
zero clipping/starvation. Effects: 937 played, twelve steals, zero rejected.
End heap is 3,274,368 bytes (not high-water). This verbose, unpaced probe
averages 7.752 ms logic/10.370 ms draw, with 100.649/42.313 ms outliers;
ISViewer trace/frame transmission perturbs it. It is not a replacement for
the separate paced profiling/AV proof. The final N4 audit must still review
local performance and use the final integrated assets.

Twenty-three host tests pass. `bash scripts/n64/check.sh named-objects-baseline`
passes all seven ROMs, eleven deterministic bundles plus streams, N3 5/5
and host 63/125. The short N4 walk averages 16.699 ms, worst 35.422 ms, end
heap 2,998,384 bytes. Private log: `build/n64/named-objects-baseline.log`.

## Failed command

The first full runner (`named-room-objects`) stops before ares boots:
Bash 3.2 with `set -u` treats expansion of an empty options array as unbound.
The preceding profiling options had only been exercised with nonempty
profile/AV arguments. `9f5009a` puts the common timeout in the array so
all paths are nonempty; the default `named-room-objects-fixed` run passes.
That failed command is not counted as a gameplay boot or completion.

## Remaining N4 work

Factory PRODUCE messages/products (including SECGEO's reward and NGCAVE's
guards), exact native AI animation selection/phase, room residency, local
performance review, secondary emulators and the completion audit remain.
The initial object census does not prove factory production. All original-
derived assets, census rows, images, traces and ROMs remain ignored.
