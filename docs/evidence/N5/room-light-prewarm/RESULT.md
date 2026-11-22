# Initial room lighting preparation

Status: **TEMPLE AV, IMAGE, FRESH PAK AND CONTROL CHECKS PASS.**
Private evidence: `build/n64/diagnostics/cat-lava-20261122-1`.
Owner candidate 22 packages this optimization; candidate 21 is preserved.

## Cause and change

The preceding production Temple AV run measures its worst draw at input 1,571:
72.305 ms, including 62.740 ms in the scene section. A private 2,000-input
serialized diagnostic attributes ENTER's first appearance to 9.380 ms of
loading/setup and 24.141 ms of initial shading. The room has no selected lights
at that draw; immutable vertex frames and its default colors still need building.

A private color-only lookup prototype saves little: ENTER shading remains
21.235 ms. It is not promoted. The next prototype prepares immutable room frames
and default colors before gameplay using the existing shader and allocated
scratch/cache buffers. ENTER's first shade becomes a 1.963-ms cached copy.
Its subsequent light change still invokes the ordinary shader.

Paired serialized replays preserve all 2,001 states and three actual post-RDP
images. The cold-transition image was inspected. Worst draw falls
87.097 → 60.188 ms; mean draw increases slightly, 21.743 → 21.971 ms.
These are diagnostic counters, separate from completed production fps.
Evidence: `early-light-prewarm-1/prefix-audit.json` and the two capture logs.

The source implementation prepares room lighting alongside the existing bounded
texture-catalogue preparation. It uses the same transforms, materials and shader;
no GPU draw commands are submitted during preparation. Existing cache storage
and caps remain unchanged. Active lights still update and shade at actual draws.
Large texture catalogues retain the previous demand-loading path.

## Completed production AV

All 145 host tests pass in 29.686 seconds (`host-tests-room-prewarm-1.log`).
The actual full Temple AV run (`room-light-prewarm-final-av-ares-1`) matches
all **26,529 gameplay states** exactly and completes **13,483 submitted/presented
frames**. All four AV images match the preceding measured variant pixel for
pixel and were inspected individually. Audio and residency checks pass.

Completed frame rate improves **30.292087 → 30.563593 fps**. Worst draw falls
**72.305 ms at input 1,571 → 44.515 ms at input 16,608**; the new worst still
exceeds one 30-fps interval. Mean draw falls **10.399 → 9.586 ms**, mean scene
**8.580 → 7.851 ms**. Conservative recorder-inclusive footprint is
**7,219,200 / 8,388,608 bytes**, down 36,864 bytes from the previous measured
binary. These are emulator measurements, separate from physical hardware.

All 376 frozen source-file hashes remain unchanged during the run. Source and
ROM hashes are in `room-light-prewarm-final-source-1.json`; the aggregate audit
is `room-light-prewarm-av-audit-1.json`. The normal replay also preserves all 26,529 states and all 14 standard images.
A fresh earned-checkpoint reader preserves 2,529 states and all four reader
images, leaving the entire input Pak unchanged. Standard and Pak menu control
fixtures pass pause/resume/restart and the three CANNY views; the latter saves
and loads the same 12,796-byte note. Audio counters pass for both.
Evidence: `room-light-prewarm-gates-audit-1.json`. These use synthetic input
and emulator Pak media; physical input and GUI Pak interaction remain separate. Broader native fidelity,
local hitches, owner acceptance and full N5 remain open.

## Owner package

Candidate 22 uses clean merged source `cbb9d05` from PR #90. All 619 source
hashes match that commit; all 196 core assets match candidate 21. Its first ROM
load renders NGCAVE without reload; the saved TIME 0:22 image was inspected and
normal Quit unloads/closes ares. The package guide clarifies candidate-21 save
compatibility and preserves earlier profiles. Audit: `owner22-package-audit-1.json`.
Physical controls/listening, GUI Pak and owner acceptance remain unverified.
