# Invisible solid bodies and Turtle support

The converter now retains authored invisible collision meshes. It previously
handled `BODY_VISIBLE false` like a dummy body: a leaf was dropped, or a parent
became an empty frame. Cat Caves therefore lost the turtles' hidden collision
shells even though their visible swimming meshes intentionally do not collide.

## Change

Visible and invisible uses of a mesh have separate converted model entries.
Invisible solids retain collision triangles, hierarchy, placement, scale,
intrinsic frame and path, but contain no draw batches. Meshless frames and
noncolliding invisible leaves retain their existing handling. Invisible sphere
colliders also retain their authored sphere. No room-specific support, position
snap or physics adjustment is added. Converted instance/event bindings and save
asset identities are regenerated together; this is not an owner save promotion.

The complete portable Cat controller now waits for observed boarding poses
through the turtle pool instead of absolute native timestamps. Native timing
recordings remain inputs: the complete native trace supplies the later steps after the old short
trace ends. The native controller and first-key-only route are unchanged.
Spikes' reused fight helper now also binds its required default fight-limits
method, restoring fresh adaptive execution after the earlier helper refactor.

## Verification

Private root: `build/n64/diagnostics/cat-lava-20261122-1` in worktree
`temple-seam-20261120-1`.

- All **162 host tests pass** after the final source changes (28.459 seconds). Three focused tests cover hidden
  solid geometry, zero visible batches, parent/path/scale preservation, shared
  visible/hidden meshes in either order, invisible nonsolids and sphere collision.
  The strengthened parent-path assertions also pass independently.
- Cat's authored hidden SHCOL child resolves `BODY_COLLIDE true`. The previous
  conversion omitted SHCOL entirely. An observed platform-arrival experiment
  still fell through before the fix; with the same inputs it lands and rides.
- Actual `hidden-collision-cat-ares-1` retains **8,501 exact host/ROM states**,
  including the first-turtle landing and more than nine seconds of riding.
  The final state is TURTLE, **6,600 points / three lives / no deaths / 50% health**.
  **4,886 completed frames / 28.468150 fps / 5,998,592 bytes**: memory and audio/
  residency pass; the 30-fps requirement fails. This prefix is not a full-level
  completion. Strict AV extraction still rejects its silent opening. All four
  raw framebuffer images were inspected, including the room view during the ride.
- The public complete-route controller reproduces all 8,501 states and input
  bytes of the private successful first-ride diagnostic. Host reset/restores at
  **6000, 8050 and 8400** retain all states/inputs exactly, including moving support.
  Snapshots are **13,295–13,297 bytes**; no new actual Pak write is claimed.
- Repeated Cat conversion is byte-identical across all 23 binary bundles.
  All three profiles retain their exact texture ordering and PNG bytes.
- Temple retains all **26,196** prior host states exactly. Spikes retains its
  prior trajectory until tick 27,249, where the restored SPOKCOLL collision first
  affects movement. A fresh ordinary route completes T2DOWN with **17,000 points,
  21 treasures and two lives**, rather than the previous 18,000/22/two. The extra
  optional skull-arena treasure is not collected on this trajectory. This is
  a changed route, not identical gameplay evidence.

- Actual `hidden-collision-temple-ares-1` completes with **26,196 exact states /
  13,316 completed frames / 30.680465 fps / 7,235,584 bytes**. Profile, audio,
  residency and four AV windows pass; all four images were inspected. Native
  event order matches all 28 room transitions, 14 score changes, four kills and
  the expected life change, using `build/native/temple-complete-03`.

- Actual `hidden-collision-spikes-ares-1` completes with **33,053 exact states /
  23,502 completed frames / 30.939603 fps / 6,322,176 bytes**. Profile, audio,
  residency, all four AV windows and all 55 enemy-health observations pass,
  including 50 required health changes. All four images were inspected.

- Actual `hidden-collision-cat-recovery-ares-1` matches **14,925 host states /
  10,082 completed frames**, covering the full turtle pool, final bounce, CPKING,
  second key, hatch, pipe, DWT death, earned CPPUSHZ respawn and return to BUNCHALZ.
  It ends at the failed lower-rope approach with **12,700 points / two lives /
  one death / six treasures / 5% health**. All four raw PNGs were inspected.
  Audio/residency pass; **31.251252 fps / 6,330,368 bytes** pass their scoped
  average/memory checks. The full profile still fails completion/minimum-frame
  gates, and strict AV extraction rejects the silent opening. The shorter
  first-ride run's 28.468150 fps and local hitches remain unresolved: the longer
  average does not establish sustained performance or full Cat acceptance.
  Worst measured draw/player sections are **45.898 / 31.611 ms**.

The built shorter BUNCHALZ-entry ROM was not executed; this longer run replaces
that queued check and retains the later failure and checkpoint recovery.

## Continuing progression

Observed-phase controls cross the full turtle pool and its final bounce in host
simulation. The next keyholder is defeated, but the controller initially ignores
his generated key because passive pickups have `active=0` and `enabled=1`.
Like the first-key route, the second-key filter now uses enabled state with the
native active-state fallback. The host collects that key, opens the hatch,
passes through CPPIPEZ and reaches BUNCHALZ: **13,101 states / 12,200 points /
three lives / five treasures / 10% health**. Host restores at 10550, 12100 and
12700 retain all states and inputs exactly (13,293–13,295 bytes).

The continuing attempt dies to DWT at BUNCHALZ and respawns at the earned
CPPUSHZ checkpoint with the second hatch still open. That failure is retained;
a separate recovery diagnostic uses the earned checkpoint, retained hatch and
ordinary swimming inputs. It reaches BUNCHALZ again and stops at the lower rope.
The longer N64 attempt includes that failure, rather than ending before death.

A precise private approach to the lower rope also reaches the upper rope and
wind key in host simulation. Its upper exit jump misses the ledge. The native
trace keeps climbing briefly after input release (stopping at 39.63048), while
the current fixed-speed vertical controller stops immediately (39.19452 on this
route). A separate no-input numerical diagnostic using the authored damping
tracks 50 native samples within 0.000313 units and predicts the roughly 0.402-unit
residual climb. This identifies a next physics investigation; the engine and
landing criterion have not been altered. Those further host observations do not
prove complete Cat acceptance or native timing/combat parity.

Candidate 23 and existing owner saves are unchanged. Full N5 remains open with
**2/9** completed defaults. Cat performance, further progression, broader native
fidelity and separate secondary-emulator/physical-hardware evidence remain open.
