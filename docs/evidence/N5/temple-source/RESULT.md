# Isolated Temple source branch

20 November 2026. **PASS — coherent source slice independently verified.**
Owner candidate 6 and its saves are preserved in the original workspace.
Temple owner acceptance and full-game N5 remain open.

## Scope and provenance

Branch `codex/n64-temple-polish` starts at profiler commit `a2a7f53` (PR #60).
It includes GPU coordinate/frustum fixes, warm texture lifetime, shared-model
commands, exact pose/matrix/contact caches, immutable angular parameters, HUD
command reuse and prior-use fence, and focused rendering/live regressions.
Engine cache/renderer files are copied exactly from the verified integration
tree. `player.c` excludes only the later-level force header and axis-radial
branch; its Temple query/cache code remains. World layout, converter and
later-level fixtures stay at the base. No radial-force conversion is included.
The original integration worktree and its uncommitted later-level work remain
intact. The smaller source slice does not establish full-game completion.

The shared runner validates supported macOS audio requests; dependent script
defaults select SDL without unrelated fixture changes. Ignored dependencies,
disc/extraction and native references are read through private symlinks; each
branch owns its generated assets, ROMs and emulator profiles. Ignore rules
cover dependency symlinks as well as directories. No game-bearing artifacts
or symlinks enter the source commit.

All fourteen Temple core bundles match candidate 6. All **193 packaged runtime
asset files** also match byte-for-byte; the branch's filesystem adds only its
scripted `temple.bin` replay fixture. This is asset equivalence, not a claim that
the distinct source branches produce identical ROM binaries.

## Independent verification

Private worktree: `build/n64/worktrees/temple-polish-20261120-1` in the original
workspace. All artifact paths below are relative to that worktree.

Session **49700**, terminal exit 0, serializes:

1. `check.sh temple-source-baseline-20261120-1`
2. `controls.sh temple-source-controls-20261120-1`
3. `temple.sh temple-source-av-20261120-1 n4_av_pipeline`

Log `build/n64/isolated-validation.log`; all **276 measured source hashes** in
`build/n64/isolated-source-manifest.json` remain unchanged during these runs.
All **84 host tests** pass (`build/n64/isolated-host.log`).

| Check | Result |
| --- | --- |
| Baseline | Seven ROMs pass; accepted N3 routes 5/5. Whole-recording N3 remains 63/125 and legacy N4 walk remains diagnostic. |
| Rendering | Eight enclosed-room clipping views; six shared-model poses; 36 cached/uncached HUD scenes with caller-mode restoration pass. |
| Ordinary live | Early: **31.217288 fps**, 156 frames / 4,997,231 us. Warmed: **31.264653 fps**, 500 frames / 15,992,501 us. Real neutral polling and queue completion retained. |
| Controls/media | Pause/resume/restart, save/load, missing/full media, corrupt-generation fallback, incompatible assets and unrelated-note preservation pass. |
| Full Temple | **26,529 exact host/ROM states**, zero position error, native event order/recovery, residency and music/effects order pass. Complete ROM CSV also equals the integration reference byte-for-byte. |
| Completed frames | All **13,483** submitted frames complete in **431,342,337 us**, **31.258235 fps**, four retained capture waits. |
| Draw/HUD | Draw average 4.914 ms / worst **44.826 ms** at input tick 13,887. HUD average 0.313 ms / worst 1.556 ms. Transition hitch remains. |
| Memory | Conservative allocation-level footprint **5,789,696 / 8,388,608 bytes**, including 65,536 reserved stack; static end 601,256, arena peak 4,969,304, frame-sampled used peak 5,067,792. |
| Audio buffers | **13,876,736** AI frames, peak **18,909**, RMS **1,711.1626**, zero clips/underruns and zero mismatches in **30,720** audited samples. This is not speaker-listening evidence. |
| N64 floating point | Separate session **38642**, exit 0: **262,144** sphere/triangle cases, **183,780** contacts, **zero mismatches** against the original square-root path. `build/n64/triangle-fpu/ares/log.txt`; build session 32446 exit 0. |

All 30 baseline and 19 control screenshots preserve integration pixels
(`build/n64/isolated-image-comparison.json`). All four full AV images preserve
integration pixels (`build/n64/isolated-av-images.json`); actual opening,
enemy, boss and exit images were inspected. These are representative captures,
not continuous-video proof. Asset comparison records are
`build/n64/isolated-temple-data-comparison.json` and
`build/n64/isolated-runtime-data-comparison.json`.

## Remaining scope

The source slice does not close owner controls/listening/unscripted play or
Temple polish acceptance. The measured cold hitch remains. Secondary emulators
and hardware retain separate status. Candidate 6 is still the owner package;
it comes from the original integration working tree and retains its own hash,
30.510595-fps early gate and observed 29.92-fps launch window. Do not substitute
this branch's faster early result for that package's measured behavior.
Full-game N5, later-level radial forces and campaign expansion remain open.

## Merge and preserved continuation

Profiler PR #60 is merged at `a289f9b`; Temple PR #61 is merged at
`3bdf0392ada1c241d2484b6e0c4811cca84846b2`, containing tested source commit
`f44aab8552eec3aaf3ae55b49027209aa2371e94`. The remote merged tree matches the
verified isolated source tree. The isolated worktree remains clean.

Original working branch `codex/n64-axis-radial` now uses merged `3bdf039` as its
base. Its index was empty before alignment. All existing working files were
hash-verified unchanged during the metadata update; the merged private-path
ignore rule was then accepted and the previously absent heap-observer evidence
file populated. Later-level uncommitted code remains present. Candidate 6's ROM
and all 572 package source hashes remain unchanged. Preservation audit:
`build/n64/diagnostics/temple-merge-preserve-20261120-1.json` in the original
workspace. Source provenance is now committed; owner playtest acceptance and
full-game N5 remain open.
