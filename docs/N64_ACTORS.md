# N64 actors, strikes and pickups

The original's intelligent actors are only partly decoded. The N64 engine
(`n64/engine/actors.c`) reproduces what the route needs, fitted to native
entity traces (`temple-complete-1/entities.csv`). Where a value is an
estimate, this file says so.

## Records

`n64/tools/mr64events.py` writes `actors.bin` (MR64AC03): every intelligent
actor with a `bat2` (flying) or `land` (walking) controller, then every
`CAN_PICKUP` object. Actors keep their event object, so a death runs the
script's `DEATH_ACTIONS` (the eagles' bird counter and points).
The 92-byte actor record retains a sixteen-byte ID, separate non-enemy and
SCARED flags, and SCARED_RETREAT_DIST. The previous eight-byte ID truncated
the second torchbearer's name. IS_ENEMY controls statistics, not controller
presence: native Temple has seven initial enemies but nine controllers.

The room decoder accepts named blocks as well as anonymous `?` entries.
The [native initial census](evidence/N4/named-objects/RESULT.md) matches all
34 room counts: 429 non-player objects, seven enemies and 84 treasures.
DRUM's named golden pearl was the missing 84th treasure; the pickup array
now has 99 entries. Factory-produced objects are not covered by this
initial census and remain a separate implementation task.

## Max's strikes

- A fresh press of punch or kick starts a strike. Phase 1 lasts 7 ticks
  (0.112 s) and phase 2 lasts 16 ticks (0.256 s), as `combat_phase` shows.
- Every traced hit happened in phase 1, with the target 0.3 to 1.6 units in front of
  Max, within 0.9 to either side and from just below his centre to 0.8 above.
  The window is that box plus half the target's radius.
- A hit pushes the target 7 units/s along Max's facing for a 35-mass eagle
  (impulse 245, capped at 9 units/s) and makes it reel for 0.45 s.
- **Estimate:** damage is a flat 0.8. Traced drops range from 0.32 to 0.97,
  and the original sometimes applies them later, when the knocked-back body
  is stopped.

## Flyers (bat2: FLEX's eagles)

They wake when their room is seen (tick 2927 in the trace) and circle Max
about 1.6 units out at 1.4 rad/s, swooping in for 0.8 s every 3 s. Their
acceleration is limited to MAX_ATTACK_ACCEL / MASS. A bite inside 0.8
units takes HEALTH_PENALTY (0.03), and the bird then pulls away for half a
second. **Estimate:** the orbit and swoop timing; the traced birds hover 1
to 3 units away and pass in front of Max.

## Walkers (land: George, rats, Gog)

