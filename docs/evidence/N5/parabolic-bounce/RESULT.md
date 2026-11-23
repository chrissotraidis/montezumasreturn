# Parabolic bounce paths

Bounce paths now use the native periodic parabolic arc instead of the accepted
sine approximation. The ordinary Cat Caves route crosses the fling cart,
collects all three keys, opens the main door and reaches the balloon shelf on
N64. The balloon handle still fails: its movable parent is not yet simulated.
This does not establish Cat or full-campaign completion.

## Motion and native evidence

Each turn starts and ends at zero displacement, reaches the authored amplitude
at pi, and passes three quarters of that amplitude at pi/2 and 3pi/2. Phase
wraps positively for negative motion. The axis is normalized and amplitude
remains in world units, independent of the object's rendering scale. Path
timing, direction messages and existing snapshot fields remain unchanged.
No asset conversion or schema change is required.

The actual C runtime follows **108 native cart displacements within 0.000211
units**, against a 0.0003-unit tolerance. The earlier sine model differs by
up to 0.738 units in the same measured window. This is a local displacement
comparison using the source path parameters and native input deltas, not full
scene or contact parity. Read-only native inspection and all original-derived
files remain private; no original code is copied into the portable engine.

Private root: `build/n64/diagnostics/cat-lava-20261122-1`, in the isolated
`temple-seam-20261120-1` worktree. The source inventory contains nineteen Cat,
six Temple and eighteen Spikes bounce slots. Static asset bundles and texture
bytes remain unchanged; each staged controller recording is fresh.

## Ordinary input routes

The previous Temple fixed recording and Spikes approach no longer work with
the corrected motion; their failures are preserved. Fresh ordinary controllers
retain the existing landing checks. Cat uses land punches for CPKING, maintains
its deck offset while the wind platforms align and controls the west exit jump.
The native Cat base fixture keeps its original controls through small hooks.
The public portable Cat route exactly reproduces the tested private route's
25,094 states and controller input bytes.

Temple now steers onto the middle skull's centre and centres its Waterway plank
approach before boarding. Its regeneration check records Gog's last pre-death
health and examines the first respawn row, including a natural death before the
planned damage threshold. It does not keep attacking after that respawn before
checking the refill. The host completion passes native room, score, kill and
life-change order against `build/native/temple-complete-03`.

Spikes waits on the safe ledge until the first rotating pad opens north. Optional
`MR64_ENTITY_FRAMES=1` supplies read-only body basis observations to the host
controller. The observer retains all 12,416 states of the failing input replay
exactly, and default telemetry is unchanged. The fresh host completion earns
16,500 points and twenty treasures with three lives and no deaths; it does not inherit the
earlier route's extra pearl. Both public shared-level controllers reproduce
their successful private recordings byte for byte.

## Focused and restore checks

All **168 host tests pass** (29.356 seconds). The synthetic bounce checks cover
quarter points, peak/endpoints, negative and repeated turns, axis normalization,
two rendering scales, forward/backward stepping and negative amplitude. Actual
N64 `parabolic-probe-ares-1` reports
`MR64 DONE ok parabolic bounce paths frames=0`.

Six host save/reset/restores retain every state and controller input exactly:
Cat ticks 13,970 / 14,040 / 14,120 preserve the full 25,094-state prefix;
Temple ticks 9,300 / 9,500 / 10,800 preserve the full 26,526-state completion.
Snapshots use 13,329 / 13,311 / 13,311 and 12,822 / 12,822 / 12,816 bytes.
These are host restores, not new Controller Pak evidence. Existing owner save
profiles are preserved.

## Actual Cat continuation

`parabolic-cat-ares-1` retains **25,094 exact host/ROM states / 17,902 completed
frames / 31.246222 fps / 6,891,520 bytes**. Audio and residency pass. All four
actual PNGs were inspected; the final view shows the balloon shelf. The prefix
ends with 24,900 points, twenty-five treasures, two lives, one death and 30%
health. Full-level/profile completion and the strict silent-opening AV check
remain unpassed. A passing prefix average does not close local hitches or
sustained performance.

## Actual shared-level regressions

`parabolic-temple-ares-1` completes with **26,526 exact host/ROM states / 13,484
completed frames / 30.601093 fps / 7,227,392 bytes**. Profile, audio, residency
and all four AV windows pass. Native event order passes: the sequence of 28
rooms, fourteen score changes, four kills and the life change. All four PNGs
were inspected. The finish retains 12,700 points, eight treasures and two lives.

`parabolic-spikes-ares-1` completes with **34,836 exact states / 24,394 completed
frames / 30.971064 fps / 6,408,192 bytes**. Profile, audio, residency, all four AV
windows and all 54 enemy-health observations pass, including all 49 required
health changes. All four PNGs were inspected. The finish has 16,500 points,
twenty treasures, three lives and no deaths. This is a fresh adaptive completion;
the earlier failed timings remain failures. Neither run establishes sustained
30 fps, every local hitch, or full native trajectory/health parity.

## Remaining behavior and reproduction

The native balloon parent rises about 1.408 units before the first handle
capture. The current null-controller movable is exported as a static body,
leaving the rope too low. The existing passive movable controller can be reused,
but conversion scope and force-zone integration require native checks. No
position snap or expanded rope capture radius is used. BALLYUP's unsupported
axis-radial force and the portable horizontal-rope telemetry distinction remain
separate follow-ups.

Use the pinned SDK/Python setup in [the resume plan](../../../N64_RESUME.md).
Rebuild `scripts/n64/sim.sh`, run the public Cat route with the full native
`cat-earned-complete-02` timing trace and named KEY/BLOWACT/BLOW2UP/door/balloon
observations, then read its final failure reason. Temple uses the fresh
`fixtures.temple_n64` route without the old fixed opening. Spikes uses
`fixtures.spikes_n64_combat_recovery` with `MR64_ENTITY_FRAMES=1` and its named
body observations. Build fresh ROMs and serialize ares runs. A controlled fixture
failure with process exit zero is not completion evidence.

Candidate 23 is unchanged. Full N5 remains open with **2/9** completed defaults,
including the assembled campaign and ending, remaining levels/bonuses, Pak/UI,
full resource/local performance gates and separate secondary/hardware evidence.
