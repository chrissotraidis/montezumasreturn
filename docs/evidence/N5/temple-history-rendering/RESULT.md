# Temple previous-frame background

22 November 2026. Scoped runtime verification and candidate-19 delivery pass.
Source `c472b20`, merged in [PR #83](https://github.com/chrissotraidis/montezumasreturn/pull/83).
Full N5 and owner acceptance remain open.

## Behavior and implementation

The thin black TREASURE edge comes from an uncovered source opening whose
contents depend on the framebuffer background. The
[native history control](../temple-frame-history/RESULT.md) establishes actual
immediate-frame retention at five tested native samples, with all 26,110 native
states unchanged and the original earned-exit/profile verifier passing. This
does not establish native parity outside that matched view.

The N64 renderer now copies the immediately preceding submitted display buffer
before world drawing. It clears the first frame to black and clears depth on
every draw. When display_get returns the same surface, the existing contents
already supply the history. RDP commands preserve ordering with the preceding
frame; no extra framebuffer or CPU readback wait is introduced. This follows
the observed retained-background behavior while accommodating rotating N64
display buffers. Merely removing the color clear alternates buffer-specific
contents in the actual static control.

The change is confined to the integrated gameplay draw function shared by
Temple and T2. Geometry, assets, camera, physics, actors, activation, input,
simulation cadence, audio formats and SV05 saves are unchanged. The playtest
guide describes the corrected edge and the existing save compatibility with
candidates 16–18.

## Full Temple evidence

Private roots are under `build/n64/diagnostics/`:
`temple-background-route-20261122-1`,
`temple-background-copy-av-20261122-1` and
`temple-frame-history-source-20261122-1`.

The dense ordinary route passes **26,529 exact states**, earned completion and
clean audio counters. All **529** captured camera records are identical to
candidate 18. Comparing actual framebuffers finds **507 unchanged images**.
At frame 13513, exactly the **29 known clear pixels** become retained scene
colors, with no other pixel changes in that image. Another 21 images contain
105 changed edge pixels outside clear-color coverage. Every affected full view,
four enlarged edge comparisons and the enlarged gap were inspected; broad
texture smearing is not observed in these retained images. These comparisons
do not prove every intervening frame or whole-scene native fidelity.

The small edge changes remain part of the rendering tradeoff. Tiny3D enables
AA_STANDARD, whose blender can read framebuffer color; this is a plausible
mechanism, not a separate measurement proving each changed pixel's cause.
Do not describe the entire route as pixel-identical or claim only 29 total
pixels change. No floor geometry is extended to hide the source opening.

The production pipeline separately completes **all 13,483 submitted frames**,
with exactly four retained-image waits. All 26,529 states match; four actual AV
images match candidate 18 and were inspected. Audio-counter checks pass with no
clips, underruns or audited cache mismatches.

| Production measurement | Candidate 18 | Previous-frame copy |
| --- | ---: | ---: |
| Drained completed fps | 31.258216 | 31.258280 |
| Recorder-inclusive footprint | 6,436,864 B | 6,449,152 B |
| Mean draw | 5.000 ms | 5.440 ms |
| Worst draw | 30.113 ms | 29.196 ms |
| FLEX submitted window, inputs 4000–5000 | 31.345 fps | 31.162 fps |
| Boss submitted window, inputs 23000–24000 | 31.106 fps | 31.057 fps |

Local windows count submitted frames over progress timestamps; they are
separate from drained whole-route completed fps. Other local hitches remain.
The additional 12,288 bytes are measured total footprint, not a new allocated
framebuffer. No memory or texture-cache cap is raised.

## Alternative and source identity

Far-depth history after world drawing preserves all 53 images in a 2,000-input
prefix. Its full production run also formally passes average/memory gates:
26,529 exact states, 13,483 completed frames, 31.258234 fps, 6,473,728 bytes,
four unchanged AV images and clean audio. However, mean draw rises to 8.748 ms,
worst draw to 44.070 ms, FLEX falls to 29.105 fps and the boss window to
28.442 fps. It remains a diagnostic alternative; it is not promoted.

The selected copy method supplies the observed pre-draw history behavior and
keeps the measured FLEX and boss windows above 31 fps. Its reviewed small edge
differences remain explicit. Neither method claims identical rasterization to
the original software renderer.

Frozen manifests verify the tested private sources. The public engine differs
from the selected production test source only in one comment, with the same
line count. The actual N64 compiler produces identical bytes for all four
nonempty function-text/read-only-constant sections, totaling 7,489 bytes, in
the integration object. The initial direct-object build used host flags and
failed; a first section check selected empty base sections and is explicitly
retained as invalid. The corrected check enumerates nonempty function sections
and requires a nonzero total. No emulator pass is inferred from either failed
setup.

## Shared and interactive gates

Current-source full T2 AV/Pak passes **33,927 exact states**, all **23,937**
completed frames, **30.973404 fps** and **6,301,696 bytes**. Residency and audio
counters pass: 24,662,528 AI frames, peak 16,501, no clips, underruns or audited
cache mismatches. All four actual AV images match candidate 18 and were
inspected. This is a shared-renderer regression check, not expanded T2 native
fidelity or a claim that drawing became faster.

The writer earns two 11,707-byte generations, reloads generation 2 and preserves
the unrelated 512-byte note. Both physical headers retain asset ID `78d03c25`,
flags 31 and SV05; the entire written Pak is byte-identical to candidate 18's
accepted writer, SHA-256
`ca9127e315378f2e2486f457d85beb14b4fe148290bb3a613fdf214e653535f5`.

Scripted Temple controls, pause/restart, pause-menu save/load and missing-Pak
fixtures pass their render/audio checks. All **31 actual images** are identical
to candidate 18 and were inspected. These are controller fixtures, not physical
keyboard/controller or owner GUI testing.

Fresh T2 processes load the actual newest generation and a deliberately
corrupted-newest copy that falls back to generation 1. Both pass **7,080 exact
states**, clean audio and unchanged media. All **16 images** match candidate 18
and each other and were inspected. The read-only original and corrupted copies
remain byte-identical to their respective pre-run inputs.

The Temple secret-loop component passes **21,922 exact states**, clean audio
and **246 pixel-identical images with identical camera records**. Its accepted
candidate-18 visual review transfers by exact image identity; four new
representative images were also inspected. The source and camera manifests
remain unchanged. Combined with the main route, 775 images are compared:
753 are unchanged, and the 22 changed main-route images are classified above.

All scoped source runtime gates pass. Candidate 19 packages this source from
clean merged main `5b1636a`. All 585 package source hashes match `c472b20`,
current code and merged main; all 193 filesystem assets are identical to
candidate 18. The package's build diff is empty. The actual ROM is 5,046,272
bytes, SHA-256
`9ef4eb07850236129ac9cd7bfc57b028e410e2d0e1636b235fdaed7ee1e2d66b`.

The real root Finder launcher
`build/n64/playtests/temple-polish-20261122-19/Launch Temple.command` starts its
owned ares process with the private package settings and ROM. The first ROM
load visibly renders NGCAVE at TIME 0:12, without reload or an empty observer
instance. Tools > Capture Screenshot saves
`screenshots/Nintendo 64/Montezumas-Return-Temple 2026-11-22 04-47-21.png`
at TIME 0:31; the actual saved image was inspected. Normal Quit unloads the ROM,
then closes ares; final app inventory reports it stopped. The owner guide gives
the actual private save folder and compatibility with candidates 16–18.
Candidate 18 and all older settings/saves remain preserved.

This verifies launch/render/shutdown. Physical controls, listening, GUI
save/load and owner acceptance remain open; scripted controller/media fixtures
do not establish those claims.

The previous source's unchanged host simulation, collision/FPU, asset conversion
and independent viewer checks are reused only for those unchanged paths; they
do not prove this framebuffer change. Physical controls, audio listening,
GUI save/load and owner acceptance remain separate from scripted fixtures.