They turn toward Max at ATTACK_YAW_VELOCITY and walk or run at the
script's limits within MAX_ATTACK_DIST. They are held to MAX_FORCE / MASS,
fall under gravity and collide with the world as spheres. A punch or bite inside
radius + 0.5 + INIT_PUNCH_DIST takes BITE_DAMAGE_HI (0.1 when unset, which
matches George's traced 0.1 per punch), once per second. START_ASLEEP actors (Gog)
wait for a wake message.

The two NGCAVE torchbearers have IS_ENEMY false and BEHAVIOR SCARED. They
retreat from Max using their walk/run limits and YAW_VELOCITY. They retain
a close-range attack: the later fire audit observes a separate 0.1 hit.
The portable controller approximates navigation with direct retreat, while
native uses additional navigation states. The native and portable paths
differ; the key-only retreat fixture establishes movement without attacks,
not trajectory parity. The passive retreat test loses no health. Fire now
follows its joint and applies its rate; replacement factories remain to
implement. See [the torchbearer evidence](evidence/N4/torch-controllers/RESULT.md)
and [fire/defense correction](evidence/N4/fire-damage/RESULT.md).

## Pickups

Max collects a pickup when his centre comes within RADIUS + 0.5 of it. It adds
POINTS, HEALTH (capped at 1) and one treasure if IS_TREASURE, and its
body disappears. Nested pickups retain their event and body instance; their
centre follows the body's path in the parent's frame. Invisible DUMMY
parents still get an empty model so their rotations and paths are retained.
Child origins use the parent's unscaled frame: the native TREASURE pearls
are 0.5 units apart even under a scale-2 DUMMY parent. Native measurements
are in `build/n64/ref/nested-pickup-native/entities.csv`.

The N64 route waits for the native DRUM pearl phase before its first drum
takeoff. It collects the same five pearls in the same order (second,
first, fourth, fifth, sixth); the third is too high during the crossing.
It also aims at EAGLEX2 first to retain the native kill order. These are
controller inputs, like the route's existing moving-platform phase waits.

The bare `TYPE GAME` action in SEEYA sets the level-complete flag. The
host reports it as campaign state 4. `n64/tools/check_campaign.py` compares
room transitions, score and life changes, kill order and the finish with native
traces; it does not prove timing, damage or rendering fidelity.

## ROM integration

`n4_temple` loads the same actors, pickups and ropes as the host simulator,
along with the POR portals. `objects_bind_actors` connects each actor to its
body instance. Shared portable poses use its live position, room and yaw;
dead actors and disabled pickup instances disappear. Children follow path
parents and animated BODY_SUBOBJECT_BODY_PART joints. The renderer and
event/attachment queries consume the same body/joint frames.
MR64OB05 appends the authored BODY_ROTATION basis and BODY_OFFSET to
each 288-byte instance. Body geometry and triangle contacts use that local
frame; the physical object/factory anchor stays separate. The native
constructor comparison validates both initial torch flame frames. The
[attachment evidence](evidence/N4/attachment-poses/RESULT.md) records the
native, host/ROM matrix, save-refresh and whole-route checks.

`animations.bin` (MR64AN01) now carries the original KIP cubic position
keys and quaternion/squad controls. Playback updates the hierarchy's local
node matrices, with row-vector VRX/KIP bases converted for column-vector
rendering. The existing collision approximation remains separately traced.
The [KIP evidence](evidence/N4/kip-playback/RESULT.md) records sampler parity,
upright George and posed Gog captures, plus the explicit estimates still
used for AI clip selection and 49 clip rates. The later controller-program
slice loads rates from the scripts. Variant skins can rename one skeleton
part: the converter now retains KIP's numeric part indices and accepts that
single rename only when all other names agree with the complete index map.
This binds the torchbearer's weapon tracks; no Temple track is unmatched.
The independent portable sampler now checks 5,340 poses. Attached children
now use the shared pose graph described above.

`bash scripts/n64/temple.sh <fresh-label>` generates controller actions on
the host and replays them in ares. Both targets use `math_compat.h` and
disable fused operations so collisions see identical inputs. The ROM
trace extractor and parity checker are separate from the native event
comparison. All must pass; a matching final score alone is insufficient.

## Contact damage and regeneration

`gameplay.bin` (MR64GP01) loads positive MONTE.SAT penalties through TSM
texture mappings and `BODY_SPHERE_COLLIDE_SURFACE`. The four HOLLY/FALL
skulls use SKULLSIZ. Each physics substep takes the maximum touching rate,
so duplicate triangles do not multiply damage. Native health-loss quanta
match SAT rate × substep duration; route timing still affects total injury.

RAT flag zones supply the regeneration position and facing. Losing a hat
refills Max and returns him there while preserving enemies, score,
treasure and time. The [actual ares proof](evidence/N4/damage-respawn/RESULT.md)
loses a hat at Gog, preserves his damage and finishes Temple. The verifier
checks the life change and native spawn, including settled facing. AI
motion, strike damage and clip/rate estimates above still need final review.

## Moving fire volumes

MR64EV02 adds HEALTH_PENALTY and a player-activator flag to 76-byte event
records. Invisible damage zones retain frames. The world binds the event
volumes to the player's ten physics substeps: an oriented point test strips
inherited visual scale, keeps the zone's own scale and sums distinct active
rates. Disabled ancestors suppress descendant damage. Rope motion uses its
frame duration. Existing SAT surface penalties remain separate.

The native fight's 44 fire-loss ticks match this rule, with 43 exact from
linearly interpolated endpoints and the last within one substep. A separate
0.1 hit in attack state 8 corrects the earlier broad "no bites" inference.
The actual ares contact probe matches 954 host rows, 60 damaging substeps
and 0.0144 health lost, while the complete route retains all 25,785 prior
rows and never touches a fire volume. See [the evidence](evidence/N4/fire-damage/RESULT.md).
Damage counters are diagnostic; health and enabled/progress state keep the
save path. Native death-animation/removal timing still belongs to the
factory lifecycle work.

## Animation controller programs

`animations.bin` retains the original KIP keys and six legacy role bindings.
`animprog.bin` (`MR64AP01`) adds seven role lists, including sleep, and the
script's frame rates, starting frames, play modes, repeat counts and movement
rate parameters. `mr64animprog.py` resolves BASEFILEs inside each nested
message/list item and normalizes named overrides locally. The shared script
parser and collision assets are unchanged. It also retains resolved
ANIM_SOUNDS for the subsequent effects converter.

The runtime freezes zero-rate poses, scales walk/run rates by planar speed
with the scripted minimum, samples rate ranges on selection, advances timed
default sequences, restarts hit/attack lists on their gameplay pulses and
honors finite repeat counts. Reset reseeds the private animation generator;
it does not consume the gameplay generator. Frames drive rendering, sound
cues and attached child positions. Skeletal triangle deformation remains
separate from the documented rest-mesh collision approximation; authored
body placement is applied to both rendering and triangle collision.

This improves the existing role adapter; it does not yet reproduce every
original AI transition, wake-up sequence or random choice. The KIP sampler
checks establish key interpolation, and the full controller replay establishes
gameplay parity. Neither claims exact native AI animation phase parity.
See [animation program evidence](evidence/N4/animation-programs/RESULT.md).

## Gameplay factories (unmerged lifecycle continuation)

`codex/n64-factory-lifecycle` adds three death-only gameplay factories and
`MR64AC04` 124-byte actors. The added fields describe physical collision/
gravity, bounce/air drag, authored lifetime and body-depth parameters.
`MR64FC01` records identify the factory event, a validated lineage slot,
local product position/linear velocity and yaw. Two guard products reuse
canonically equal initial trees after removal; a physical gem uses a dormant
new template. Initial census/HUD totals exclude templates. Physics and
rendering share the new root through the existing pose graph.

DEATH actions run after the authored die time. All old child events/bodies
are recursively disabled before queued production drains. The spawn resets
controller and animation state, path clocks and child enabled flags, restores
health and advances an identity generation. A live/occupied target is an
error. The gem is movable rather than attackable AI, uses its bounce/drag and
gravity data, and collecting it disables its actor and event tree.

Passive motion uses ten substeps, quadratic drag and grounded friction.
Native air-controller death velocities retain drag-only motion: ten native
transitions match within 0.000000365; adding gravity misses by 0.238129.
This short free-flight audit does not prove every collision or exact live
AI paths. Native body-depth tween telemetry is available, but reproducing
that render effect remains open. Two feather products and PREDEATH bursts
also remain open. See the [pending evidence](evidence/N4/factory-lifecycle/RESULT.md)
for the host proofs and outstanding emulator gate.
