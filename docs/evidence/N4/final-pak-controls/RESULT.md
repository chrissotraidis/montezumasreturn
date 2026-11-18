# Final SV05 Pak, process reboot and controls

Status: **PASSED slice.** Engine `3e40560` (merged via `eb64f4d`), runner
`f93c081`; MacBook Air M2/macOS 27.2.1, ares 148, pinned libdragon/Tiny3D.
Disc provenance is unchanged. All Pak images, game data, builds and captures
remain in ignored private directories. This supersedes the earlier SV01
actual-media proof; the snapshot format remains SV05.

## Earned checkpoint and a fresh emulator process

`final-sv05-pak` earns the checkpoint using the full ordinary controller
recording. At completed input tick 24,000, actual SI/Controller Pak filesystem
save/reset/load restores a **13,468-byte** snapshot, generation 1, score 6,700,
seven treasures, three hats and stage time 390.857849 seconds. The ROM checks
restored bytes and all body transforms before continuing. The variable contact
list makes this six bytes larger than the 13,462-byte host checkpoints; both
fit 53 Pak pages and the 14,336-byte snapshot cap. Two rotating notes fit the
123 data pages. I/O takes 1.648863 seconds; music is safely held and re-primed.

All 26,421 actual rows match the ordinary host run exactly, with native room,
score, kill and hat-loss order. The run finishes SEEYA at 12,700 points/eight
treasures/two hats. ares's private autosave flush is allowed to complete; the
process is then stopped and a new process boots the same private Pak. It loads
generation 1 at input tick 24,000 and completes the remaining **2,421 rows**
exactly, maximum position error zero. The read-only reboot leaves the entire
Pak byte-identical, SHA-256
`481263287824007abc9b83a8955885324e431156348d7beef5979f8e6d4b3ef8`.
Seven additional complete host checkpoint resets/restores preserve the input
bytes and full route. The eagle slice separately proves fifteen checkpoints,
including pending hits and retained death-animation poses.

Both actual-media runs pass audio counters: no clipping, starvation or cached
PCM mismatch. The writer audits 61,440 values across initial and resumed rings;
the fresh reader audits 30,720. The saved/emulator data is never committed.

## Synthetic pad and private-media fixtures on final assets

`final-sv05-controls` rebuilds from converted Temple assets and passes four
actual ares fixtures:

- `n4_controls`: analog movement/turning, pause, unchanged paused progress,
  resume and full restart through the live controller mapping.
- `n4_pak_controls`: real L-save and R-load menu operations restore the saved
  7.199964-second progress after a synthetic session reset. Notices and restart
  HUD captures were visually inspected and fit the screen.
- `n4_pak_missing`: both menu operations report missing accessory and preserve
  the current progress. No format or repair is attempted.
- `n4_pak_fs`: explicitly fresh private media; full data pages and full note
  table reject writes while the prior generation remains loadable. Rotation
  1 to 2 to 3 passes; corrupting the newest slot falls back to generation 2;
  replacing that owned slot works. An unrelated 512-byte sentinel stays
  identical, and incompatible asset IDs refuse access without changing notes.

Menu audio gates pass with zero clipping/starvation/coherence mismatch. These
fixtures use synthetic pad samples and filler/corruption on newly created
private images. They do not establish physical-controller behavior, arbitrary
filesystem-damage recovery or electrical write-failure safety. Physical input
remains NOT RUN, separate from the accepted scripted ares proof.

Reproduce with the private SDK/Python environment from N64_RESUME:

```sh
bash scripts/n64/pak.sh <fresh-label>
bash scripts/n64/controls.sh <different-fresh-label>
```

The ordinary earned-checkpoint path uses the normal fixture, not injected
positions/health/events. Final integrated AV, baseline and completion audit
are recorded separately. N5 still requires Chris's new go-ahead.
