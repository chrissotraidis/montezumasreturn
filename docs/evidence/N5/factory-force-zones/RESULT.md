# Cat Caves factory fields and conveyor admission

22 November 2026. **Scoped force/conveyor component verification passes.**
Native observation, production-C vector comparison, host tests and two asset-free N64 component ROMs pass. Full Temple
regression passes. Full Cat Caves conversion still fails explicitly at the
LAVFACT particle-emitter constraint; no Cat Caves N64 normal-entry or
completion pass is claimed.
Candidate 20 remains the verified owner playtest build. Full N5 stays open.

## Native behavior

A fresh unmodified Cat Caves first-key route ends in CKWHALLZ at input 7005,
with 6,600 points. The read-only observer forwards the original point-radial
evaluator and records its arguments and result. A fresh control without that
observer matches all 7,006 campaign rows except wall elapsed_ms.

RPKING first has nonpositive health at tick 6583. Its authored DIE_ACTIONS
schedules RPFORCE after 1.25 seconds. The detached product appears at tick 6635;
its field stays fixed at the observed world frame. The guardian disappears
after tick 6652, while the product persists through tick 6676. The product's
first/last stage times are 112.196228 / 113.196312; it is absent at 113.220314.
This supports the authored one-second lifetime independently of the emitter.

The observer captures **232** evaluations for Max, mass 100, from ticks
6635–6658. Max then leaves the field before its parent expires. The local
field origin is (0,-1,0), magnitude 100 with falloff enabled; impulse is zero.
The force points outward from the transformed origin, including upward force.
The production event callback matches every captured vector with maximum
absolute force error **0.0009765625**, within the 0.002 tolerance. Multiplying
magnitude by 0.9 supplies a rejected negative control (worst error 582.554199).
This is local field-force agreement, not whole-player native trajectory parity.

## Implementation being verified

A bounded factory slot can now hold a stationary, finite-lifetime body object
with force-zone children. ACTOR_TIMED uses the existing saved remaining-life
fields and recursive event removal. It does not integrate gravity or AI.
DIE_ACTIONS factory production messages join the death-onset action list,
retaining their authored delay. Existing body shrink/lifetime parameters remain
in the actor adapter. Unsupported moving or unbounded products fail explicitly.

Optional `forces.bin` (MR64FZ01) binds point-radial acceleration parameters to
event/body frames. Its checksum contributes to save identity when present.
The runtime rejects missing/malformed field metadata, duplicate bindings,
unsupported flags and nonfinite parameters. Queries check enabled ancestry,
local box containment and the posed field origin. Overlapping contributions
accumulate. At squared radius below 0.1 the contribution is zero; otherwise the
scale is magnitude/radius or magnitude/radius-squared with falloff. Player
integration adds mass times acceleration at each ordinary physics substep.
Native scalar-helper boundary observations from the earlier axis investigation
are supporting context; this slice does not claim new point-specific native
boundary or non-player-body coverage.

The actual three parsed factory products are RPFORCE, PZFORCE and beatit in
RPPUSHZ/PUSHZ/CPPUSHZ. A private RPPUSHZ-only conversion diagnostic emits the
real force, timed actor and production bindings, including the 1.25-second
onset delay. Its parsed level intentionally contains one room with external
links removed; it is **not** the full-level converter or a normal-entry proof.
The timed actor has kind 4 and lifetime 1; the field binds event 12 to parent 11.
The component has no missing targets and retains four unhandled light messages.

## Current checks and remaining work

All **118 host tests** pass. The actual N64 component ROMs report
`ok point force synthetic` and `ok timed factory lifecycle`. They exercise
production queries and loader rejection, field enablement, fixed position,
one-second expiry and halfway snapshot restoration. They submit zero graphics
frames and do not establish gameplay rendering. Existing snapshot formats stay
unchanged; the new optional logical metadata intentionally changes save identity
only for levels that contain it.

