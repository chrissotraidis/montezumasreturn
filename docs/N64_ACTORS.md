# N64 actors, strikes and pickups

The original's intelligent actors are only partly decoded. The N64 engine
(`n64/engine/actors.c`) reproduces what the route needs, fitted to native
entity traces (`temple-complete-1/entities.csv`). Where a value is an
estimate, this file says so.

## Records

`n64/tools/mr64events.py` writes `actors.bin` (MR64AC05): every intelligent
actor with a `bat2` (flying) or `land` (walking) controller, then every
`CAN_PICKUP` object. Actors keep their event object, so a death runs the
script's `DEATH_ACTIONS` (the eagles' bird counter and points).
The 124-byte actor record retains a sixteen-byte ID, separate non-enemy and
SCARED flags, and SCARED_RETREAT_DIST. The previous eight-byte ID truncated
the second torchbearer's name. IS_ENEMY controls statistics, not controller
presence: native Temple has seven initial enemies but nine controllers.

The room decoder accepts named blocks as well as anonymous `?` entries.
The [native initial census](evidence/N4/named-objects/RESULT.md) matches all
34 room counts: 429 non-player objects, seven enemies and 84 treasures.
DRUM's named golden pearl was the missing 84th treasure; the pickup array
now has 100 entries including one dormant factory gem. Factory templates
are excluded from this initial census and the fixed treasure total.

## Max's strikes

- A fresh press of punch or kick starts a strike. Phase 1 lasts 7 ticks
  (0.112 s) and phase 2 lasts 16 ticks (0.256 s), as `combat_phase` shows.
- Every traced hit happened in phase 1, with the target 0.3 to 1.6 units in front of
  Max, within 0.9 to either side and from just below his centre to 0.8 above.
  The window is that box plus half the target's radius.
- A hit pushes the target 7 units/s along Max's facing for a 35-mass eagle
  (impulse 245, capped at 9 units/s). This recoil/contact proxy remains an estimate.
- Damage now follows the native directional/impulse-angle operator below.
  Recovery follows finite HIT definitions; eagles retain pending damage until
  the authored mode cue. Physical Max limb contacts remain approximate.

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
follows its joint and applies its rate; replacement factories now run after
the authored death delay. See [the torchbearer evidence](evidence/N4/torch-controllers/RESULT.md)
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
checks the life change and native spawn, including settled facing. AI motion, role choices still need final review; native curve/transition sampling and
strike response/phase audits now pass below.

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

## Gameplay and feather factories

Three death-only gameplay factories validate their product trees at conversion.
Two guards reuse their removed lineage slots; the gem has a dormant physical
actor/pickup/body/event template. Initial census/HUD totals exclude templates.
`MR64FC02` has 52-byte records containing event/slot, local position and linear
velocity, Euler rotation and angular rates. OBJSTR vectors are position,
velocity, rotation, angular velocity, scale. The native gem constructor has
zero velocity; its later rise is a contact response, correcting the earlier
fourth-vector interpretation. Rotation/spin remain in world axes. Default
animated-actor children use the first model part, including BODY_OFFSET;
explicit BODY_SUBOBJECT_BODY_PART bindings still take precedence.

PREDEATH runs on health reaching zero; DEATH waits for the authored die time.
Recursive removal precedes queued gameplay production. A new generation
resets health, controller/animation clocks, child enabled state and paths.
Occupied slots fail closed. `MR64AC05` keeps 124-byte actor definitions and
adds explicit friction/gravity factors and physical punchability to the
previous lifetime, bounce, air and body-depth fields.

`MR64PT01` contains two 220-byte F2 emitter recipes and a pool bound. Their
PREDEATH actions enable production for 0.3 seconds: one attempt per 0.001
seconds, a 1-in-16 chance, and two-second product lifetimes. The converter
rejects unbounded, respawning or manually produced particle trees. Assuming
at most 0.1 seconds per tick, both worst-case bursts fit 1,024 slots; runtime
rejects oversized ticks and exhausted bounds instead of overwriting products.
Births consume a correlated scale random value after the probability draw.
The engine's deterministic RNG differs from the original global RNG.

