# Static room coordinate precision

Verified 21 November 2026. Branch `codex/n64-temple-gaps` from merged
`427dae4` (PR #71). The source slice passes its Temple runtime, save and image
gates. Candidate 14 is packaged from clean source 35c9a25. Full N5 stays open.

## Reproduced rendering evidence

The retained main route has a one-pixel clear point in DRIGHT and 29 clear
pixels along TREASURE's lower floor edge. Private camera-only renders reproduce
both exactly using the current package data. These are static renderer probes,
not earned gameplay or performance proofs. The DRIGHT rock texture is opaque
at all 16,384 source and 4,096 converted texels.

The shared source corner between DRIGHT and UPRIGHT agrees, but quantizing each
room independently gives different reconstructed world positions. UPRIGHT also
has an unsplit longer boundary edge. Isolating those hypotheses gives:

| Private normal-visibility render | DRIGHT clear pixels | TREASURE clear pixels |
| --- | ---: | ---: |
| Current package (512 cap) | 1 | 29 |
| Split the neighbouring edge at the existing source point | 1 | 29 |
| Rebase rooms to a common packed-coordinate grid | 0 | 93 |
| Both split and rebase | 0 | 93 |
| 1,024 coordinate cap, existing renderer | 0 | 29 |
| 2,048 coordinate cap, existing renderer | 0 | 29 |

Counts cover scene rows 35–219. Drawing all rooms can fill DRIGHT's point with
unrelated geometry behind the seam; several different rooms do so. That is a
diagnostic, not an acceptable visibility repair. The common-grid experiment
is rejected because it increases TREASURE's exposed area. Source and packed
CPU rays both miss the 29 TREASURE pixel centres; that needs further native/
scene evidence before changing its geometry.

## Source change and asset integrity

Static room packing now starts at 1,024 and halves until coordinates fit the
existing 32,000 bound. Models retain 512; the renderer already reads per-room
scale. Collision, room links/bounds/camera/translation and gameplay data stay
unchanged. The canonical pre-conforming serialization retains its old 512 cap,
so raising drawing precision does not invalidate earned saves.

The actual Temple conversion changes level.bin from 287,200 to 287,464 bytes,
SHA-256 a7bba48c6a18fc454eabafeb068b766f13bcb8328a696771d10e9b5faf74ffaa.
Twenty-eight rooms use 1,024 instead of 512; larger rooms retain their prior
scale. All 34 logical prefixes, collision/force-zone bytes and the texture
table match. All other converted files match apart from the manifest. The
model/object/event bundles and asset ID ddb9f046 are unchanged. The produced
level bytes equal the private 1,024 control that actually rendered the zero-
pixel DRIGHT result.

Two synthetic tests check reduced coordinate error, int16 range fallback,
unchanged collision/zone payloads and identical legacy snapshot identity
across different rendering caps. All 104 host tests pass. Repeat conversion
and control/media checks also pass. No renderer/gameplay C source changed.

The production AV ROM matches all 26,529 host states and the prior camera
reference exactly, including identical replay input bytes, native event order
and 12,700-point completion. All 13,483 submitted frames complete at
31.258333 fps, with a 6,273,024-byte footprint. Worst draw is still 60.938 ms.
AI output has 13,876,736 frames, peak 18,653, RMS 1,710.1625, zero clips,
underruns or audited cache mismatches. The four retained AV images were
inspected. Early/steady baseline gates measure 30.547990 / 31.255282 fps.

Fresh-process readers load both the older earned Pak and the camera-format Pak
and match all 2,529 continuation states each. Audio counters pass and both
source Pak copies remain byte-identical. All eight reader images were inspected
from the boss checkpoint through completion. The first private reader attempt
failed at frame zero because its ROM basename was changed to probe.z64 while
the copied media remained n4_pak.pak; ares derives the media filename from the
ROM. Correcting that harness basename, without source/data changes, passes.
The failed run is retained separately. These readers verify compatibility;
they do not measure new save-write timing.

## Private runs and remaining verification

All game-derived data, modified rendering controls, ROMs and screenshots remain
ignored under build/n64/diagnostics/:

- temple-gaps-20261121-1: source/packed rays and retained frame observations.
- temple-gaps-20261121-2: exact camera renders with normal/all-room visibility.
- temple-gaps-20261121-3: one-extra-room controls; unrelated geometry masks the point.
- temple-gaps-20261121-4: split/grid ablation; rejected common-grid behavior.
- temple-gaps-20261121-5: 1,024/2,048 precision controls with the current renderer.
- temple-room-precision-20261121-1: public-source conversion audit, unit tests and
  completed sequential validation scripts. It includes the normal route, old and
  camera-format save continuations, paired ordinary-input consecutive renders
  around DRIGHT, and sampled main/secret-loop renders. No authored player poses
  enter those gameplay recordings; the earlier pose controls are labelled separately.

The ordinary-input prefix ends after input 13,090. Both old and new ROMs
match all 13,091 expected states. Each produces 201 consecutive views for
inputs 12,880–13,080, with identical tick/eye/yaw/pitch/room metadata in every
pair. The old run exposes 3, 1, 15 and 53 pixels at ticks 12,984, 12,986,
12,988 and 12,991; the new run has zero exposed pixels throughout. All ten
old/new contact sheets and a four-frame enlarged comparison were inspected.
The image comparison is retained as room-gap-before-after.png in the private
run directory. These diagnostic framebuffer exports do not establish timing
or continuous audio.

The main sampled ROM also matches all 26,529 states. All 529 image pairs
have identical tick/eye/yaw/pitch/room metadata, with no newly exposed clear
area. Pixel values differ in 505 pairs; these images are not pixel-identical.
The five pairs with the largest changed-pixel counts were also inspected at
full resolution side by side (mean absolute channel difference 2.44–3.30/255).
All twelve contact sheets were inspected. DRIGHT closes; the only
remaining exposed background is TREASURE's unchanged 29 pixels at tick
26,077. Capture-run audio counters pass with no clips, underruns or audited
cache mismatches; diagnostic audio duration/timing is separate from the
production AV run.

The secret-loop ROM matches all 21,922 expected states and returns to SECROT
with 8,200 points, three lives and no deaths. All 246 actual images have
matching tick/eye/yaw/pitch/room metadata against the accepted camera source,
with zero exposed background. All six contact sheets were inspected, including
the labelled final camera-only inspection views. Audio counters pass with no
clips, underruns or audited cache mismatches.

Frozen public source (617 files) and each private capture engine (121 files)
match their recorded hashes after execution. No original inputs were modified.
TREASURE, local hitches, native contact/AI/reward differences,
physical input/listening, owner acceptance and full-game N5 coverage remain open.

## Owner package

Candidate 14 is retained at build/n64/playtests/temple-polish-20261121-14,
also reachable through the root checkout's ignored playtests directory. Source
35c9a25 and all 578 packaged source hashes match committed and current code.
ROM size is 4,915,200 bytes; SHA-256
6602cbd16e01b030d923bf6da75841a4d26e2daa6d6ad82a0eaa4303bd03cb14.

The actual Finder launcher loads the exact candidate URL and renders NGCAVE
without a ROM reload, showing score 0, hats 3, treasure 0/84 and time 1:04.
Tools > Capture Screenshot saves the inspected NGCAVE image at time 1:29.
The initial CUA binding opened a separate unloaded ares instance; after closing
that extra window and cancelling an inspection menu, the running first-load
game was visible. No ROM source or launch settings changed. Normal Quit first
unloads the ROM; a second Quit closes the base window. CUA inventory confirms
ares stopped. No numeric exit-code, physical-input, listening or owner-completion
claim is made. The guide lists remaining small gaps and hitches. Candidate 13
and older media remain intact.
