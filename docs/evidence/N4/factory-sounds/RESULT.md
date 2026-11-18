# Factory sound scheduling and lineage caches

Status: **PASSED for this slice; N4 remains partial.** Engine source `c467ca1` (implementation `8e26db4`),
based on PR #33 (`1a4e7cb`). MacBook Air M2, macOS 27.2.1, ares 148.
ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All game-bearing inputs, converted assets, builds, traces and captures remain
private below ignored `build/`, `local/` and `ref/`.

## Behavior

`MR64FX02` stores a sound factory's chance as an integer, alongside its period,
delay and product lifetime. `factory_clock.c` attempts production on each
strict negative countdown crossing and adds only the period, including catch-up
attempts. Chance zero always produces; positive N gives one chance in N. Each
factory has its own deterministic RNG. This corrects the old period-plus-random
jitter interpretation. The original global RNG sequence is not reproduced.

The countdown freezes while the factory is OFF, its tree is disabled or its
room is unseen. Produced sound voices retain their own game-time lifetime;
expiry stops looping and applies the descriptor fade. Natural sample completion
can finish a voice earlier. All 22 Temple point-sound products have zero local
position/velocity, so their source is the factory frame's position. Playback
continues through the existing codec-separated mixer channels.

Effects track actor generation. A lineage birth closes old owned point and
animation voices, clears object activation caches and pickup history for that
tree, resets descendant factory clocks and animation cue cursors, and restores
health history. A loop first seen outside hearing range now remains ready to
retry as Max approaches; stolen loops can also restart when audible. One-shot
cues retain their activation behavior. No sound state changes game outcomes.

Sound clocks and voices remain transient across load/restart, as the existing
audio policy requires. `MR64SV03` and the particle emitter persistence policy
are unchanged. The effects metadata changes the asset signature, so older
asset-mismatched saves are rejected without touching their notes.

## Native audit

`MONTE_ENTITY_FACTORY_STATE=1` adds read-only ON, period, integer chance and
countdown fields for native factories. Anonymous factory rows can be selected
by `MONTE_ENTITY_ANONYMOUS_ROOM=NGCAVE,ENTERT`. The private key-only route
`local/n64/factory-sound-audit.py` traverses both rooms through the original
menus and stops on entering HOLLY. Original game code and inputs remain intact.

Private `build/n64/ref/factory-sound-native-2` observes all 22 ambient
factories, with the same room/period/chance multiset as the converted data.
Across 31,286 changed countdowns and 34 period wraps, fixed-period prediction
has maximum error 0.000016501 seconds (tolerance 0.00005). This establishes
cadence, not native RNG sequence or PCM identity. Native rebuild passes.
`check_native_factory_clocks.py <native-directory> build/n64/assets/t1`
reproduces the comparison.

The first diagnostic read the integer probability field as float and failed
the metadata comparison. Correcting only that read and rerunning the original
route matches all values; neither original behavior nor converter data changed.

## Portable proofs

```sh
bash scripts/n64/factory.sh guard <fresh-guard-label>
bash scripts/n64/temple.sh <fresh-full-label> n4_factory_sounds
bash scripts/n64/factory.sh gem <fresh-gem-label>
bash scripts/n64/effects.sh <fresh-codec-label> 0
bash scripts/n64/check.sh <fresh-baseline-label>
```

- `factory-sound-full-1` reaches SEEYA at 12,700 with all 25,885 state rows,
  native event order, regeneration, thirteen music requests and fifteen pickup
  cue bindings passing. An independent Python scheduler reconstructs all 32
  attempts, three products and three audible factory cues from actual input dt
  and reported activation windows. Maximum timer error is 0.000000497 seconds.
  It does not assume native audio timing. This initial full run predates the
  nearby-loop retry fix and is superseded by committed results below.