Particles run before the player using the emitter's preceding body frame.
Each uses the shared ten-substep passive integrator and an immutable dormant
F2 model. Euler pitch/yaw spin clamps to the native limits; the gravity-up
orientation ignores roll. Native orientation yaw is the negative of the
portable visual yaw. Per-slot double-buffered node matrices keep asynchronous
RSP data stable. Punchable feathers use the existing strike impulse without
health or rewards; the gem's authored non-punchable flag is retained.

Passive motion projects velocity against local contact planes, queues bounce,
and caches penetration forces and surface support for the next substep.
It caps speed by radius, applies quadratic drag, gravity and friction. This
reproduces the gem's initial floor pop without an invented launch. Initial
native response checks pass; later contacts diverge and are reported in the
[feather evidence](evidence/N4/feather-factories/RESULT.md). Live AI trajectories,
strike contacts and role selection remain approximate.


The [factory sound slice](evidence/N4/factory-sounds/RESULT.md) also tracks
lineage generation in the audio backend. Reusing a tree closes its old
voices and resets activation/pickup/cue caches, so enabled state inherited
within one tick cannot retain the previous identity's sound state.

## Per-part death draw depth

The [body-depth audit](evidence/N4/body-depth/RESULT.md) confirms that death
scales geometry about each joint, after unscaled hierarchical posing. Shared
physical frames, attachments and factory anchors retain their original size.
MR64OB06 stores authored part depth in a reserved node byte; helpers do not
increment depth and synthetic wrappers use 255. Initial threshold is model
maximum depth plus one, matching all nine native Temple controllers.

For x = part depth minus animated threshold, scale is 1 for x <= 0,
1 + 0.8x up to x = 1, 1.8 - 1.65(x - 1) up to x = 2, then 0.15.
All nine controllers use this pulse; eagles have no death depth tween.
Shared poses expose separate joint and draw matrices. Snapshots persist the
existing death elapsed time and reconstruct both sets exactly. Native callback
and actual RSP-bound matrix proofs pass; native AI/lighting differences remain.

## Native curve and transition audit

The [native local-joint comparison](evidence/N4/native-animation/RESULT.md)
corrects an assumption shared by the old Python/C samplers: authored KIP
control quaternions retain their signs along the spline. Their interpolation
does not choose the shortest arc. All 69,435 sampled native joint matrices,
including transitions across 35 clips, now agree within 0.0000012.

Clip changes freeze the old clip/frame and blend into the new sample over
0.3 seconds with a smooth t²(3−2t) weight. Cross-clip rotation interpolation
chooses a common hemisphere; translation interpolates linearly. The shared
pose graph uses this operation for both rendering and attachments. Visible
ticks advance the transition clock; reset/factory reuse clears old identity.
MR64SV05 retains the old clip/frame and elapsed clock alongside pending hits.
Original AI choices, random sequencing and strike contacts remain approximate.

## Directional strike response and recovery

The [native response/phase audit](evidence/N4/strike-response/RESULT.md) replaces
flat 0.8 damage. For normalized hit direction dotted with horizontal target
forward, walking damage uses `(1-side + side*abs(dot))`, with the authored
back multiplier for nonnegative dot. Flyers use `0.6 + 0.4*abs(dot)` without
a back distinction. The impulse-angle factor is `0.5 + (ratio-1)/6`, ratio
clamped to 1–4 from `sqrt(ix*ix+iy*iy)/abs(iy)`; near-zero iy gives 4. The
native X/Y asymmetry is retained. All 45 sampled native pending updates
match the C response within 0.00000006; all controller coefficients match.

MR64CB01 is a separate 176-byte bundle of ten indexed recipes: flags,
side/back coefficients and mode-1 frame. AC05 stays 124 bytes and embedded
particle physical recipes stay unchanged. Finite authored HIT definitions
mark walking recovery. Hits during recovery still push but do not restart
the clip or remove more health. Flyers retain the latest pending strength,
reset the accepted-hit pulse and take health when the visible body clock
reaches mode 1. BALOUCH supplies frame 10 at 20 fps. Native eagle delays are
0.5039634–0.5279617 seconds; walking applications occur on the receipt frame
when vulnerable. Reset/factory reuse clears these fields and SV05 persists them.
The pose graph follows accepted HIT pulses and distinguishes recovery from lurk.

