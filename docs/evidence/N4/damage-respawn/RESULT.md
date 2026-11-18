# N4 contact damage, hats and regeneration

Passed on implementation `17aaa6c`; N4 remains partial. Hypothesis: SAT contact penalties and RAT regeneration points
can reproduce native damage and hat/life loss without hard-coded Temple
spawn coordinates. Pass checks: synthetic duplicate-contact/life-cycle
tests, an actual Gog death in host and ares, native respawn/state
comparison, full controller-run parity and baseline regressions.

`gameplay.bin` loads one damaging texture, four damaging skull bodies and
two regeneration zones. HOLLY and FALL's sphere bodies explicitly name
the SKULLSIZ surface; MONTE.SAT supplies its 0.5 health penalty. Native
hazard losses are integer multiples of `0.5 * sim_dt / 10`, supporting a
penalty per contacting physics substep rather than per triangle. The
engine takes the maximum contacting rate per substep, so duplicate
triangles and repeated resolution passes do not multiply damage.

PLACE's flag zone supplies the boss regeneration point and facing.
The native trace loses a hat at tick 24,079, refills Max's health and
preserves Gog's damaged health. Its first warp row exposes the old facing;
the next update exposes the data's DIRECTION. The verifier checks this
settled facing rather than treating the old telemetry yaw as the target.

## First real result

`build/n64/campaign/damage-respawn-first` passed all 25,785 host/ROM state
rows and the native event checker, now including the life change 3 → 2
in PLACE. Max regenerated, retained Gog's damage and finished SEEYA with
12,700 points and two hats. No health or position is injected by the route:
it damages Gog, releases the controls until he takes a hat, then resumes
the fight. Enemies, score, inventory and the stage clock survive respawn.

The first explicit regeneration comparison matches the native spawn
within 5.9e-7 units, full health, checkpoint, score, treasure, hats and
preservation of Gog's damaged health. Its initial facing check correctly
exposed the native one-update telemetry lag; the settled-facing check passed.

Eleven tests passed, including a clearly synthetic C fixture checking
duplicate-triangle damage, regeneration, one hat per death, and a stable
zero-hat game-over state. This fixture is not gameplay evidence.

## Committed-code proof

`bash scripts/n64/temple.sh damage-respawn-proof` passed on `17aaa6c`:
all 25,785 state rows match, including lives/deaths; the native room,
score, kill, life-change and completion checks pass. `regeneration.json`
passes all nine spawn/state checks, including preserving Gog's damage.
Frame 12,113 captures the actual regeneration at tick 24,213. The run
finishes with 12,700 points, two hats and one death. Heap: 3,119,288 bytes;
logic average 6,164 µs / worst 19,445 µs; draw average 8,764 µs / worst
28,813 µs. ROM, converted-input and replay hashes are in the run directory.

`bash scripts/n64/check.sh damage-respawn` passed all seven baseline ROMs,
all seven converted bundles were repeatable, the five N3 routes passed,
and host segments remained 63/125. The tightened campaign checker rejects
the previous run that did not yet include the reference's hat loss
(`build/n64/damage-reject-old-no-life.json`).

Remaining: HUD, audio, Controller Pak saves, interactive pacing/restart
and the animation/AI comparisons listed in earlier evidence.
Contact timing still differs where the N64 controller route waits on
platforms; matching the SAT rate does not imply identical health histories.
All game-bearing inputs, metadata, ROMs, traces and captures stay ignored.
