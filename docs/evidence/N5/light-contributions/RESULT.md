# Exact reuse of unchanged light contributions

Status: **Scoped implementation verified in ares. Full performance and native
fidelity remain open.**
Full N5 remains open with 3/9 normal-start default exits. Candidate 23 is unchanged.

## Change

A room previously recomputed every source at every vertex whenever any selected
light changed. Immutable room vertices/materials now retain eight scalar
contributions per vertex. Complete source-byte comparison identifies changed
ordered slots; new/replaced slots recompute. The shader preserves each original
source calculation, signed response, float-addition order and palette conversion.
Only a previously successful contribution with unchanged inputs can be reused.
Invalid shader calls preserve both the cache and output. Lights retain their
authored updates and ordering.

The CPU cache is allocated only for the existing room-lighting path. Cat's
allocation is 172,032 bytes. Room data and material frames remain immutable;
these are derived render values, not new snapshot fields or converted assets.
The uncached public shader contracts remain available.

## Evidence so far

- All 177 host tests pass (`light-contributions-all-tests-2.log`). The new
  synthetic probe covers 2,000 cases across all five source kinds, changed
  sources, geometry, order/count, signed responses, repeated reuse and late
  invalid-input rejection. The actual MIPS probe passes in ares
  (`light-contributions-probe-ares-1`, zero displayed frames).
- A separate compilation of the unmodified shader from merged commit
  `881686dec68cf94a8fc70f4a8cd09ba472167687` matches 10,000 seeded cases exactly,
  including success and RGBA (`light-contributions-differential-1.json`).
- Actual Cat prefix: **27,859 exact states, 18,102 completed frames,
  30.371881 fps, 7,141,376 bytes**. Baseline: 29.779292 fps / 6,973,440 bytes.
  Profile, audio counters, residency and all 140 enemy-health receipts pass.
- Actual full Cat: **35,886 exact states, 22,119 completed frames,
  30.716262 fps, 7,546,880 bytes**. Baseline: 30.428347 fps / 7,346,176 bytes.
  Profile, audio counters, residency and all 199 health receipts pass. The
  ordinary route reaches the authored exit with 45,900 points and two lives.
- Actual Temple: **26,526 exact states, 13,484 completed frames,
  30.308880 fps, 7,493,632 bytes**. All profile/audio/residency/strict AV gates
  pass. Its average is slightly slower than the 30.565051-fps baseline and its
  worst draw increases from 40.786 to 41.725 ms; this is not a speedup on every
  route. A fresh `check_native_event_order.py` comparison passes all 28 room
  visits, 14 score changes, four selected deaths, PLACE's 3-to-2 life change
  and completion against `build/native/temple-complete-03`. The tool has four
  tests for missing, ambiguous, nonfinite and mismatched evidence.
- Actual Spikes: **34,836 exact states, 24,394 completed frames,
  30.923829 fps, 6,408,192 bytes**. All profile/audio/residency/strict AV gates
  and 54 health receipts pass. Its baseline averages 30.961069 fps.
- All sixteen raw PNGs from the Cat prefix/full, Temple and Spikes runs were individually inspected
  and are byte-identical to their corresponding accepted baseline captures.
  This is scoped framebuffer evidence, not continuous whole-scene native parity.

## Open gates

The strict AV verifier still fails Cat's silent opening; this was not waived.
The measured prefix windows improve from 18.717115 to 19.996842 fps and from
20.380533 to 21.742005 fps, but remain below 30 fps. Passing route averages
therefore do not close sustained/local-hitch requirements. Native AI/contact/
lighting approximations, hardware, other campaign routes and full N5 remain open.

All scoped regressions pass. Source review and all four DFS asset-payload
comparisons pass; the game assets remain byte-identical to the baselines.
Private artifacts are under
`build/n64/diagnostics/cat-lava-20261122-1/`, with `light-contributions-cat-prefix-*`
and `light-contributions-cat-complete-*` reports. Actual measured timing includes
completed submitted frames and recorder-inclusive memory; it is ares evidence.