The existing strike box, centre-height hit point and recoil impulse remain
proxies. The full portable run needs six eagle, nine Waterway and twenty Gog
accepted receipts; native contact trajectories/counts differ. The 26,421-row
ares proof preserves native event order, 12,700 points, two hats and eight
treasures; it does not establish identical native AI choreography or limb contacts.

## Wake messages, checkpoint flags and final fidelity limits

Converted controller `WAKE_UP` messages dispatch to the target actor and wake
Gog from the authored sleeping state. A messaged body path can remain awake
outside the last view. `GAME BOSS_SAVE` sets the HUD/checkpoint flag; authored
regeneration zones independently update Max's respawn position and facing.
Hat loss regenerates Max while preserving score, pickups, enemy damage and
stage time. A full restart clears the checkpoint and those session states.
Both the complete route and final actual SV05 Pak/process reboot retain these
fields; see [the final media proof](evidence/N4/final-pak-controls/RESULT.md).

The [undefined death-role correction](evidence/N4/undefined-death/RESULT.md)
keeps the current valid animation when an eagle has no authored DEATH
selection. Native BALOUCH clocks continue for twenty callbacks after health
zero; the portable clock response matches within 0.000001 frame. Actual ares
matrices and six early eagle death images verify the advancing draw pose.
Explicit authored death definitions still select normally.

Final N4 claims are bounded to the measured route/events and the independent
response, pose, damage and lifecycle tests. Flyer orbits/swoops, walking
navigation and AI role choices still use the approximations documented above;
Max strike contact/recoil uses a proxy rather than full original limb
collision. The full host/ROM state equality is portable determinism; native
room/score/kill/life ordering and the cited native response/joint checks are
separate comparisons. Neither implies native-exact trajectories, pixels or
random audio choices.

## N5 bounded products and scripted lifetimes

The [T2 factory slice](evidence/N5/factory-pools/RESULT.md) extends MR64FC02
without changing its record layout. Multiple records with the same factory
event reserve independent dormant lineages. Non-replacement capacity follows
authored production sites; it is not a proof of bounded arbitrary loops.
Exhaustion fails explicitly. Replacement lineages retain the N4 death-only
producer validation. Product-root keys cannot prefix another slot's root.

`actors_bind_events` supplies controller wake and OBJECT/DIE dispatch.
Supported DIE targets have authored positive lifetimes. This message applies
the authored depth curve/lifetime without damage; the controller continues
until expiration. Existing SV05 death fields encode this as positive
`death_remaining` with `alive=true`, so health death remains distinguishable
without changing save layout. Body depth rendering recognizes both states;
combat death animation remains tied to the controller's alive flag.

T2X's controller-driven alternate exit exercises fourteen products, seven
simultaneous skulls, delayed cleanup and gem collection, with six host restores
including a live scripted timer. Native constructors agree within 0.000004;
later AI/contact trajectories and score remain different. Normal T2 and the
full-game gates remain open. This supersedes the earlier single-slot,
death-produced-only gameplay restriction, not the N4 fidelity limits above.

## Ground support during walking

The [T2 guard support slice](evidence/N5/walker-support/RESULT.md) adds a
bounded navigation approximation to the existing direct steering. Grounded,
unhurt walkers check a vertical segment at the proposed foot position ahead
of them. Lookahead includes their radius, next desired step and braking
distance from MAX_FORCE/MASS. The segment accepts half a radius of rise and
one diameter of drop; the latter permits Gog's existing downward step.
If the diagonal has no walkable support, a supported X or Z component can
remain; otherwise steering brakes through the existing force limit.

Support uses the current/linked room triangles and enabled placed-body
triangles or spheres, including streamed model payloads and live model frames.
It follows the sphere collider's two-sided triangles and rejects slopes whose
absolute up-normal component is at most 0.5. The grid broadphase includes the
segment's vertical extent, not just the foot point. No state or asset/save
layout is added. Stunned/hit actors, airborne motion, corpses, movable products
and flyers retain their physical motion. Bite/lurk recoil still follows the
existing controller approximation.

