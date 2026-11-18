# Missing death-animation definition

Status: **PASSED slice; N4 remains partial.** Engine source `3e40560`, based
on main `01c7ef7`; MacBook Air M2, macOS 27.2.1, ares 148, pinned SDKs.
The player's ISO hash remains
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All native observations, assets, builds, ROMs and captures stay ignored.

Native `animation-temple-1` observations show both eagles continuing BALOUCH
for twenty callbacks after health reaches zero. Neither controller defines a
DEATH animation. The portable missing-role path previously cleared the clip,
so the remaining actor drew its rest pose. It now preserves the current valid
definition, clip, role, pulse and selection revision while advancing its clock.
An authored DEATH definition still selects normally; absence of a previous
valid definition preserves the previous pose/absence. Other missing roles
retain their existing behavior. No original/generated source was copied.

`check_death_retention.py` runs each native final HIT/remaining-lifetime clock
through both actual eagle bindings. Forty-one callbacks per observation match
within 0.000001 frame, including all twenty death callbacks. Clip, definition
and revision remain stable. This is a response fixture using native clip/dt
observations, not injected gameplay or a claim of identical AI trajectories.
The existing KIP sampler/native-joint evidence remains applicable.

Actual `undefined-death-temple` completes the full controller route in ares:
26,421 exact states, maximum position error zero, 28 native room transitions,
14 score changes/four kills and the PLACE hat loss. SEEYA finishes at 12,700,
eight treasures, two hats and one death. All 76 combat records remain exact
(35 receipts, 33 applications, eight ignored hits). The route input retains
SHA-256 `83e42b6e7d05616462f957a0dc46ea17b9079bd424cf00d645d9fcca574fa1c5`.

The expanded draw proof covers **390 actual RSP-bound matrices**, including
three early views per eagle and three per walking death; maximum host/ROM
component error is zero. All twelve death images are present. The six eagle
views were visually inspected: the pose advances through the death lifetime.
These are inspection-camera changes only. The native clock response and actual
portable draw-matrix checks are separate proofs; native screen pixels and AI
paths are not claimed identical.

Forty-four synthetic/host tests pass, including HIT to undefined DEATH,
authored DEATH, no previous selection, existing finite/loop/cue behavior and
cache/contact/profile gates. Fifteen SV05 host save/reset/load checkpoints
retain the whole replay, all joints and draw frames exactly (13,462 bytes),
including six eagle death ticks. Input bytes stay identical. No save-format
change is needed. Full replay residency, regeneration, music/effect order and
audio-counter gates pass.

The cached PCM audit limit now initializes after mixer granularity is final,
so its startup window covers two complete final-ring rotations. This extends
the diagnostic comparison only; mixed samples and AI buffers are unchanged.
The full replay audits 30,720 values with zero mismatches (26,423 buffers,
zero clipping/starvation). Final integrated AV measures this
final source separately; the previous residency timing is not relabelled.

Reproduce in the SDK/private-Python environment from N64_RESUME:

```sh
python3 -m unittest discover -s tests
clang -std=c11 -O2 -ffp-contract=off -Wall -Werror -In64/engine \
  n64/host/animprog_probe.c n64/engine/animation.c -o build/n64/animprog_probe -lm
python3 n64/tools/check_death_retention.py build/n64/ref/animation-temple-1 \
  build/n64/assets/t1 build/n64/animprog_probe
bash scripts/n64/temple.sh <fresh-label> n4_depth_temple
```

Native AI navigation/orbits/role selection and Max limb contact/recoil remain
approximate as recorded in N64_ACTORS and the strike evidence. This correction
addresses the concrete missing-role mismatch. Final actual SV05 Pak/reboot,
controls/restart, secondary checks and integrated AV/completion audit remain.
N5 needs Chris's new go-ahead.