Fresh Temple/T2 exports preserve all **15 / 17 binary bundles** respectively;
neither adds forces.bin. Existing assets and the supplied extraction are intact.
The frozen engine passes full Temple: 26,529 exact states, native event order,
regeneration, all 13,483 completed frames, 31.258287 fps and 6,449,152 bytes.
Audio and residency pass. All four AV images match candidate 20 and were
inspected. Shared T2 AV/Pak passes 33,927 exact states, all 23,937 completed frames,
30.918415 fps and 6,273,024 bytes. All four AV images match candidate 20 and
were inspected; residency/audio pass. Both 11,707-byte generations and the
512-byte unrelated sentinel survive the round trip. The entire Pak matches
candidate 20 byte for byte (SHA-256
ca9127e315378f2e2486f457d85beb14b4fe148290bb3a613fdf214e653535f5).
Newest and corrupt-newest fallback fresh-process continuations each pass
7,080 states and clean audio, preserving read-only media. All 16 reader images
match candidate 20 and each other and were inspected. Actual Cat Caves normal
entry/gameplay remains pending. The next conversion blocker is LAVFACT: two initially active periodic emitters
with periods 5.1 / 4 seconds, product lifetime 5 seconds and child objects.
Their bounded continuous pool and child effects need support. Parsed children
are a point light (intensity 100) and a delayed lavabal2.wav point sound
(volume 0.65, pitch 0.5, delay 0.8); neither is a damage-zone child. Native
census already contains two physical products, retained for trajectory and
visibility/lifetime analysis. Their inactive intervals must be considered
before claiming a lifetime-based capacity bound.

Private artifacts are under
`build/n64/diagnostics/cat-point-force-20261122-1` (native observer/control,
vector captures, negative control, component metadata, N64 ROMs and logs,
frozen source and running Temple proof). The initial native output resolved
through a shared ref symlink outside the worktree's build root and was refused;
the corrected run uses its own diagnostics directory. Initial host-link and
ROM include-path setup failures remain retained. The first one-room diagnostic
retained an external link and failed; the corrected isolated component's scope
is explicit above. None of these setup failures is counted as a gameplay pass.

A fresh native TURTLE route reaches its far shore at tick 10343 with 7,600
points. The production C path kernel matches **3,614 active poses per conveyor**
(**7,228 total**), driven by ordinary native dt and observed room activation.
No path distance or pose is injected. The unequal-radius conveyor has rotate
radius 1 / move radius 0.1; the other has radii 2 / 2. Maximum position error
is **0.000031**, and maximum matrix error is **0.0000201129**, within 0.0005.
Initial position and orientation identify both roots separately from their
scaled children; all subsequent matrices confirm that mapping. Replacing the
0.1 movement radius with an equal radius of 1 is correctly rejected by the
native comparison, with maximum position error 0.8999996.

The converter now admits independent positive phase/translation radii. Four
focused conveyor tests pass. The accepted production objects.bin is byte-identical
to the private hypothesis used for the native fit. Production Cat Caves conversion
then stops at the separate particle ON/OFF-burst constraint. Neither the earlier
hypothesis nor the accepted path admission establishes full conversion. Final
Temple/T2 exports still preserve all 15 / 17 binary bundles. The engine freeze
is unchanged; only converter admission and its test changed after that freeze.

The existing passive C kernel also matches both retained native fireball
trajectories when driven by native dt and active/inactive intervals: 5,162 /
5,231 samples, maximum printed position/velocity error 0.00000096. Only 5 / 74
updates are active, so this establishes those short launch intervals and long
freezes, not a complete five-second lifetime or continuous emitter capacity.
Authored initial state is used; no ongoing position/velocity injection occurs.
The native child point light and delayed sound still need runtime support.

The previous seven baseline viewers, dense 775-image routes and controls keep
their earlier evidence scope; they are not claimed as fresh runs in this slice.
Candidate 20 remains the owner build. No new Temple package is necessary for
this unfinished later-level component. Physical hardware/input/listening, owner
acceptance, whole-Cat conversion/playthrough and full N5 remain open.

The final 118-test run follows correction of one test fixture: a nested-field
rejection case had accidentally been modelled as a top-level static field.
The corrected fixture has a real parent/child topology. The failed test run is
retained; no engine change was needed to make that intended case pass. Final
source manifests cover 638 runtime/tool/test/format files. All runtime engine
bytes are frozen before the production runs; the later converter admission and
test-only topology correction are recorded separately, with final asset parity.