This is not a reconstruction of Land AI 2.6, its AREA_PLANE behavior, authored
jumps, route search or dodge decisions. Native and portable guard fights have
different paths and damage. The measured claim is avoiding the unsupported
walk into HDKEE's pit while retaining ordinary combat, key collection and the
Temple regression. Full-game performance remains open.

## Bound horizontal ropes (N5)

AC06 retains AC05's actor/pickup definitions and adds twelve bytes to each
rope record: event index (signed 16-bit), flags (vertical=1, no-gravity=2),
across damping and along damping (two floats). Full rope records are 48
bytes, big endian. Endpoints are in the direct body's unscaled parent frame,
with the rope's own placement baked into them; root ropes use world space.
The converter emits AC06 when any rope is parented or horizontal. AC05 and
its fixed vertical controller remain supported. Indirect nonbody parents
fail conversion explicitly. The scene bindings validate the source geometry
and check every enabled ancestor before offering a rope for capture.

The bull-ring's native horizontal controller is independently measured from
no-input physics substeps. Along-axis damping is the authored value divided
by mass; tangential damping uses the across value divided by mass. Radial
feedback uses 1500 per second squared toward the authored orbit, damping 30
per second and a centripetal term twice tangential speed squared over radius.
It cancels the radial component of passive gravity/air drag. Endpoints are
trimmed inward by the player's radius. Capture is checked after free physics
substeps while moving toward the segment. Enter/exit actions use the bound
event; disabled parents exclude capture.

After a fresh jump's first attached substep, horizontal release adds one
unit/second away from the rope and starts the existing recapture cooldown.
Legacy AC05 retains its accepted fixed vertical controller. AC06 vertical ropes
integrate movement force, air drag, authored axial damping and gravity flags in
ten substeps, retaining final vertical velocity after input release. Endpoint
clamps clear relative axial speed; orbit and forward release remain
unchanged. The native stopping check matches within 0.000313 units, and ordinary
Cat input now reaches the upper exit ledge. See
[vertical-rope evidence](evidence/N5/vertical-rope-damping/RESULT.md).
Attached player position/velocity/index and event/path state already fit
SV05; no snapshot extension is needed. Asset IDs distinguish new bindings.

`check_rope_segments.py` seeds one native player state and supplies external
native parent samples. It isolates the C dynamics from scripted-path fidelity;
it is not a normal-controller or complete-scene proof. Normal progression and
attached ROM restoration are checked separately by `bull_rope.sh`.
Paths retain authored initial forward/backward direction through initialization,
level reset and event-tree reset. Reverse toggles the current direction of each
nested path; forward/backward remain absolute commands. The converter keeps
direction independent of conveyor rotation and rejects invalid explicit values.
Cat's ordinary trigger now moves its previously clamped fling cart. The
subsequent parabolic correction passes the crossing and reaches the balloon
shelf. See [path-direction evidence](evidence/N5/path-directions/RESULT.md) and
[bounce evidence](evidence/N5/parabolic-bounce/RESULT.md).

The production scene samples parent geometry between its once-per-tick body
poses. Bounce paths now use the native periodic parabolic arc; the local cart
displacement check stays within 0.000211 units. Complete input/contact/camera/
end-cap fidelity remains open. The measured no-input windows do not establish
all rope states.

## Ordinary null controllers and force ownership

Ordinary intelligent actors with a null controller use ACTOR_MOVABLE; particle
product subtrees retain their own backend, and typed pickup/timed factories
retain priority. Movables sample enabled directional fields and event-bound
acceleration during their ten physical substeps. Actor activity includes the
body's authored additional active rooms. Native force participation of other
AI/corpse controllers remains open. See the scoped
[movable evidence](evidence/N5/movable-forces/RESULT.md).

Passive actor queries derive the physical owner's body from its event and
exclude that body plus attached descendants. Other objects still query those
solid meshes. No additional persistent actor or snapshot fields are needed.

### Frictionless room surfaces

Ordinary movable actors can slide on static room triangles whose level TSM/SAT pair specifies zero kinetic friction. The optional `ICE1` gameplay trailer stores one bit per texture after any bonus objectives. Existing gameplay records and save IDs remain compatible. The proven Circus launcher behavior, native return-side difference and six-stage regression results are recorded in the [ice ramp evidence](evidence/N5/frictionless-surfaces/RESULT.md).
