# Temple warm payload and rotation caches — source verification passed

20 November 2026. Branch `codex/n64-temple-warm-payloads`, based on `708625a`.
Source commit `85efb40` and private candidate 10 are verified; candidate 9 is preserved.
Temple polish, direct playtest acceptance and full-game N5 remain open.

## Problem and implementation

Repeated JEFFER/EXIT draws reread immutable room/model payloads after frame-end
trimming. The bounded draw classifier attributes roughly 15–18 ms to cold reads
on affected draws, versus about 0.3 ms visibility. Retain those payloads inside
the existing 192/320 KiB LRU budgets. Logical residency and protected entries,
GPU eviction fences, texture policy and strict animation-curve pruning remain
unchanged. Recorded model commands remain restricted to protected residents.

Payload retention alone reproducibly fails early NGCAVE at 29.854414 fps.
Profiling identifies repeated immutable quaternion-parameter calculation:
5,367 misses / 9,826 lookups and about 173 ms rebuilding parameters. Expand its
optional cache from 128 to 512 entries (+12,288 bytes). Keys remain immutable
file offsets; allocation failure retains the direct sampler. Animation arithmetic,
controls, geometry, simulation, asset IDs and save fields remain unchanged.

The synthetic residency regression queues deferred GPU-style byte reads over
multiple frames, then forces LRU eviction and teardown. It checks consumption
before free and preservation of protected entries, under ASan/UBSan.

## Controlled comparisons and rejected alternatives

Payload off/on ROMs have identical `.text`, `.rodata` and `.data`; a DFS setting
selects retention. Both preserve 17,501 exact candidate-9 states and pass audio.

| Diagnostic draw | Off | Retained payloads |
| --- | ---: | ---: |
| First cold JEFFER, tick 16,608 | 56.155 ms | 61.166 ms |
| Repeated JEFFER, tick 16,610 | 51.932 ms | 32.570 ms |
| Return to EXIT, tick 17,058 | 60.769 ms | 40.134 ms |

First-entry loading still hitches and regresses in that pair. These are bounded,
instrumented diagnostics, not release performance or image-fidelity claims.
A separate identical-code 128/512 rotation comparison reduces misses
5,367→1,989 and miss cost about 173→61 ms; instrumented fps changes only
28.470074→28.536306. Actual unprofiled source verification below is decisive.

Rejected private prototypes: eight-way pose-result cache has identical misses
and slows down; global GPU drain falls to 22.33 fps; room-object indexing gains
only about 0.035 fps and still fails. None is in source. The pinned SDK confirms
rspq_wait drains both RSP and RDP; the existing completion gate stays unchanged.

Private diagnostics: `temple-draw-hitch-20261120-1`,
`temple-payload-retain-20261120-1`, `temple-live-cost-20261120-1/2/3`,
`temple-pose-ways-20261120-3`, `temple-rotation-cache-20261120-1`, all under
`build/n64/diagnostics/`. Invalid private harness attempts are explicitly rejected
in their own VERDICT files. Earlier failed source results are preserved in
`temple-warm-payloads-source-20261120-1`; do not substitute them for final evidence.

## Final source verification

Frozen manifests and terminal-0 validation script:
`build/n64/diagnostics/temple-warm-rotation-source-20261120-2/`.
Log: `build/n64/temple-warm-rotation-validation.log`. Session **20446** is terminal;
no emulator remains. All **315** frozen source hashes match. All **101 host tests**
pass (`build/n64/temple-warm-rotation-host.log`).

| Check | Verified result |
| --- | --- |
| Full AV | `temple-warm-rotation-av-20261120-1`: 26,529 exact candidate-9 states, native event order, four pixel-identical AV images |
| Completed performance | All 13,483 submitted frames complete at **31.258242 fps** |
| Memory | Recorder-inclusive **6,281,216 / 8,388,608 bytes**, including reserved stack |
| Audio | 13,876,736 frames; peak 18,784; RMS 1,711.5122; zero clips/underruns and zero mismatches / 30,720 audited samples |
| Early/steady live gates | **30.496423 / 31.260353 completed fps**; real neutral joypad polling and queue drain; early independently repeats on baseline rebuild |
| Baselines | Seven ROMs complete; N2/N2b/N2c worst **23.333 / 31.152 / 26.802 ms** below unchanged 33.430-ms gate; N3 routes 5/5 |
| Rendering/memory | Clipping, shared-model, HUD, adjacent-room precision and allocation footprint checks pass |
| Controls/media | Four current scripted ROMs pass pause/resume/restart, save/load, missing/full media, corrupt-generation fallback, incompatible assets and unrelated-note preservation |
| Older earned Pak | **2,529 exact states**, zero position error, unchanged Pak bytes, passing audio counters |
| Full captured route | **502** pixel-identical 320×240 views across 24 rooms, zero exposed magenta including borders; 26,529 exact states |

Enemy/boss AV captures and overview sheets 1/6/11 were inspected. Exact full-frame
comparison proves preservation of candidate-9 pixels in these captured poses;
it does not establish native pixel parity or continuous temporal correctness.
`final-verification.json` and `full-parity.json` record the terminal verdicts.

## Remaining limits and next step

Worst first-cold draw remains **61.649 ms**, tick 16,608 (scene 53.337 ms).
Submitted-frame progress intervals 23,000–24,000 and 24,000–25,000 improve
24.187384→27.562834 and 21.493119→29.147029 fps. FLEX 4,000–5,000 slightly regresses
27.048412→26.937529. Snapshot intervals are distinct from the final completed-frame
audit and do not prove every-room smoothness. N4 walk remains a reported
18.658-ms average / 43.076-ms worst diagnostic; whole-recording host N3 stays
63/125. Gates and tolerated baseline approximations are unchanged.

Commit the verified source, build candidate 10 from clean source, verify its
manifest and actual GUI launch/quit, then update the owner handoff. Preserve
candidate 9 and all older saves. Physical keyboard/controller feel, listening,
owner completion, continuous camera/transition footage and the five-room side
loop remain open. The playtest guide records those coverage gaps; historical
secret-gem evidence does not close current-candidate side-loop acceptance.
Do not resume broad later-level expansion before the Temple feedback loop.

## Candidate 10 handoff

Built clean from `85efb4051d74875c3d4581b340f86b8d042e11bb` after terminal source
verification. All 574 package source hashes match committed blobs. ROM 4,915,200
bytes, SHA-256 `0262b97d8bf350447f15147cc094b47fa7fd2ce2a6ca3fd534452307862d4bda`.
Actual Finder launcher shows FUNNEL 0:06 / NGCAVE 0:22 without reload. Normal
menu quit unloads the ROM and stops ares; numeric exit code was not observed.
Private manifest, session log and handoff record are in
`build/n64/playtests/temple-polish-20261120-10/`; the root workspace links there.
Candidate 9 and older saves are preserved. Direct controls/listening, side-loop
coverage and owner acceptance remain open; this is not a polished-level claim.
