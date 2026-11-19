# Compact path clocks and earned T2 Controller Pak

Status: PASSED — compact T2 earned save, two generations, reset/load,
fresh-process continuation, corrupt-newest fallback, legacy Temple and
save-inclusive performance pass in ares. This is a component proof within the continuing N5 goal.

## Change and compatibility

The existing T2 snapshot is 17,666 bytes, above the preserved 14,336-byte
per-note limit. Its 328 bodies have 239 authored paths and 745 unused path
slots. Each unused slot previously occupied two floats. A new SV05 feature
bit (8) omits those two floats only when both contain positive zero. The
loaded, asset-bound object metadata supplies each body's path count.
Authored clocks, body flags, inventory, swimming, factory state and every
other serialized field remain present. Restoring the compact representation
fills omitted clocks with positive zero and recomposes world transforms.

The serializer first measures and validates the dense representation without
allocating another buffer or changing state. Records at or below 14,336
bytes keep their dense encoding. Larger records compact only when metadata
is valid and every omitted float has zero bits. Any signed zero or nonzero
tail retains the dense representation; nonfinite values fail validation.
The layout choice is independent of caller buffer capacity. Old dense
records remain readable; large zero-tail dense records canonicalize to the
compact representation on rewrite. Unknown feature bits and invalid loaded
path metadata fail before state application.

The production two-note names, cap, generation selection, CRC, fresh mount,
write verification and protection of unrelated notes are unchanged. This
does not guarantee that every future level state fits: size failures remain
explicit. Older executables that do not recognize feature bit 8 reject new
compact records.

## Host evidence

Private artifacts: `build/n64/diagnostics/t2-sparse-save-host-20261119-1` and
`build/n64/inventory/t2-sparse-save-host-parity-20261119-1.json`.
Six complete T2 snapshots at ticks 1,450, 10,400, 26,850, 30,600, 31,600 and
31,900 now use 11,706 bytes each, a 5,960-byte reduction. Reset/read/rewrite,
all body transforms and derived actor draw transforms pass. All 34,052
player rows and the complete controller tape are byte-identical to the
accepted normal full T2 component. This is host/heap evidence, separate
from actual Controller Pak evidence.

The large synthetic probe exercises all four feature bits, nonzero
inventory, swimming state, authored signed zero, legacy dense reads,
canonical rewrite across different buffer capacities, invalid loaded path
counts, semantic NaN rejection and atomic failures. The existing small
snapshot/corruption probe also passes. All 80 tests pass in
`build/n64/diagnostics/t2-sparse-suite-20261119-2.log`. The first suite attempt
used an unset macOS SDK override and failed native links; that failed log
is retained. The corrected run uses the project SDK configuration.

## Actual-ROM evidence

`scripts/n64/t2_pak.sh` uses an existing normal full T2 component's assets
and earned controller tape. Its configured save point is input cursor
26,847 / state row 26,848 in ENDOR: 13,500 points, 15 treasures, two hats,
one death and an attached rope. The writer creates two generations,
resets/loads the newest, checks serialized bytes and every body transform,
and continues to the authored exit. A fresh reader must resume generation
2 through the same remainder. A separate image with one corrupted payload
byte in generation 2 must resume generation 1. Both readers must preserve
the persisted image. A 512-byte unrelated note is checked before and after
every mode. All virtual accessories and ROMs stay in ignored directories.

Private final component: `build/n64/level-runs/t2-sparse-pak-20261119-1`.
The writer passes all 34,052 exact player states, then both fresh readers pass
7,205 exact states through T2DOWN. Two physical records are 11,706 bytes /
46 pages each, feature flags 15, generations 1 and 2. The writer restores
slot B; the corrupted-newest reader selects slot A. Both readers report
rope 0 and preserve their Pak images byte for byte. The original image SHA-256
is `ab4d13a5b70f7d6a2e9e7630999a578a7a9e1c89adc6ff91e153a39ead8f4bcb`.
Each mode verifies the 512-byte unrelated note twice. The two-write and
reset/load operation takes 2,766,891 emulated microseconds in the unprofiled
writer; this is a synchronous save pause, not a continuously rendered interval.

All 38 PNGs are verified: 22 writer captures were visually inspected, fourteen
reader/fallback contents match inspected captures, and both new rope-start
views were inspected. Private image audit:
`build/n64/inventory/t2-sparse-pak-images-20261119-1.json`.
Writer audio: 17,611,264 frames, peak 20,272, RMS 1,541.3867. Newest reader:
4,055,552 frames, peak 16,572, RMS 1,741.8015. Fallback: 4,055,040 frames,
peak 16,572, RMS 1,744.0871. All have zero clips/underruns/cache mismatches;
audited cache samples are 61,440 / 46,080 / 46,080 respectively.

