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

The host segment check remains 63/125 under shared math. Full baseline
regressions and the reproducible `scripts/n64/temple.sh` proof are in
progress. Screenshots, ROMs, input replays and logs stay ignored.

Input ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
No animation, damage, death, sound or save claim follows from this replay.
