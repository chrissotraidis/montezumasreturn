# N4 integration: full Temple controller replay in ares

Interim: the ROM has finished Temple, but N4 remains open for animation,
damage/death, HUD, audio, Controller Pak saves and secondary emulators.

Hypothesis: the host's controller actions can finish Temple in the ROM
without injecting positions or outcomes, provided both targets use the
same floating-point operations. The integration loads actors, portals,
pickups and ropes and connects checkpoint/wake/complete events. Live actor
poses are used for drawing; collected pickups and defeated actors vanish.

## Failed approach and correction

The first open-loop replay, using the previous target-specific math,
diverged by more than 0.25 units at tick 1,481 and missed the entrance
buttons. It was stopped after the failure was established. Private log:
`build/n64/runs/rom-actors-open-loop/log.txt`.

The engine now shares single-precision sine/cosine, atan2 and remainder
operations across host and ROM and disables fused operations. The sine
and atan2 approximations come from the pinned Unlicense libdragon, not
from the original game. The controller route centres its eye-gate
approach and uses held jumps through the moving panel; a one-second wait
and short repeated jumps failed to pass it. Movement remains governed by
the normal collision and controller code.

## First full result

`build/n64/runs/rom-actors-shared-math` finished in ares 148:

- 25,457 controller ticks, followed by state row 25,458;
- SEEYA, state 4, checkpoint reached, 12,700 points;
- all 25,458 rows match the host at six-decimal precision, including
  position, facing, pitch, room, score, health, treasure and stage clock;
- native event check passes all 28 room transitions, 14 score changes,
  and kills EAGLEX2 → EAGLEX1 → WATGEO → GOG;
- 7 actors, 98 pickups, 14 ropes; heap used 2,793,832 bytes;
- logic average 6,235 µs, worst 18,766 µs. This first run's draw worst
  includes framebuffer transmission; the measurement was corrected for
  the reproducible proof below.

The host segment check remains 63/125 under shared math. The full baseline
`bash scripts/n64/check.sh rom-actors` passed every baseline ROM, five N3
routes and 63/125 host segments. The reproducible driver passed
`bash scripts/n64/temple.sh rom-actors-proof`, including complete parity and
native event ordering. Its corrected draw timing was 7,538 µs average and
23,186 µs worst. A second capture run on committed implementation
`102b61c` passed as `rom-actors-captures`, recording living actors at their
first hit rather than relying on post-kill score captures. It again
matched all 25,458 rows and native event ordering: 2,793,888 bytes heap,
6,211 µs average / 18,396 µs worst logic, and 7,593 µs average / 23,585 µs
worst draw. The ROM is 1,327,104 bytes. `hashes.txt` records the exact
converted inputs and ROM. Bird, George and Gog hit captures are frames
1,900, 5,390 and 11,844; completion is frame 12,737.

These are live positions with unanimated rest meshes. Gog is in a rest
pose and George's mesh is visibly unposed/inverted. Rendering fidelity is
not accepted until KIP playback corrects the poses. Frame timings here
also do not yet separate RSP/RDP time or establish interactive pacing.

Reproduce in the environment documented in N64_RESUME:

```sh
bash scripts/n64/check.sh <fresh-baseline-label>
bash scripts/n64/temple.sh <fresh-campaign-label>
```

The campaign directory records the commit/worktree state, hashes of the
converted inputs, controller replay and ROM, build log, ares result and
screenshots, host/ROM CSVs, exact-state parity, and native event results.
Screenshots, ROMs, input replays and logs stay ignored.

Input ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
No animation, damage, death, sound or save claim follows from this replay.