## Temple and media regressions

`build/n64/campaign/t1-t2-sparse-pak-reader-20261119-1` loads the retained
old 13,852-byte Temple generation 1 and completes 2,529 exact player states.
The Pak image remains unchanged at SHA-256
`dc09428cef083b7cf3f4fbfa48ebfdf562ca180b113c4a25b37f2c7badadaceb`.
Its four PNGs match the previously inspected current-HUD reader. Audio:
1,360,384 frames, peak 15,242, RMS 1,856.061, no clips/underruns, 30,720
cache samples audited without mismatch. This is a newly built/current-code
reader against an existing earned save, not a new full Temple writer.

`build/n64/campaign/t1-sparse-controls-20261119-1` passes all four current
controller/Pak-menu/missing-Pak/filesystem ROMs. The filesystem fixture checks
full space, full note table, CRC fallback and repair, generation rotation,
incompatible assets and unrelated-note preservation. Its note data is
synthetic. All nineteen UI images match previously inspected contents; see
`build/n64/inventory/t1-sparse-pak-image-parity-20261119-1.json`. The three
audio-bearing fixtures have zero clips, underruns and cache mismatches.

## Save-inclusive performance and scope

`build/n64/level-runs/t2-sparse-pak-av-20261119-1` builds the current code
with production pipelined rendering, video sync, CoreAudio and allocation
wrappers. It passes 34,052 exact states and completes all 24,002 submitted
frames in 788.809389 emulated seconds: **30.4281368 completed fps**.
Its conservative peak footprint is **5,634,048 bytes**, including retained
trace/AV storage, startup transients and both actual Pak writes/reset/load.
Static end is 645,384 bytes and the stack reservation is 65,536 bytes, not a
measured stack high-water. Two writes and reset/load take 2,818,816 emulated
microseconds. The synchronous pause remains visible: playback is about 1.65
seconds behind at input 27,000 and catches up by 28,000. Later combat ends
about 21 seconds behind the input timeline. Average fps does not remove these
local hitches. Player average/worst are 5.813 / 46.413 ms; draw average/worst
7.846 / 96.553 ms (worst immediately after the save); completion fence
average/worst 0.571 / 6.399 ms.

Exactly four framebuffer waits occur. All four completed PNGs are inspected
and match previously inspected AV contents. Four AI windows each retain
64,000 stereo frames at 31,995 Hz; these are representative windows, not
continuous video. Full-run audio: 25,172,480 frames, peak 15,670, RMS
1,530.4185, zero clips/underruns and 61,440 cache samples without mismatch.
The RDP busy counter is unsupported (0/1); timing is null rather than a false
zero. Coprocessor activity is sampled at 1 ms, with a 1,245 μs maximum gap.
The checkers retain these limits. AV ROM SHA-256:
`eaebf70ade79e480321a7d8f2786a82138b91d6a8010d605bc0df4efa988ea15`.

The normal writer ROM SHA-256 is
`3a1bd08ce0f19c347c2bf96cb7b4c82c21ae41044ad2a28093d049af64ac4a70`;
newest reader `97582ed4c020d84acefcb081bce871cd67365c67ad5f62c652afefa5c03f6fc7`;
fallback `b1f36e88b859c67909218d15868f6333fec75270b7be60e2d2047bed944e46e4`.
The public script gained an explicit feature-flags assertion after the run;
the same assertion was run separately against both retained physical records
and passed. Engine and fixture code are unchanged after their final builds.

Reproduce with an accepted full-T2 component:

```sh
bash scripts/n64/t2_pak.sh <component-label> <fresh-pak-label>
bash scripts/n64/t2_pak_av.sh <component-label> <fresh-av-label>
```

The source assets and their IDs remain unchanged. Prior normal-gameplay
native, Temple AV and seven-ROM/N3 evidence retain their documented scope;
they are not relabeled as new full runs. Codec calls, actual Pak handling and
current media controls have the fresh evidence above. Native motion,
physical hardware and full assembled campaign/bonus coverage retain their
separate status. T2's ordinary live pause-menu save/load flow still needs its
own earned gameplay proof; the earned replay here calls production Pak APIs,
while the menu wiring is covered by the separate synthetic Temple fixture.