- The first wrapper incorrectly selected AV/profile post-processing for the
  new audit target; gameplay completed, but no profile record existed and that
  collector failed. Target selection is now explicit, and the standalone
  scheduler comparison passes. This failure was not a gameplay mismatch.
- `factory-sound-retry-lineage-1` preserves 1,862 player rows and 132 lifecycle
  records. The torch loop starts at effects tick 601 when it becomes audible;
  the previous build never started it. At replacement tick 1836 (campaign row
  1837), two old voices close, two object caches and one animation cursor reset.
  The newly placed torch is outside hearing range, so its loop is absent and
  correctly ready to retry. The metadata-driven `check_sound_lineage.py`
  validates that state; an earlier check incorrectly required an immediately
  audible restart even at this distant position.
- Thirty-two tests pass, including synthetic fixed-period boundaries, catch-up,
  1-in-N choices, OFF freezing, deterministic reset and invalid-step handling.
  Synthetic fixtures are separate from actual controller/audio evidence.

## Committed full-route result

`campaign/factory-sound-full-committed` passes all 25,885 rows, native room/
score/kill/life order, regeneration, thirteen music requests and fifteen pickup
bindings. SEEYA has 12,700 points and two hats after one death. All 32 actual
attempt records across 22 factories match the independent fixed-period/chance
scheduler: three products, all three audible; timer error below 0.000000497.
Activation windows are those reported by the portable scene, not a claim of
native visibility or random-sequence parity.

Diagnostic logic average/worst is 10.397/83.829 ms, draw 10.707/34.499 ms,
end heap 3,729,176 bytes. Actual AI frames 13,532,160, peak 23,711,
RMS 1683.3861, zero clips/underruns. Effects played 941, stole eleven voices
and rejected none. These are unsynchronized diagnostic statistics; final
integrated AV/performance remains open. The actual ares completion PNG
`frame-12950.png` was inspected. Its ROM SHA-256 is
`3c9fbbf7645e280079257f055cf0dd78c4e101811a7ad0614c61fcfeab413cf2`.

Committed guard proof repeats the 1,862/132 exact gameplay/lifecycle result
and passes the metadata-driven cache reset check. ROM SHA-256:
`b7db77db3a2a7d7e7b3a1e7644c8ead80e4f851627838acb523827027e2e72ac`.
All proof directories retain their source commit, converter/build logs,
full input/asset/ROM hash lists, ares configuration/result, PNGs, counters
and comparison JSONs. None of these game-bearing outputs is published.

## Final regressions

The committed gem proof preserves all 15,524 player rows and 522 lifecycle
records, collecting the zero-launch physical gem at 5,700. Its generation-one
birth resets the pickup cache without inventing a previous voice or cursor.
ROM SHA-256:
`4201a3bba5b8d22c4b9764ed77878fc03290c6e2c39dbc4d7f8ad90400ec988e`.

The explicitly synthetic `factory-sound-codec-regression` captures JUMP2.WAV
through actual AI output. Correlation is 0.999314, SNR 28.562 dB, delay minus
one sample and tail peak zero; waveform and audio counters pass. It tests the
shared playback/codec path, not native factory PCM identity.

All seven `factory-sound-baseline` ROMs pass; N3 routes remain 5/5 and host
63/125. Thirteen asset bundles, music and effects convert repeatably. The short
N4 walk averages 16.780 ms, with a 41.282-ms outlier and 3,055,680-byte end heap.
Thirty-two tests pass. Both dependency trees remain untouched.

Native audit inputs: entities SHA-256
`8a6a45944066982c467ab4022d8ba0d8dd3aa8f33d0e53785403771ef599581b`,
campaign SHA-256
`bd812e2cb6af765525163f46311b5276a3ad928f2cbfb8b1ac443cd05a90267d`.

## Remaining N4 work

Native body-depth death rendering, AI selection/damage phase review,
current-room/neighbour residency, secondary emulators, final integrated
AV/performance, Pak/reboot and restart gates remain. N5 needs new authorization.
