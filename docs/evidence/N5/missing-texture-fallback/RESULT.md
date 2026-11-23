# Missing texture fallback

Missing texture names now select the first source texture-table resource, matching
observed native lookup behavior. Explicit `NULL` remains untextured. This fixes
the solid black skull limbs in the matched Spikes arena capture.

## Implementation and native evidence

A read-only observation of a fresh native T2 start identifies texture slot zero
as ASTON128, matching source TXL insertion order. The missing G-series limb maps
are absent from T2. The converter previously returned NO_TEXTURE, exposing the
authored black surface color. It now aliases unknown names to the first source
resource's actual converted index. Converted images use first-use order, so
converted index zero is not assumed to equal source slot zero. Existing standalone
3DF resolution retains precedence. An empty source table fails explicitly.
No replacement artwork, borrowed level textures or runtime changes are involved.
Original-derived inspection output remains private.

## Verification

Private evidence root: `build/n64/diagnostics/cat-lava-20261122-1` in the isolated
`temple-seam-20261120-1` worktree.

- All **159 host tests pass**, including four focused fallback tests covering
  source versus converted ordering, shared aliases, explicit NULL, standalone
  precedence and absent-table failure.
- Temple's 19 binary bundles and rebuilt ROM are **byte-for-byte identical** to
  the verified PR97 baseline. Its existing actual ares run remains the evidence;
  no new Temple execution is claimed.
- Only Spikes objects/save identity and Cat room materials/level/save identity
  change. All three profiles retain exactly the same texture ordering and PNGs.
- `texture-fallback-spikes-ares-1` completes normally: **33,065 exact host/ROM
  states / 23,509 completed frames / 30.943807 fps / 6,318,080 bytes**. Profile,
  audio, residency and all four AV windows pass. All 55 enemy-health observations
  match, including 50 required changes. All four actual PNGs were inspected.
- The before/after `frame-22667.png` captures use identical inputs and pose:
  black limbs now show the existing ASTON128 texture. This proves the specific
  fallback correction, not complete visual parity. Native pose and lighting
  differ from this capture.

- `texture-fallback-cat-ares-1` retains **7,129 exact host/ROM states**, returns
  CKWHALLZ with **6,600 points / three lives / no deaths / 50% health**, and
  passes audio/residency. All four raw PNGs were inspected. **3,826 completed
  frames / 28.450730 fps / 5,912,576 bytes** still fail the 30-fps gate.
  The full-level profile remains incomplete; strict AV extraction rejects the
  silent opening. These expected open gates are not relaxed or reported green.

## Next progression diagnostic

The previous Cat timing source stops at tick 7005, before Turtle, and then the
harness uses its default 16-ms step. The complete native trace has identical
`sim_dt` values for all 7,006 shared rows and supplies the later timing. With that
complete trace, the unchanged ordinary controller reaches and establishes itself
on the first shelf (27.827 high at stage 134.47 seconds). Its subsequent timed
jump misses the first moving turtle, reaching height 25.993 near z282.996 at
143.02 seconds. This is host diagnostic evidence, not N64 completion or proof
of a physics fault. Inspect platform phase/support before changing the engine.
The failed setup runs (missing replay argument, then omitted CRUNCH observation)
are retained separately from the corrected diagnostic.

Full Cat completion, broader rendering fidelity, local hitches, owner acceptance
and full N5 remain open.
Candidate 23 is unchanged; **2/9** default levels are completed. No physical
hardware or secondary-emulator claim is added.
