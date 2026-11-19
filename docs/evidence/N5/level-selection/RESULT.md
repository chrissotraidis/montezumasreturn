# N5 level selection and source coverage

18 November 2026, existing `codex/n64-t2-viewer` worktree. Pinned M2 toolchain
and ares 148; `doctor.sh` passes. Existing local changes were preserved.

**PASS, limited scope:** converter defaults now select the archive basename's
`.LEV` record, and `assets.sh` explicitly forwards the default or its optional
second record argument. Explicit alternate records remain supported. Unsupported
conversion still fails; CLI ValueErrors now print a concise diagnostic.

The inferred T2 viewer conversion is byte-identical to the earlier explicit
T2 export for `level.bin` and `objects.bin`. A fresh ROM built from the new
export completes `MR64 DONE ok frames=24`, loads 47 rooms/70 textures and
54 models/268 instances, and retains eight images. All eight framebuffer
images are pixel-identical to `t2-viewer-native-20261118-1`; FOYA/WORKS images
were also visually inspected. This is static rendering evidence only.

Private artifacts:

- New conversion: `build/n64/assets/t2-inferred-20261118-1`.
- Actual new-export ROM, build log and captures:
  `build/n64/runs/t2-selection-20261118-1`.
- Pre-change rebuild/boot: `build/n64/runs/t2-viewer-resume-20261118-2`.
- Full conversion failure: `build/n64/t2-inferred-full-20261118-1.log`.
- Host suite: `build/n64/n5-selection-inventory-tests-20261118-1.log`,
  all 51 tests pass, including three CLI and four inventory regressions.
- Source inventory: `build/n64/inventory/n5-20261118-1.json`.
- Temple baseline: `build/n64/t2-selection-baseline-20261118-1.log` and
  `build/n64/runs/t2-selection-baseline-20261118-1`. Fourteen deterministic
  bundles/music/effects and all seven baseline ROMs pass. N3 routes 5/5;
  whole-recording host remains 63/125 (median 0.1574, p90 1.9501).
  The legacy object walk retains 37.731 ms average/61.150 ms worst and
  1,374,992-byte heap. No new production performance claim is made.

An initial rebuild command incorrectly sourced the Bash environment file in
zsh, resolving SDK paths outside the repository. The build failed and the
subsequent nonexistent-ROM launch timed out with no BEGIN or captures in
`t2-viewer-resume-20261118-1`. The corrected Bash rebuild above passed.

## Reproduction

Activate the private Python/Xcode SDK per N64_RESUME. Use fresh destinations:

```sh
python3 -m unittest discover -s tests
python3 n64/tools/mr64conv.py --viewer-only local/retail-us/DATA/t2.wpr build/n64/assets/<fresh>
python3 n64/tools/inventory_levels.py local/retail-us/DATA build/n64/inventory/<fresh>.json
bash scripts/n64/check.sh <fresh>
```

The viewer ROM uses the unchanged `n1_room` target, isolated BUILD_DIR and
FS_ROOT. Stage the converted level/objects and CI4 sprites under FS_ROOT/t1,
with the four native camera poses from
`build/n64/runs/t2-viewer-native-20261118-1/fs/t1/poses.bin`. Run it with
`scripts/n64/run_ares.py` and a fresh output directory. The `t1` filesystem
directory is the existing viewer target's mount convention, not a claim
that Temple data was used.

## Remaining work

Full T2 conversion still rejects `gameplay factory is not exclusively
death-produced`. Inspection identifies SKCOUNT/WAKEZONE production and the
single-slot runtime limitation. No factory behavior was relaxed. Both existing
completed native campaign traces end in T2DOWN at tick 39,328, state 4/exit 1,
16,500 points/20 treasures/one life. The failed fresh ESCAPE attempt remains
preserved separately.

Both completed entity traces also show seven distinct simultaneously active
SKFELLA0 products, with identical first-observed ticks. The summary is in
`build/n64/inventory/t2-factory-observation-20261118-1.json`. Removal causes and
full product lifetimes remain unestablished; this is a capacity observation.

The source inventory reports 18 archives/28 records, including all alternates
and nine bonuses. It preserves strict-parser failures as unresolved records.
See the [coverage ledger](../../../N64_N5_COVERAGE.md). No full-game ROM,
N64 T2 gameplay, bonus playability or campaign completion is claimed.
