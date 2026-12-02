# Room palette transfer — scoped visual correction

Status: **NORMAL TEMPLE ROUTE PASSES; EXPERIMENTAL RENDERING / PERFORMANCE OPEN.**
This source is developed on `codex/n64-continuous-fireballs`. Candidate 20
remains the owner package. Full N5 and the other reported texture defects remain
open. This corrects one reproduced black ledge in the optional LV05 room path.

The private evidence root is `build/n64/diagnostics/cat-lava-20261122-1`.
Retail data, original-derived studies, native wrappers, traces, images and ROMs
remain ignored. No original-derived code enters the portable engine.

## Reproduced surface and native comparison

`normal-room-blocks-ares-1/frame-5602.png` contains an entirely black ledge.
Reconstructing the existing render cadence and capture predicates from the exact
controller replay, campaign and actor-health logs reproduces **all 13,483 frames
and all 14 capture frame numbers**. Frame 5,602 is input state **10,775**, at
(-55.470837, -52.223129, -62.618073), yaw 2.684319, pitch zero.
`normal-room-capture-ticks-1.json` records this mapping.

Source-triangle ray intersections identify WATERWAY faces **6/7**, texture
VRMICON3, ambient zero and normal (0, 0, -1). The native cached-shader observation
for this plane agrees: z=-60.274125, normal approximately (0,0,-1), ambient zero,
diffuse one. The old linear shader produces vertex channels 0/1 here, consistent
with the solid black N64 output (`ledge-shade-probe-1.json`).

The earlier west-facing native comparison was not the camera of frame 5,602;
it cannot establish this ledge's fidelity. A new ordinary-control native route
walks to (-55.852207, -52.210796, -62.270763), yaw 2.682093, and captures the
ledge with dim but visible texture (`native-waterway-exact-view-1/matched-heading.png`).
Position differs by about 0.52 world units and heading by 0.00223 radians. The
native guard is defeated while the N64 capture has a live guard. This is a
surface/lighting comparison, not pixel parity or identical scene state.

## Measured missing transfer

The native palette constructor retains a **0.17 darkest-color floor**. The
scalar light equations alone do not include it. A read-only native observation
exports the initialized base palette, display palette and shade table. An
independent reconstruction matches **65,024/65,024** table entries exactly,
covering palette indices 1..254 and every shade column (`dark-palette-fit-1.json`).
The observed base palette's reserved entries become black and white. The table
uses a rounded fixed multiplier and closest palette color; ties select the later
allowed index. No shade-table or palette bytes are committed or copied into the
portable runtime.

A controlled original cached-evaluator probe covers **28 signed/positive scalar
values**, including half-way rounding cases. It verifies the encoded shade
coordinate, its minimum and its u16 wrap before palette-row selection. Reserved
guest scratch and modified shader globals are restored. The portable palette
shader agrees with every resulting multiplier/output-channel case
(`native-encoded-1.csv`, `palette-shader-fit-1.json`). In particular, clamping a
negative authored scalar to zero before this encoding would be incorrect.

## Implementation and checks

`lights_shade_palette_rgba` applies the measured encoded-row/fixed-multiplier
transfer after the ordered source sum. The normal LV05 room draw selects it.
The existing linear `lights_shade_rgba` remains available to its prior component
callers. Both preserve output on validation failure. Unrepresentable encoded
coordinates reject explicitly. The common N64 RGB modulation approximates the
native final nearest-palette-color step; this is not a claim of exact palette
pixels. Flat room normals, vertex sampling versus native light grids and object
baked shading retain their previously documented limitations.

Actual `normal-palette-ares-1` completes Temple: **26,529 states**, **13,483
frames**, 12,700 points, eight treasures, two lives and one death. Every gameplay
row agrees exactly with `normal-scene-host.csv` (`normal-palette-parity-1.json`).
All 14 planned captures are retained. The corrected frame 5,602 was inspected.
In the fixed 60x50 ledge region, nonblack pixels rise **0 → 2,976 / 3,000**, with
**19 distinct RGB colors** instead of one (`ledge-pixel-audit-1.json`). This
supports the correction on this ledge, not universal texture correctness.

All **144 host tests pass** in 28.052 seconds (`host-tests-palette-1.log`). The
shared primitive test also passes on N64 (`palette-primitive-ares-1`), including
darkest/brightest response, signed encoding, invalid inputs and unchanged linear
shader expectations. Source and ROM hashes are in `palette-source-1.json` and
`palette-roms-1.json`.

Performance remains open. Raw mean draw time is **12.077 ms**, worst **105.275
ms**, with this correction. These counters do not prove completed fps. The prior
color-cache AV experiment failed at **22.772539 fps**; it predates both recorded
room commands and this transfer and is retained as that variant's failure.
There is no new AV timing, memory, earned-Pak, secondary-emulator or physical
hardware pass for the corrected variant. Owner build and its saves are unchanged.

## Cat Caves shaft floor under a point light

In the Android New Game entrance picture, rays through 108 of the gold square's 110 pixels hit the SAND3 floor in DWAYZ. The nearest surface outside its left edge was the rock wall in SEEYA. The Cat Caves source texture had mean RGB (180.13, 124.18, 45.68). The resized PNG averaged (180.37, 124.40, 45.92), and the decoded CI4 cartridge sprite averaged (185.47, 127.76, 46.57). The texture conversion preserves the overall brightness. In the actual frame, mean absolute channel error against the original Mac was (47.14, 29.89, 9.57) over a fixed 56-pixel interior. [Landmark measurements](../live-campaign-chain/RESULT.md#cat-caves-and-rat-race-entrance-landmarks-against-the-native-mac)

The first neutral 16 ms host update selected one point light for DWAYZ. The floor has an upward normal and zero ambient. The current palette shader interpolated between triangle corners gave a mean illumination channel of 112.54/255 at the 108 ray hits. Evaluating the same light and material at each hit gave 185.40/255. Splitting the illuminated triangle at its edge midpoints and shading those vertices gave 184.88/255. These are host lighting calculations. The native game frame supplies the color reference.

Two private ten-input cartridge diagnostics isolate that triangle. The trial adds three draw triangles, one packed vertex pair and 40 geometry bytes. All 29 rooms retained identical collision and zone data, the save identity matched, and the before and after host traces were byte-identical. Both 198-file cartridge filesystem audits passed. The Android framebuffer comparison is queued. For that comparison, `check_shaft_openings.py rec` reports the same native-defined interior pixels for both builds.

### Cat Caves shaft lighting on the cartridge

The paired virtual Android pictures differed at 45 pixels around the gold
floor tile. Against the original Mac picture, mean absolute red, green and
blue errors across the fixed 56-pixel interior fell from (47.14, 29.89, 9.57)
to (38.00, 24.32, 9.11). The tile edges stayed within two pixels. The
direct-entry test uses the same native crop and interior for both ROMs.

The production converter now adds midpoint lighting samples to the original
upward-facing sand triangle in DWAYZ. It retains the existing triangulation
where another face already needed an edge split. The converted mesh matched
the Android trial's ordered triangles, corner attributes and batch sizes in
all 29 rooms. Collision, force zones and save identity were preserved.
The four-room RECX alternate and the previously verified Monkey Madness
conversion reproduced their earlier geometry. The host matched all 44,778
states from normal Cat entry and all 22,390 states after reopening the
earlier midpoint save. Both comparisons reproduced the complete exit save.
