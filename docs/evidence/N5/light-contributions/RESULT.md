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

## Cat Caves audio before and after landing

The original retail Mac run entered SEEYA and fell without controller input. The first run stopped at 2.137 stage seconds while still in SEEYA. All 269,731 stereo frames, including startup, were silent. A second run continued through the landing to 3.552 stage seconds in DWAYZ. Its 322,178 native frames included audible samples with peak 14,840. Both mixer captures were stereo 16-bit PCM at 48 kHz. The differing startup durations make the stage and final room the alignment markers.

A fresh 8 MiB Gopher64 cartridge ran nine seconds of neutral input from the ordinary Cat entrance. All 564 states matched the portable host. Its opening two-second AI capture was silent. The next three windows started at 2.224, 4.480 and 6.736 stage seconds and had peaks of 17,154, 6,876 and 6,172. The game emitted its landing cue at logic tick 165. All four windows had 64,000 stereo frames and zero clipped samples.

The normal Cat prefix and complete ares receipts also pass the retail-informed AV check. Each opening is silent from tick 1, frame 0, audio sample 0. Each following window has sound and its matching framebuffer. The check rejects noise at the opening and silence later. Other levels retain their original audible-opening requirement. Cat’s slow gameplay intervals and physical listening still need work.

To reproduce the retail pair, run the original feedback driver twice with separate fresh directories under build/. Set `CAT_OPEN_SECONDS` to 2.1 and 3.5 in turn and `RECOMP_HOST_AUDIO_CAPTURE` to the absolute path of audio.wav inside that run directory. Use `--route scripts/fixtures/cat_opening_audio.py --guest-args='-wrec.wpr rec' --entity-ids PLAYER --seconds 30 --frame-every 600 --close-on-stop`. Pass the two directories to `n64/tools/av_log.py LOG OUTPUT --cat-opening-reference QUIET_RUN LANDED_RUN`. The cat-opening-audio worktree keeps the Gopher64 capture and both ares rechecks at `build/open/`.
