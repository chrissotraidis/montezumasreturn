# Original movement model (N3 notes)

## Contact health (N4)

`gameplay.bin` attaches MONTE.SAT/TSM texture penalties and each sphere
body's `BODY_SPHERE_COLLIDE_SURFACE` rate to the collision queries. The
maximum touching rate is applied once per physics substep. In the native
HOLLY/FALL trace, health losses are integer multiples of SKULLSIZ's
0.5 × tick duration / 10. Duplicate triangles and repeated resolution
passes must not multiply that rate; the synthetic C lifecycle test checks
this, separately from actual gameplay evidence.

The retail landing check at `0x00455df5` measures the increase in vertical velocity at contact. Its soft, medium and hard cue thresholds are strictly above 3, 7 and 10 units/s. Above 10 the ordinary damaging landing subtracts 0.01 times that velocity change from health. Above 13 the original also enters locomotion mode 6 and plays the dizzy cue. At Cat Caves tick 6,068 the native lower-cave floor landing reduced health by 0.139188 and entered mode 6. The signed-material N64 candidate reproduces that damage. Earlier conversions omit it. [Original lower-cave reference](evidence/N5/live-campaign-chain/RESULT.md#three-lower-cave-coins-and-the-return-bumper)

Regeneration positions and facing come from RAT flag zones. The native
boss death refills Max and preserves Gog's damage, inventory, score and
elapsed time. The [ares death run](evidence/N4/damage-respawn/RESULT.md)
matches that point within 5.9e-7 units and passes the state checks. Native
telemetry exposes the old facing on the warp row and the regeneration
direction on its next update, so the facing check uses that settled row.

Nested body origins follow the parent's rotation and translation, without
the parent's scale. The native TREASURE pearl rows retain 0.5-unit spacing
under scale-2 DUMMY parents. `bodies.c` removes the parent scale when placing
child origins; visual matrices still carry scale. See the
[nested pickup evidence](evidence/N4/nested-pickups/RESULT.md).

Behavior notes for the N64 engine, written from study of the retail V1.29W
executable and the native reference traces. No original code is copied; the
addresses are where each behavior lives, for re-checking. Decompiler output
stays in `local/n64/decomp/` (`scripts/n64/decompile.sh`).

## Frame and substeps

- Gameplay tick `0x00443cbc` → physics step `0x0045ae3c(dt)`. Each frame runs
  **10 substeps of dt × 0.1** (`0x4e422a`). Every substep updates every
  object (`0x0045ab50`, each object's code table entry 0) and then the view
  (`0x0045afe4`).
- Recorded playback uses each tick's dt from the recording's EF records;
  live play floors dt at 1/120 s.

## Max

- `PLAYER.OAT` (main.wpr): sphere `RADIUS .5`, `MASS 100`, `SKINNY_OBJECT`,
  bases `movable` and `jump`. `JUMP.OAT`: `JUMP1_IMPULSE 400`,
  `JUMP2_IMPULSE 800`, `JUMP1/2_FLOAT_LEN .4`, `JUMP1/2_FLOAT_FRACT .7`.
  `MOVABLE.OAT`: air resistance, surface friction and gravity factors 1,
  bounce 0.
- The reference trace confirms radius 0.5 (contact distances cluster at
  0.49–0.50) and an eye 0.25 above the sphere centre when standing.
- Max starts at the first room's editor camera point (CANNY in Temple).
- Object layout: code table `0x454840` (entry 0 = update `0x00455c58`).
  Physics body at +0x2ed (position +0x2f1, velocity +0x2fd). Actor state
  machine at +0x160 (set up by `0x00456bc8`; mode byte at +0x168). The body's
  force source is `0x00457004`: it asks the controller for a command, then
  the actor's current mode turns the command into a force.
- Controller `0x004567c8` writes a command: forward/back at +4 (keys give
  ±1), speed factor at +8 (1; 3 for strong analog input), turn at +0xc,
  sidestep at +0x10, jump at +0x14. Each axis is clamped to ±1.

## Body integration (`0x0044e6ac`, once per substep)

State: position p, velocity v, mass m, bounce, friction factor, speed cap,
gravity factor. Per substep h:

1. Clamp v to the speed cap. Add pending impulses (divided by m), clamp again.
2. Force F = controller/actor force + gravity + air drag + contact forces
   from the last substep (+ room forces such as currents).
3. Gravity (`0x0044e540` → `0x0045d4a4`): room gravity vector × m × gravity
   factor. Default room environment (`0x0044e498`): direction (0, −1, 0),
   magnitude **10**, air friction **1**. Rooms may override with
   `PHYSICS GRAVITY NORMAL …` (magnitude × 0.5) or `PHYSICS AIRFRICTION f`.
4. Air drag (`0x0044f0e8`): opposite to v with magnitude
   `air × room_air × 1100 × s / 156.25`, where s = |v|² below 6.25 units/s
   and 39.0625 above. With m = 100 that is 0.0704·|v|² up to 2.75
   units/s², then a constant 2.75. Free fall therefore nets about
   7.25 units/s² once fast, matching the measured opening fall.
5. Tentative velocity v' = v + F/m·h, clamped; tentative position p + v'·h.
6. The native contact routine (`0x0044f3b4`) accepts a target velocity and
   returns a constrained velocity together with its contacts (0x58 bytes
   each). The solver accepts a candidate up to 0.001 units/s inward relative
   to the contact plane. The [native plane captures](evidence/N64_DEMO/temple-interface/RESULT.md#native-contact-normals-and-the-second-face-of-the-slide)
   verify this tolerance and the returned velocity on the Temple slide.
   The Temple slide trace places its first constraint at the
   substep starting at Y = 40.645630. If the move was blocked by more than 0.1 units, a
   bounce impulse along the blocked direction (coefficient −bounce·m) is
   queued.
7. Friction with the contact whose normal most opposes F: surface static
   and kinetic coefficients (default 0.7 static, 0.5 kinetic when the
   surface has none), times the body's friction factor. Static friction
   (`0x0044f1d0`) holds Max in place when the tangential push is within
   μs × normal force and he is within 0.05 of the contact point; otherwise
   kinetic friction (`0x0044f244`) opposes sliding with μk × normal force.
8. p ← p + v·h; the room is re-located by comparing p with the room's
   bounds and following its links (`0x00451e50`).

## Measured from the Temple reference (until each rule is decoded)

- Walking speed plateau 3.963 units/s: walking force 14000·input −
  3378·speed per axis (`0x00457228`, ±3500 limit), kinetic friction
  0.5 × 1000 and drag 0.0704·v² balance there exactly.
- Turning (`0x0045776c`, `0x0045db14`): yaw rate driven toward
  input × π at 8π rad/s², dampened at 8π on release (YAW_DAMPENING default
  pushed as 0x41c90fdb), rate clamped to ±π and zeroed when it would change
  sign.
- **Speed cap 25 units/s**: the reference fall levels off at exactly 25.
- **Jump impulse 300**, not JUMP.OAT's 400: the first-tick climb of every
  reference jump fits a 3.0 units/s take-off. The float (0.4 s at 0.7 ×
  gravity while held) matches. A jump needs a contact within 1.2 × radius
  whose normal has y > 0.2.
- **Launch surfaces**: every surface within jump reach whose normal points
  up also stops Max's motion into it at take-off. Walking into NGCAVE's
  sloped ledge lip while jumping deflects him upward: the original leaves at
  4.63 units/s there, and this rule gives 4.66. Standing jumps measure 3.0 at
  4, 8, 12 and 25 ms clock steps, so the impulse does not depend on dt.
- **A jump needs a fresh press**: the native trace never jumps again on
  landing while the key stays held.
- **View pitch**: the automatic target persists independently of a held
  glance. Temple's opening downward view stays down even before falling at
  5 units/s, and releasing Up returns toward that target. Dry fast falls set
  the downward target; contact, an accepted jump, water or a rope clears it.
  A drum's airborne upward impulse retains it. Spawns initialize it from the
  supplied pitch, so a level checkpoint does not acquire an opening downward
  view. The camera eases at π rad/s per substep; a manual glance overrides
  the eased angle without changing the target. This corrects the former
  stateless threshold approximation. Later contact timing and water parity
  remain separate. The eye is 0.1 above the sphere centre plus a 0.15 arm
  tilted with pitch (0.25 above when level). See the
  [camera evidence](evidence/N5/temple-camera/RESULT.md).

## Room activity

The original only updates the objects of rooms it draws. A
`MONTE_ENTITY_ANONYMOUS_ROOM` trace of every Temple room (route
temple_complete, 8 ms clock) shows NGCAVE's slab and spinner starting at
tick 372, while Max is still on FUNNEL's slide, pausing for ticks 474–488 while
the view tips down, then running on. The rooms that are active in tick k
are the eye's room plus the rooms visible through one portal from the
camera of tick k − 1. A portal is the room's POR quad for that side
(portals.bin; the shared face of the two rooms' bounds when a side has no
quad), and the view is 90° × 73.74° (half-angle 0.6435 rad; three NGCAVE
transitions bound it to 0.634–0.655). HOLLY's floor opening shows why the quads
matter: FALL stops updating once its far edge drops 39° below the level
view. Over a whole Temple route (`build/n64/ref/vis-tc`) every room then
matches the original within one to three ticks, except particles, creatures
and one messaged BRIDGE segment that keep running out of sight (bodies woken
by a path message stay awake). Following a second portal makes it worse. `n64/host/sim`'s `vis` mode prints the visible rooms
for camera rows, and `MR64_CAMERA` gives segment runs the reference camera
so body clocks match.

## Bodies

The N64 body step retains the first previous-frame copy after every pose
change, including the first inactive tick. Once both transforms are known
equal, settled ticks reuse that zero displacement. Path/animation posing
invalidates this derived flag; reset and progress refresh establish both
frames together. Save data and path arithmetic are unchanged.

- **Path offsets are in world units**: FALL's 0.75-scale skulls bounce the
  full authored distance, so translations skip the body's scale.
- **Bounce** paths use a periodic parabolic arc: for phase wrapped positively
  into [0, 2π), displacement is amplitude × (phase/π) × (2 − phase/π) along the
  normalized axis. The period remains 2π/ω (FALL's three skulls: 135, 162 and
  193 ticks for ω 2.911, 2.423 and 2.035). Actual C follows 108 native cart
  displacements within 0.000211 units; this local check does not prove all
  contacts. See [bounce evidence](evidence/N5/parabolic-bounce/RESULT.md).
- **Sub-objects with bodies** (SPINTOY's counter-rotating platter) sit in their
  parent's current frame; objects.bin flags >> 16 holds the parent + 1.
- **BODY_SPHERE_COLLIDE** bodies (the skulls) collide as a sphere of the
  script's RADIUS (0.5, unscaled), radius in hundredths at flags >> 8.
- **Moving surfaces carry Max**: collisions remove his velocity into a
  surface relative to its own motion, so a rising skull launches him at its
  contact speed. The earlier sine-path probe measured 4.84 against native's
  4.80 units/s; it is historical evidence, not a current parabolic contact check.
- Max walks along **(sin yaw, 0, −cos yaw)**; turning right raises yaw; the
  world is drawn unmirrored (native frames).
- With no movement input the friction factor is 2 (`0x00457320`); Max's
  update resets it to 1 every substep (`0x00455c58` writes +0x315).
- Reference floor heights put Max about **0.0127** units into a resting
  surface. The production port uses that depth for penetration correction
  and velocity clipping. On the original Temple slide, native contacts also
  constrain velocity at shallower depths. Across 790 original substeps the
  converted mesh agreed on contact presence at Max's current center.
  Changing the sampling position alone still leaves traversal differences.
  [Static contact measurements and continuous cave trials](evidence/N64_DEMO/temple-interface/RESULT.md#contact-timing-at-the-original-player-position)
- **FORCE.OAT zones.** Directional acceleration applies mass times the authored
  vector. Directional velocity fields drive velocity toward the authored target,
  applying full drag to the component of the velocity error along the field axis
  and one quarter drag to the perpendicular component. FUNNEL uses a target of
  (0, −1.5, −10) and drag 10. The player and movable-body updates use the same
  field calculation. [Native substep and Temple route measurements](evidence/N64_DEMO/temple-interface/RESULT.md#directional-field-on-the-temple-slide)
- **Recording timing**: the key state recorded in frame k + 1 drives tick k
  (one frame of lead), and the native trace row k + 1 is the state after
  tick k. With both, straight walking, stopping and falling match the
  reference to hundredths of a unit per tick.

## Scripted object paths

- `Path { TYPE rocking_rotation ... }` (NGCAVE's slab, SLAB.OAT): each
  level's angle is `AMPLITUDE × sin(ANGULAR_VELOCITY × τ)` about its `AXIS`;
  a `Child` path rotates inside its parent. The native entity trace
  (`MONTE_ENTITY_TRACE`, `MONTE_ENTITY_ANONYMOUS_ROOM=NGCAVE`,
  `MONTE_ENTITY_MATRIX=1`) fits ω = 0.75 and 0.65 exactly with amplitudes
  0.20 and 0.25. τ only advances while the slab's room is active (see Room
  activity); it does not start when Max enters the room. The traced matrix has m20 = 0; the X angle is asin(−m21) and the
  Z angle atan2(m01, m00) in the trace's layout.
- Collision with objects follows `BODY_COLLIDE` from the object's script
  (BASE.OAT defaults it to false; STATIC.OAT turns it on): 60 of Temple's 134
  placed objects collide. Colliding parts are those not under `##NOCOLLIDE`.
- Riding: friction and the walking force use Max's velocity relative to
  the surface he touches (the original's walking force subtracts the
  contact's velocity). Max rises with the rocking slab exactly as the
  reference does (NGCAVE ticks 525–531).
- Open: after landing on the tilted slab with no movement input, the
  original slides at about 3.5 units/s for ~10 ticks (net deceleration about
  1.4 units/s²); the N64 model stops within a few ticks (idle friction factor
  2). Something lowers friction on moving or tilted bodies.

## Temple ropes and drum contacts (N4)

Converted rope endpoints, capture radius and hanging orbit come from the
level data. The portable controller catches Max only within the rope's
height/radius while moving toward its axis, after the release cooldown.
While attached, gravity is suspended; up/down climb at 3.33 units/second,
clamped one player radius inside the endpoints. Turn input orbits in the
opposite sense to free movement and Max faces the axis. A fresh jump
releases with a 3.8 units/second horizontal push and a 0.5-second recapture
cooldown. These reproduce the observed EXIT route; the complete controller
proof checks the resulting route rather than claiming every possible rope
approach has been measured natively.

N5 adds bound horizontal ropes with retained gravity, measured radial feedback
and an outward release impulse. See [the rope controller/AC06 definition](N64_ACTORS.md#bound-horizontal-ropes-n5)
and [the bounded native/normal-ROM evidence](evidence/N5/bull-rope/RESULT.md).
The fixed vertical behavior above is preserved for AC05. AC06 vertical ropes
now integrate authored axial damping and gravity flags, with final vertical
velocity retained in the existing player state. Released input therefore slows
naturally instead of stopping immediately. See
[the native stopping and normal-ROM checks](evidence/N5/vertical-rope-damping/RESULT.md).

The original N4 conversion marked drum-skin triangles `TRI_DRUM`. For those
legacy assets, a resting-depth contact with
upward normal above 0.7 and inward relative speed below -1 removes the inward
component, then adds the larger of its magnitude and 15 units/second along
the normal. Relative velocity includes the body's motion. This preserves the
native approximately 14.9 units/second bounce observation and the full DRUM
route. Contact ordering and arithmetic remain unchanged by the residency
candidate lists; see [residency](N64_RESIDENCY.md). New conversions instead
resolve the twelve authored OBJATTRIBS bumper objects, omit the nonsolid
skins from collision and use the generic bumper operator. See
[wrapped-bumper evidence](evidence/N5/wrapped-bumpers/RESULT.md).

Room activity uses the portal/previous-view rules above, separately from the
raw-payload cache set. Instance home and additional-active-room masks retain
objects shared across portals. Farther queries may borrow bounded payloads,
which are pruned after GPU completion at the frame boundary; this does not
shorten the logical activity graph. Checkpoint regeneration preserves score,
inventory and enemy damage; full session restart resets them. Final actual
SV05/load/restart checks are in [the Pak evidence](evidence/N4/final-pak-controls/RESULT.md).

## Swimming (N5 opening component)

NORMAL_WATER_ZONE is a moving, enabled box queried at physics substeps.
Upright frames support the T2 WORKS pool's ordinary rise. Below the surface
band the player controls pitch and strokes along the view direction; at the
surface the stroke jumps upward. Air drains underwater, refills outside it,
and exhaustion sets health to zero. The HUD exposes remaining air.

`mr64swim.py` extracts constructor defaults into an ignored `swimming.bin`;
the manifest identifies executable provenance and separately labels measured
surface-band/linear-drag/breath parameters. The neutral-gravity, linear-drag
medium is an approximation of native observations. It is not a complete
native force/contact derivation. Tilted/reflected/attached water volumes fail
conversion, and other water classes initially remained unaudited. See the
[actual opening evidence and BENDER descent blocker](evidence/N5/swimming/RESULT.md).

WATER_ZONE now models fully submerged boxes: containment uses the player point,
and it exposes no surface transition inside the volume. BENDER reaches BEACH
in ares with all 428 passage rows in mode 2; a fresh native run has 361 passage
rows, also all mode 2. [Passage evidence](evidence/N5/submerged-passages/RESULT.md)
retains remaining surface/air discrepancies and the next BEACH-shallows failure.

### Normal-water force bands

The [surface-force slice](evidence/N5/surface-buoyancy/RESULT.md) supersedes the
neutral surface approximation for SW02 bundles. Underwater, surface and buoyancy
bands contribute separately, including overlap and authored feature/player
activators. The converter extracts their parameters from the audited executable;
only breath duration remains measured. Surface impulses retain downward speed,
require a fresh press, and carry the shared jump timer into dry movement.
SW01 keeps its legacy medium path for compatibility.

A native-initialized passive coast, pulse/return and early held surface/air jump
pass within 0.001 world units. Later held-jump underwater re-entry still differs.
Normal T2 reaches BALL via swimming, dry BEACH and its moving platform in ares;
this is scoped evidence, not full native water-controller parity.

### Physical swimming orientation and air (SW03)

[The earned water-wheel slice](evidence/N5/swim-orientation/RESULT.md) supersedes
the opening's coupled camera/stroke direction and immediate exhaustion death.
SW03 keeps separate physical and camera pitch. Entry physical pitch is the
vertical velocity fraction times the pitch limit; underwater angular
acceleration is pi rad/s² with a 1.2566371 rad/s limit. The camera eases toward
the body at pi rad/s. Surface forward force tilts down 0.2 radians with three
quarters of forward input. Legacy SW01/SW02 behavior is retained.

Water effects are restricted to the player's room. This prevents overlapping
TANK/DIVER boxes from overriding mode or adding an unrelated restoring force.
SW03 oxygen drains once per game tick, refills immediately outside submerged
mode and causes health loss at 1/15 per second after exhaustion. The first
tick ending without air charges a full tick of health loss. The old refill
slot becomes the SW03 drowning rate; the manifest labels this measured value.

Native entry/underwater/exhaustion windows pass the declared 0.001-unit and
0.001-radian gates with exact health and air error below 0.000000001. Normal
start to the earned TANK wheel passes in ares, including both pads, actual
depleted-air restore and surface recovery. Longer contacts and passive surface
body/camera leveling remain explicit failures; full fluid parity stays open.

### Triangular bumpers

The [bumper slice](evidence/N5/bumpers/RESULT.md) adds one-sided sphere/triangle
activation with face normals at edges, relative centroid velocity, authored
velocity/factor response and ENTER actions. It preserves tangent velocity.
Four static BOPPER native windows match within 0.000080 units; normal-start
BALL/BOPPER to LILINK passes in ares. Moving geometry/factor response have
synthetic coverage; actual BOOJUMP gameplay and texture animation remain open.

### Authored nonsolid static faces

[WELL passage evidence](evidence/N5/well-passage/RESULT.md) establishes that
`##NOCOLLIDE`/`##COLLIDE` applies to static room faces as well as model parts.
The static parser retains that flag; N64 ordinary collision omits marked faces
while rendering retains them. The WELL slice initially retained the NEWDRUM
launch adapter as a deliberate exception. The later wrapped-bumper slice
resolves the actual drum objects and removes that exception from new assets;
legacy TRI_DRUM runtime support remains. WELL ascent/key collection and a shelf-jump
return pass in native/ROM components. Passive surface reentry, refill timing
and complete native fluid parity remain open.

Mixed model sections now retain per-face collision flags too. SPIFLIP's two
nonsolid decorative faces no longer disable its 26 solid frame faces. The
normal rotating-pad route to HDKEE passes in native and ROM components; all
3,288 portable path-pose rows match, including the airborne approach restore.
This route does not activate the portable moving bumper children. See
[mixed-model evidence](evidence/N5/mixed-model-faces/RESULT.md).

### Capsule conveyor paths

The [CONVOY slice](evidence/N5/conveyors/RESULT.md) adds path kind 7 in the
existing 64-byte slot. Its typed payload contains two equal positive radii,
start distance, speed, perpendicular unit axis and A/B centers. Two half-circle
turns and two straights form the capsule. Ten float32 distance additions per
tick preserve the observed clock rounding; inactive clocks pause. Arc rotation
composes with authored body rotation. Existing `linear[]` state saves the
distance without extending SV05; initialization/restart/factory reset use the
conveyor start field. Unsupported unequal/zero radii and orientation variants
fail conversion explicitly. Other levels retain separate verification gates.

Native/C comparison passes 13,776 composed poses within 0.000023 units and
0.000007639 matrix error. Ordinary portable boarding/ride/exit uses a landing
waypoint 0.35 units east of the moving center; the native central landing slides
away in the portable contact model. Path parity does not establish general
contact parity. An earned moving save exposed stale inactive child placement:
children now recompose when an awake parent moves, keeping their own path
clocks paused. The three-generation regression and the unchanged ordinary
31,057-state route distinguish placement correction from local clock changes.

### Elapsed-time draw cadence

The [normal T2 slice](evidence/N5/t2-completion/RESULT.md) replaces replay tick
parity with a shared elapsed-time render clock. Rendering targets one fresh
state per 32 ms, keeping the established fixed 16 ms live cadence. T2's many
24/32 ms input steps otherwise cap an every-second-tick replay near 22 fps.
Long ticks retain draw debt for later fresh states; forced inspection draws
still advance the time accumulator. Physics, input samples, actor/path clocks
and save fields are unchanged. Full T2 retains all 34,052 state rows exactly
and now completes 24,002 frames at 30.5443354 fps. Current Temple's 26,529 state
rows/native event order also pass, with 13,483 completed frames at 30.5160289
fps. Local hitches and whole-scene native fidelity remain separate limits.

## Exact per-tick Temple room contacts

Within one gathered immutable-room query set, cache up to four exact point/radius
queries with 64 ordered contacts each. Every gather invalidates these entries;
callback order, normal, distance, texture and flags are replayed unchanged.
Overflow computes directly and leaves the entry invalid. After four misses,
remaining changing queries compute directly. Moving bodies and surface motion
remain direct. A padded squared-distance rejection retains the original square
root/comparison near sphere boundaries. Host/N64 differential probes cover
float boundaries; the room-cache probe covers order, metadata, radius changes
and overflow. See [Temple polish](evidence/N5/temple-polish/RESULT.md).

## Movable force fields and owned colliders

ACTOR_MOVABLE samples enabled static velocity/acceleration fields and the
event-bound acceleration callback in its existing ten substeps. The velocity
field drives the component along its direction; other components remain free.
Native isolated balloon response agrees across 40 samples with zero reported
position error and at most 0.00000549 velocity error. This is a seeded force
check, separate from native environment/contact fidelity.

`bodies_query_excluding` omits an owner and all attached descendants; ordinary
queries retain all geometry. `scene_query_parts_excluding` preserves static
empty-region caching and applies ownership only to moving-body queries. Passive
actors derive the owner from event bindings, including after reset/load. This
prevents a moving balloon's own hidden hull from pushing it down while retaining
that hull for Max. No radius, position or snapshot-layout changes are used.
See [movable evidence](evidence/N5/movable-forces/RESULT.md); strict Cat opening AV,
sustained/local performance, broader AI/corpse forces and full native contacts
remain open.

### Landing damage on the portable engine

The landing candidate preserves the retail negative health-penalty marker for safe materials. An ordinary landing uses the upward change in velocity caused by collision resolution. Multiple triangles under Max at the same contact produce one landing. The signed material table also selects the original 3, 7 and 10 unit/s sound thresholds and the dizzy cue above 13. The three-second recovery implementation and its validation are described below. Older converted stages keep their previous behavior. All 27 newly converted layouts retained their previous Pak asset identifiers.

On ordinary controls the original Cat Caves lower-floor landing removed 0.139188 health. The new host measured 0.1392 on that floor, then completed the stage with 74/88, 68,400 points, three hats and zero deaths. In Lair the original drop shaft and spiral bridge landings removed 0.193953 and 0.147675. The portable host measured 0.1938 and 0.1478 respectively. The normal Lair, Dragonfly and Rat recordings from before landing damage require new routes. The other six regular campaign recordings reached their completion state.

For the standalone Temple, releasing the AC rail before the last moving bar avoids repeated hard impacts on the far platform. The player fights the secret guard from beyond its defense range and can re-enter Jeffer after a checkpoint respawn. Two host runs reached SEEYA in 66,210 ordinary inputs with 84/84 treasures, 61,450 stage points, one hat and 0.70 health. The candidate diagnostic ROM has been assembled. The current review package and its cartridge receipts predate this change.

Four host save/load checks during the 84-treasure route restored the signed-material build at inputs 560, 22,500, 35,000 and 64,000. The snapshots occupied 12,816 to 12,826 bytes and the simulator checked the restored body and draw transforms. All 66,211 subsequent and preceding trace rows combined matched the uninterrupted run byte for byte. The interactive standalone ROM was also built in both byte orders. These checks used private scratch saves.

The updated normal Lair route completed ASTARTT through UNDONE with both shaft descents, the fuse bridge and Lavalord. Max defeated the fuse-room guard on his first visit, collected the west spiral-room melons and released the rising rope during its westward swing. Two host runs matched all 48,960 ordinary inputs and all trace rows byte for byte. The result was 21,700 stage points, 18 treasures, three hats, zero deaths and full health. The controller recording SHA-256 is `0fc6821c405a9aa9bde0d87d8ba72f022f922fdebdbb95619138a4d58d2e67f6`. The assembled Cat-to-Lair diagnostic now selects the route for the staged material format. Cartridge parity for this updated route remains pending.

The earlier 60-treasure Dragonfly recording still collected all 60 with signed materials, but the dry DIVE landing reduced health from 0.3229 to 0.0930 at input 53,481 and the run ended in CIRCA. Dragonfly and Rat still need updated ordinary routes.

Dragonfly now clears with all 60 treasures on the landing candidate, bringing normal host route coverage to eight of the nine campaign stages. The remaining stage is Rat Race. [Dragonfly pool descent and exit](evidence/N5/dragonfly-water/RESULT.md#perfect-dragonfly-with-retail-hard-landings)

The [Rat Race checkpoint return](evidence/N5/rat-race-lift/RESULT.md#normal-rat-race-with-retail-landing-damage) completes normal host coverage for all nine levels with signed landing materials. The newly assembled New Game diagnostic holds 437467 ordinary inputs across those routes, including 84/84 Temple, 74/88 Cat and 60/60 Dragonfly. End-to-end cartridge and ending parity for this revision are pending.

### Native controls during a hard landing

Three automated Mac reference runs followed identical ordinary Cat Caves inputs through tick 6,068. Max hit the LOWCAVEZ floor with 0.392812 health and entered mode 6. Subsequent inputs were released in one run, held forward and jump in another, and held turn-right, look-up and Space in the third. All three returned to locomotion mode 1 after 2.9918 measured stage seconds. The input tick count varied with the native clock. Each case was run twice and reproduced every campaign field through its controller stop except the wall-clock timestamp.

| Held after contact | Ticks observed in mode 6 | Displacement in X, Z through last dizzy tick | Other observations |
| --- | ---: | --- | --- |
| None | 187 | −0.233, +0.107 | Max coasted to rest. Yaw stayed fixed. |
| Forward and jump | 185 | −6.787, +3.497 | Max moved across the floor. His vertical position stayed at 5.186218. |
| Turn right, look up and Space | 187 | −0.273, +0.047 | Yaw crossed the angle wrap. Pitch followed the same oscillation as the idle run. Holding look up raised pitch after recovery. |

Camera pitch ranged from −0.172742 to +0.172769 radians in every case. In the idle case eye height relative to the player ranged from −0.2497 to +0.7491 world units. The first second included a vertical oscillation. A blanket input lock on a hard landing would prevent turning and movement that the Mac reference permits.

To reproduce, first record the ordinary Cat lower-cave return using `cat_caves_native_lower.py`. Set `MONTE_LOWER_KEYS` to that run's private `keys.csv`. Use `scripts/fixtures/cat_caves_native_dizzy.py` with the native feedback driver, a fresh private output directory, the empty menu file, `--guest-args="-wrec.wpr rec" --clock-step 8 --close-on-stop --entity-ids PLAYER`, and `MONTE_DIZZY_INPUT` set to `coast`, `drive`, or `turn`. A fourth case, `pulse`, presses jump and punch together at 0.25, 1.25, 2.25 and 3.25 seconds after impact. The native player stayed grounded with no attack phase during the first three presses and both jumped and struck on the fourth.

### N64 hard-landing recovery

A damaging dry impact above 13 units/s starts mode 6 at the contact substep. Max keeps walking and turning. Recovery blocks jump and new strikes and takes over camera pitch for three seconds, with a vertical eye movement during the first second. Safe floors and drums retain their original behavior. An active recovery adds a marked four-byte elapsed time to the existing view field in the Pak record. Records outside recovery retain their previous encoding.

The fixed-step Cat lower-cave route enters recovery at tick 6,459. Four input variants (idle, forward/jump, turn/look/strike and fresh pulses) spent 187 ticks in mode 6. Across those runs the pitch differed from the corresponding native traces by at most 0.0072 radians when aligned to the first contact sample and interpolated by elapsed stage time. Holding forward and jump moved Max 7.62 units across the floor without a jump. The fourth fresh pulse after recovery produced a jump. Six save/load points per variant, from impact through the first ordinary tick, reproduced the uninterrupted host trace byte for byte. In-recovery Cat notes used 13,726 bytes.

The ordinary Temple recording still reached SEEYA with 84/84 treasures. Cat reached ENDIT with 74/88, 68,400 points and three hats. Seven other recorded routes were tested. Dragonfly, Monkey, Circus, Spikes, Rat and Halls reached their exits. The old Lair recording loses its last hat after the added recovery changes combat timing. The replacement waits at the base of the shaft until Max can fight the fuse guard, releases the first maze rope while rising, and brakes beside the vertical rope until Max can catch it. Two independent feedback runs matched all 49,262 controller inputs and 49,263 state rows. Normal Lair ended in UNDONE after Lavalord with 21,700 points, 18 treasures, three hats, zero deaths and full health. The updated campaign diagnostic uses 437,769 ordinary inputs for its nine stages. Its uninterrupted cartridge run and ending comparison are queued. All nine separate bonus replays still collected every treasure and matched their prior traces on every shared field. Visual roll and screen effects have not been compared on cartridge.

### Native recovery camera roll

Set `MONTE_CAMERA_ORIENTATION=1` alongside campaign telemetry to append roll,
recovery phase and recovery seconds. The Cat Caves coast and held-turn fixtures
each recorded 187 samples during the same three-second recovery. Both produced
the same roll while their headings diverged. With elapsed time in seconds, the
measured roll followed `(π/16) sin(πt) sin(πt/3)` to within 0.000027 radians.
The observed range was −0.196294 to +0.110443 radians. After recovery the
coasting camera leveled out. Held turning produced a separate banking effect.

Run `python3 n64/tools/check_native_recovery_roll.py COAST/campaign.csv TURN/campaign.csv`
on the two recordings. It checks continuous recovery, the measured curve,
identical roll across the two routes and the independent change in heading.

The N64 camera now rolls during this recovery. Its render portal windows use the
same screen axes, including the roll sign. An edge-of-screen portal regression
checks both signs and the ordinary simulation activation set. Save/load derives
the angle from the saved recovery time.

The optional native orientation trace also records the final view matrix. To
compare its axes against the C implementation on macOS, compile
`clang -std=c2x -O2 -ffp-contract=off -In64/engine -Wl,-dead_strip n64/host/recovery_axes_probe.c n64/engine/player.c -o /tmp/mr64-recovery-axes`
and pass `--axes-probe /tmp/mr64-recovery-axes` to the checker above. In each
187-tick capture the first 16 matrices still show the Mac camera easing out of
the downward fall view. The initial roll build switched directly to the recovery
orientation there (peak axis-component error 0.995). Across the remaining 171
matrices per run the maximum component error was 0.00002647 while coasting and
0.00002623 while turning. A cartridge comparison from cold saves is queued.

### Easing into the hard-landing view

The displayed Mac orientation advances by about 0.10053 radians per ordinary
16 ms update as it turns up from the fall. The N64 now advances the displayed
orientation toward the moving recovery target along the shortest rotation at
2π radians per second. Both the scene and its portal projections follow that
orientation. On the first 16 samples per run, peak axis-component error fell
from 0.99486 to 0.00508 coasting and 0.01023 turning. The remaining 171 samples
per run still matched within 0.000027.

A save during the transition carries 16 additional bytes of orientation.
Fresh host processes loaded two such Controller Pak notes and matched all 186
and 178 remaining recovery orientations, respectively. Two previously created
notes matched for 156 and 94 orientations. Four ordinary input cases passed
28 targeted save/restores, and all nine normal routes matched their prior
traces across 36 further restores. The cartridge title-load check from each
new note is queued. Both standard and alternate-renderer full campaign builds
carried all 2,725 staged files and the ending.

### Restoring the settling camera on ares

Two cold boots entered Cat Caves through the ordinary title load using separate copies of the test Controller Pak. The newest valid note restored generation 6468. Invalidating that note in the test copy restored generation 6460 from the other note. For both restores, the first 20 displayed camera orientations matched the uninterrupted host trace within 0.0001 degrees, including the end of camera settling. The cartridge matched 193 and 201 subsequent inputs respectively through recovery and the first 16 ordinary inputs. Both Pak copies remained byte-identical to their respective inputs. Both audio runs had zero underruns and zero cached-sample mismatches.

The initial cartridge diagnostic treated the eight-byte room identifier LOWCAVEZ as a terminated string and rejected a valid restore. The corrected diagnostic compares exactly the room identifier width.

The standalone Temple regression on ares completed 66,210 controller inputs
with the revised dizzy movement. All 133 sampled states agreed with the host.
Max reached SEEYA with all 84 treasures, 61,450 base points and one hat.
The results awarded 4,000 health points and Play Again restarted the level.
Audio delivered 35,161,600 frames with zero underruns or clipped samples.
