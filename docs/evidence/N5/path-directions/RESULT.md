# Authored path directions and reversal

Cat Caves' fling cart previously stayed at its initial path limit even after
the ordinary launch trigger fired. Conversion omitted its authored backward
direction and treated `dir_reverse` as an absolute backward command. Paths now
start in their authored direction, and reversal negates their current direction.
The cart moves and launches Max through ordinary controller input. Its later
landing still fails, so this is a component fix, not Cat completion.

## Implementation and native reference

The converter retains initial direction in an unused path flag. Missing
direction remains forward; both singular and plural direction spellings are
accepted. Unknown or malformed explicit values fail conversion. Ordinary and
conveyor paths retain direction independently of the conveyor rotation flag.
Initialization, level reset and event-tree reset restore authored direction.
The new reverse message toggles each nested path; forward/backward messages
remain absolute. The existing snapshot direction fields need no extension.
Changed asset IDs distinguish the rebuilt bundles from earlier assets.

Read-only native inspection distinguishes forward, backward and reverse and
confirms that reverse multiplies the current direction by minus one. A fresh
native ordinary-input replay, `cart-native-poses-1`, completes the cart crossing
and boards the low south wind platform with 16,300 points and thirteen treasures.
Its observed fling cart moves over 13 units rather than remaining at its limit.

The same replay supplies a separate bounce diagnostic: a parabolic arc matches
108 native cart-position samples within **0.000135 units**; the existing sine
approximation differs by up to **0.738 units**. That approximation remains in
production here. The first private parabolic experiment times out in the earlier
CPPUSHZ boss encounter. Follow-up ordinary punch and moving-platform controls
reach the balloon shelf with all three keys and 24,900 points in the host, then
fail the balloon capture. These experiments remain separate from this accepted
direction-only change; they are not N64 or complete-level evidence.

All private artifacts below are under
`build/n64/diagnostics/cat-lava-20261122-1` in the isolated
`temple-seam-20261120-1` worktree. Original-derived inspection, native binaries,
assets, traces, captures and ROMs remain ignored. No original code is copied
into the portable engine.

## Focused checks

The synthetic probe exercises mixed nested directions, repeated reversals,
absolute commands, legacy defaults, and both reset paths. A backward angular
path clamped at its starting limit moves away from that limit after reversal.
Conversion checks cover nested paths, spelling, invalid values, conveyor flags
and distinct forward/backward/reverse wire messages.

All **167 host tests pass** (30.668 seconds). The final actual N64 synthetic
probe, `path-direction-probe-ares-2`, reports
`MR64 DONE ok path direction semantics frames=0`.

Only Cat's objects/events/save ID and Temple/Spikes' events/save IDs change in
the fresh converted bundles. Texture order and every texture PNG remain exact.
Three host save/reset/restores at ticks 16,259, 16,300 and 16,401 retain all
**16,976 states and controller inputs exactly**, including the cart launch.
Snapshots use 13,311 / 13,311 / 13,291 bytes. These are host restores, not new
Controller Pak evidence.

Temple's complete host replay remains byte identical to PR100. Spikes' old
fixed recording diverges at a reversing platform and no longer completes;
the fresh `fixtures.spikes_n64_combat_recovery` adaptive controller completes
normally with **33,043 states**, 17,000 points, twenty-one treasures and two
lives. The old recording failure is retained separately.

## Actual Cat component

`path-direction-cat-ares-1` retains **16,976 exact host/ROM states / 11,621
completed frames / 31.253103 fps / 6,457,344 bytes**. Audio and residency pass.
All four actual PNGs were inspected. The run ends at CHURLZ with 15,800 points,
twelve treasures, two lives and one death. Its final view is against a wall
after the failed landing; it does not prove a clean crossing. Full-level
completion and the strict silent-opening AV check remain unpassed. The
full-prefix average does not close local hitches or sustained performance.

## Actual Temple regression

`path-direction-temple-ares-1` completes with **26,196 exact host/ROM states /
13,316 completed frames / 30.564730 fps / 7,215,104 bytes**. Profile, audio,
residency and all four AV windows pass. Native event order passes against
`build/native/temple-complete-03`: the sequence of 28 rooms, fourteen score changes,
four kills and the life change. All four images were inspected and are byte
identical to the corresponding PR100 captures.

## Actual Spikes regression

`path-direction-spikes-ares-1` completes with **33,043 exact host/ROM states /
23,496 completed frames / 30.940202 fps / 6,322,176 bytes**. Profile, audio,
residency, all four AV windows and all 55 enemy-health observations pass,
including all fifty required health changes. All four images were inspected.
This is the fresh adaptive completion; the failed older fixed recording remains
preserved rather than relabelled.

## Reproduce

Use the pinned Python/SDK environment in [the resume plan](../../../N64_RESUME.md).
Run `python -m unittest discover -s tests`, build `n5_path_direction.z64` through
`scripts/n64/build.sh`, and boot that ROM with `scripts/n64/run_ares.py`.
Reconvert each affected archive before integrated checks; old event bundles
still contain the earlier absolute-backward message.

For Cat, stage REC with scene and flat room lighting, rebuild the host simulator,
and run `fixtures.cat_caves_n64_complete` with the complete native timing trace
at `build/native/cat-earned-complete-02/campaign.csv`, first-room start, and
CRUNCH/PREVENT entity observations. Inspect the fixture's final reason: its
controlled failure/process exit zero does not mean level completion.

Candidate 23 is unchanged. Full N5 remains open with **2/9** completed defaults,
including the assembled campaign, other levels/bonuses, full resource and local
performance gates, Pak/UI/ending coverage and separate hardware evidence.
