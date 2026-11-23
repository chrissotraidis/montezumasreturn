# Continuous fireball foundation — in progress

Current admission: [normal Cat entrance](../continuous-retail-entry/RESULT.md)
now converts the complete scene and runs an exact host/ROM input prefix. The
first Tony fight stalls; no fireball area or full-level completion is accepted.
Older conversion-guard statements below are historical. Candidate 23 remains
the owner build and full N5 stays open.

Latest slice: [compact continuous-product saves](../compact-particle-saves/RESULT.md)
preserves the 82-product stress case in two actual Pak generations, with fresh
readers/fallback and existing Temple continuation. It does not admit normal
Cat conversion or establish a production resource bound. Candidate 23 remains
the owner build; older implementation/timing entries below are historical.

## Stationary native holds reproduce growing hidden products

Two ordinary controller runs reuse exact prefixes of the existing native
wind-gate route, then release every key for 180 game seconds. No player or
product poses are injected. Both remain in CCBHALLZ with three lives and
unchanged health. They use the same read-only BLOW2Z entity observer.

- Hold at input 5,082 preserves 5,081 prefix states exactly. Over 180.028 seconds,
  the observed live product count peaks at three and ends at two, with active
  product updates. This position does not reproduce accumulation.
- Hold at input 5,244 preserves 5,243 prefix states exactly. Over 180.027 seconds,
  live products grow from **2 to 82**, all at distinct observed addresses. Both
  factories are active/on throughout all 11,250 held ticks; products have
  **zero active updates**. Existing products retain identical position/velocity
  across adjacent ticks. This position reproduces continued spawning while
  hidden products freeze. The 82 includes the two initial products.

The second held player settles at approximately `(60.8585, 36.5116, 249.6104)`;
these are observed coordinates, not injected setup. The original route contains
both factory-active/product-inactive and factory-inactive/product-active rows.
Newborn inactivity also contributes to raw mismatch counts; it does not explain
the sustained frozen span. A shared visibility mask is therefore invalid.

This disproves a small pool bound inferred from the moving route or first hold.
It does not establish infinite growth or the original allocator's eventual
failure policy. Keep the full Cat conversion guard and explicit exhaustion;
never overwrite a live product to conceal capacity loss. Next determine the
native allocation and checkpoint/transient behavior before selecting an N64
resource/save policy. Full Cat gameplay and N5 remain open; this is native
behavior evidence, not a new N64 level completion.

Private evidence: `native-hidden-camp-{1,2}/hold-route-audit.json`,
`native-hidden-camp-{1,2}/accumulation-audit.json`, both original entity/campaign
CSVs, `native-hidden-camp-route-{1,2}.py` and
`native-activation-direction-audit-1.json`. An initial first-hold report had an
incorrect frozen-accumulation label; that report is preserved as
`accumulation-audit-initial-label-invalid.json`, and the corrected report records
the bounded observed outcome. Current owner package is candidate 23; older
variant/timing entries below are historical.


Latest scoped Temple lighting results are in the [lighting-cost report](../room-lighting-cost/RESULT.md):
30.292087 completed fps / 7,256,064 bytes on the latest frozen source, exact
states and four reference AV images, with local hitches/fidelity still open.
The lighting variant's earned Pak/fresh reader and consecutive images pass.
[Point-frame admission](../point-light-geometry-basis/RESULT.md) has native and
full host Spikes evidence; actual Spikes ROM/Pak/AV verification is running.
Owner candidate 20 remains unchanged. Older failed timings below retain their
original variant scope; full Cat conversion/full N5 remain open.

This component foundation is developed on `codex/n64-continuous-fireballs`,
based on `f8d3dd2`. Production conversion still rejects Cat Caves LAVFACT.
Candidate 20 remains the owner playtest build. Full Cat Caves gameplay and N5
are open; only Temple and Spikes have verified default-level completion.

The private evidence root is `build/n64/diagnostics/cat-lava-20261122-1`.
Original-derived studies, retail traces, assets and ROMs remain ignored.

## Native observations

The ordinary Cat Caves wind-gate controller reaches PUSHZ at input 19,719.
Fourteen fireball lifetimes were observed. Existing portable passive physics
matches 27,841 native samples / 2,542 active samples within 0.00001025 world
units using authored initial state and native dt/activity, without ongoing
pose injection (`motion-fit.json`). Ten substep factory clocks reproduce
all 19,720 timer values per emitter and all 14 birth ticks exactly
(`clock-fit-substeps.json`). The rejected whole-tick clock experiment is
retained: matching birth ticks alone hid timer drift.

Products first move on the tick after birth. Product and factory visibility
masks differ; 657 native activity mismatches disprove a shared-mask assumption.
The two children of each product are a point light and point sound, with zero
parent-frame error and zero activity mismatches across 28 bindings. Light
intensity mapping and sprite rendering require further integration/evidence.
Both source lights also contain five-key RGB controllers, with periods 2.0 and
1.5 seconds; a fixed-color light would omit authored behavior. The observed peak of two products per emitter is not a
formal worst-case bound: hidden products freeze while factories can advance.

## Implemented and checked

The PT02 prototype retains the PT01 prefix and adds explicit continuous-emitter
metadata. Separate product/factory activity, ten-substep clocks, next-tick
newborn motion, recycling and cumulative births beyond the configured live
budget are covered by a synthetic host/MIPS probe. Exhaustion returns an
explicit failure and never overwrites a live product. Light and sound bindings
require descendant templates. Light controllers must bind before ticking, and
sound requires a bound audio callback.
The sprite flag now admits uniform-scale, camera-facing geometry.

SV05 feature bit 32 serializes continuous emitter clocks and sparse live slots,
including lifetime, scale, body state and sound activation/pending/elapsed state. Read validates all
records before applying them, rebinds static definitions, derives the occupied
extent and invalidates transient physics caches. The synthetic continuation
reproduces byte-identical saves after restore and another 20 updates. Forged
checksum-valid slots, emitter indices, lifetime/scale/boolean/room fields,
feature flags, counts, duplicate slots and non-finite values are rejected
without changing the state.

The actual MIPS test first exposed an ordered NaN comparison CPU exception.
The decoder now rejects non-finite IEEE bit patterns before comparisons; quiet
NaN, signaling NaN and infinity all pass the negative tests on the rerun.
The original failing ROM/log remain retained in `snapshot-ares-1`.

- `snapshot-ares-2/log.txt`: `DONE ok continuous particle scheduler`, zero
  submitted graphics frames. This is component evidence, not rendering proof.
- `host-tests-snapshot-2.log`: all 119 host tests pass, 19.591 seconds.
- `snapshot-asan-3.log`: focused AddressSanitizer/UndefinedBehaviorSanitizer
  probe passes (leak detection disabled for process-lifetime fixtures).
- `legacy-save-compatibility/result.json`: instrumented base/current legacy
  probes emit identical serialized bytes, 487,242 bytes for the standard
  fixture and 147,144 for the sparse/dense fixture. PT01 clearing and legacy
  feature layouts remain covered. This is not fresh Controller Pak evidence.
- `snapshot-source.json`: hashes of the runtime and test sources used.

The first host snapshot crash was a missing `events.inside` synthetic fixture
field and was corrected. A full host invocation with system Python failed
an import requiring newer Python; the documented private Python rerun passed.
These failed logs remain available.

## Sound observations before integration

A private read-only voice-descriptor observer (`native-sound-wrapper.py`)
records all 14 product sound lifetimes. `sound-runtime-native-sound-4.json`
confirms 19,720 campaign rows identical to the first native reference except
wall-clock telemetry. Activation requests queue the authored 0.8-second delay;
observed completion is 0.80000004 seconds at 16 ms ticks or 0.7920000066 seconds
between sampled endpoints at 24 ms ticks. These samples do not establish
sub-tick onset precision. A delayed request can finish idle when out of range,
then change to playing on a later proximity trigger. Re-activation queues a
new request; it is not a single sound scheduled relative to product birth.

Private function studies identify deactivation cancellation of pending voice
requests. The descriptor can retain its queued-state marker after cancellation,
so that marker alone cannot prove a timer is still counting. Runtime queued /
playing markers are component observations, not an isolated waveform attribution.
These findings motivated activation/pending/elapsed request fields in place of
the early reserved sound-played boolean; the implementation is described below.

Three preliminary observer runs are retained. The first omitted enemy ID
telemetry required by the controller; the second omitted anonymous platform
telemetry; the third reached the exact endpoint but its final verifier lacked
anonymous wind-key telemetry. The fourth includes those telemetry requirements and passes the standard route
verifier (runner exit 0).
None changes original gameplay callbacks or source data.

## Sprite rendering and delayed-request timing

The prototype renderer now replaces physical Euler rotation with a camera-facing
frame for `PARTICLE_SPRITE`, using the same pitch-clamped direction as the view.
Uniform scale is required by loader and pose validation. The ordinary PT01
drawing path remains in place. This does not admit the retail profile while
its light/audio children remain unsupported.

`n5_sprite_view` exercises the production pose and camera functions on actual
Tiny3D geometry with depth and backface culling enabled. All three framebuffer
captures in `sprite-view-ares-1` were inspected: front, yaw/pitch rotated, and
opposite/downward views retain the same square footprint and color orientation.
Each contains 4,096 visible pixels. Color interpolation differs in 641 / 358
pixels versus the first view; these are not pixel-identical captures.
The component ends `DONE ok sprite camera view frames=3`. The expanded MIPS
scheduler/pose test also passes (`sprite-ares-1`, zero graphics frames).

`native-sprite-1` passes the standard wind-gate verifier. All 27,841 observed
product rows use sprite mode 1 and scalar scale 1. Comparing production pose
matrices with the transposed native camera basis using ordinary player angles
matches 2,530 of 2,542 active samples within 0.00001. Twelve active samples
have a native camera-roll component that the current N64 camera does not
reproduce; maximum matrix discrepancy is 0.0201932508. The all-row diagnostic
also differs for dormant products and is retained in `sprite-fit.json`.
No exact native camera/rendering parity claim follows from these comparisons.
Camera roll remains a fidelity issue to resolve alongside final visual checks.

A direct pending-request-table audit (`native-sound-6`, standard verifier pass)
now separates the authored delay threshold from accumulated elapsed time.
`pending-fit.json` reproduces every pending/not-pending result across all
27,841 product rows, with maximum elapsed discrepancy 0.0000000602 (CSV decimal
serialization). The model resets and queues on activation, cancels on
deactivation, adds one whole native dt on the activation tick and each pending
tick, and completes when elapsed reaches the delay. A cancelled descriptor can
retain a queued-state byte after its event has been removed. The earlier
`native-sound-5` trace is retained: its field labelled remaining is the fixed
delay threshold, not the counting clock. It also passes the standard verifier.
This supplied the timing model for the audio hook described below.

All 119 host tests pass after the sprite change (`host-tests-sprite-1.log`,
21.109 seconds). `sprite-source.json` records the current runtime/test hashes.
A direct object-file make invocation used host rules and failed to find the
N64 headers; the production ROM target then compiled and linked successfully
(`sprite-production-build-1.log`). No new full
Temple/T2 regression, retail framebuffer or Controller Pak claim is made.

## Integrated sound component

The portable particle path now ticks sound requests before physical motion,
using the preceding parent pose. Activation queues a delay, deactivation cancels
and stops playback, expiration/clear stops the slot's voice, and reactivation
queues a new request. Mature sources query actual playback before requesting a
cue; an out-of-range source can retry on later proximity. A bound backend is
required explicitly before ticking a scene with sound children.

The effects adapter maps each bound template event to its converted point cue,
keeps template playback out of the ordinary static-object loop, and gives each
live slot a distinct voice owner. It updates position/gain, observes sample
completion, checks trigger range and stops the owned voice. No per-birth
allocation is introduced. The child event must descend from the emitter's
physical prototype. Full retail conversion remains gated by lighting.

The SV05 prototype now uses 152-byte sparse records: two booleans and an elapsed
float replace the initial reserved sound-played byte. This format has not been
packaged for owner use. Pending/active/elapsed invariants are validated before
application. Queued requests restore without rearming; synthetic continued
motion and request maturity serialize identically afterward.

- Production `particles_sound_clock` matches all 27,841 native pending-request
  samples, zero status mismatches and zero serialized elapsed error in
  `pending-c-fit.json`. The independent Python model remains separate evidence.
- `sound-ares-1`: expanded scheduler/sound/save component passes on actual N64,
  zero graphics frames. It checks missing backend, delay, preceding pose,
  sample completion feedback, hide/re-entry, expiration, clearing and queued
  save restoration. Address/undefined sanitizer probe passes (`sound-asan-1`).
- `n5_particle_audio` supplies a synthetic visibility/distance schedule through
  the real core and effects/mixer path, using the supplied LAVABAL2 sample.
  `sound-audio-ares-1` passes. Expected requests start at ticks 51, 150 and 350;
  gains 0.040625 / pitch 0.5 follow the authored descriptor and source distance,
  without a fitted gain. The source waveform comparisons have correlations
  0.99820 / 0.99856 / 0.99846 and SNR 24.36 / 25.34 / 25.05 dB. All three use a
  measured -3-sample alignment within the predeclared +/-64-sample bound.
  These comparisons cover 12,798 / 12,798 / 4,544 frames before scripted
  interruption/end-of-capture, not three complete sample decodes.
- The actual 191,488-frame AI capture has peak 1,269, zero clips, zero underruns
  and zero cache mismatches. The three checked inactive/pre-onset intervals
  contain exact zeros. Stereo channels match for this centered source.
  See `sound-audio-waveform-1.json` and `sound-ai-counters-1.json`.
- All 119 host tests pass after this change (`host-tests-sound-1.log`, 21.751 s).
  The updated codec again emits byte-identical legacy fixture streams
  (`legacy-save-compatibility-sound/result.json`, 487,242 / 147,144 bytes).

These are isolated codec/lifecycle component results. They do not prove normal
Cat Caves event order, perceived fidelity, native waveform equivalence or a
full-level performance/memory gate. The retail converter and source cue-field
aliases still need complete profile admission and full gameplay verification.

## Animated light-color controller foundation

The new portable `lights_key_step` controller gives each key an equal interval,
including the last-to-first transition, and wraps its clock at the authored
period. The caller freezes hidden lights by retaining their clock and color.
Definitions and state are checked before mutation. This controller is not yet
bound to live particles, serialized in their saves or applied to rendered
geometry; light bindings therefore remain explicitly rejected.

A fresh read-only native light-descriptor observer passes the standard wind-gate
route verifier (`native-light-1`) and reproduces all 19,720 reference campaign
rows except elapsed wall time. Fourteen product light lifetimes cover 27,841
rows. Production C supplied with authored keys/periods and ordinary native
activation/dt matches every observed color and clock: maximum RGB error
0.00000009, maximum clock error 0.000000004962. Changing the period to 90% of
its authored value causes 27,807 color mismatches. See `light-key-fit.json`.
No ongoing native color or phase is injected into the controller.

The first newborn descriptor is white with a zero clock. Its first active tick
advances the controller, then hidden periods freeze its color/clock. Descriptor
world position follows the preceding physical parent frame. Native intensity
is 100 for these lights. This does not yet establish the spatial attenuation
kernel or a Tiny3D radius conversion.

Private light collection studies also identify affected-room filtering (the
home room when no explicit affected-room list exists) and a maximum of eight
positive-intensity render lights. The current packed geometry has zero vertex
normals and baked diagnostic colors; the existing rendering flags do not enable
lighting. Correct scene binding therefore requires a geometry/shading path,
not just assigning the light colors to Tiny3D state.

`light-keys-ares-1` passes the actual N64 controller component with zero graphics
frames; all 120 host tests pass (`host-tests-light-1.log`, 21.259 seconds).
`light-key-source.json` records controller/test hashes. The existing native
`frame_54000` capture was converted to PNG and inspected (wind-channel view),
but this is not a new N64 lighting comparison or a native light-isolation image.

Original-derived studies and observer traces remain ignored. An early study
mistook the light virtual table at 0x470090 for code; that output is invalid and
is not used as behavioral evidence. The actual constructor is 0x470c7c, position
update 0x470b8c, color update 0x470950 and key controller step 0x47046c.

## Point-light spatial response foundation

The portable `lights_point_strength` now reproduces the examined native scalar
surface-lighting routine. It uses facing direction divided by squared distance,
with the material response equal to `0.05 * surface diffuse`. For a unit normal
facing the light, this produces approximately `0.05 * intensity / distance`;
using conventional inverse-square brightness would be incorrect. The distance
reciprocal retains 12 mantissa bits, matching the source lookup precision
without embedding the original lookup tables. The caller adds ambient and
performs final color clamping. The opt-in geometry path described below now consumes this function; retail
scene binding remains open.

An isolated private reference probe invokes the original surface shader for
1,170 light/position/normal/intensity/ambient/diffuse combinations, using reserved
guest scratch memory and a separate CPU context. All borrowed scratch and shader
globals are restored and checked. Its three ordinary initial campaign rows are
identical to the earlier short read-only math probe. This is synthetic original
function evidence, not an ordinary gameplay lighting trace.

`point-kernel-fit.json` passes with maximum normalized error 0.000000119715
(normalized by `max(1, abs(reference))`, tolerance 0.000002); maximum absolute
error is 0.000061 at large unclamped brightness. An inverse-square hypothesis
mismatches 546 cases. `light-point-ares-1` passes actual N64 direction/distance/
coincidence/invalid-input checks with zero graphics frames. All 120 host tests
pass (`host-tests-point-light-1.log`, 21.946 seconds).

The first isolated reference attempt used an invalid zero return continuation
and was stopped by the native runtime guard. The second uses its supported
private dynamic-return registration and validates the returned stack/context;
that run passes. The failing process and header-only CSV are preserved.
No original executable, extraction or shared runtime source was edited.

The examined scalar shader does not consume the light RGB fields from its
copied records. Any RGB contribution in another rendering path still requires
separate evidence; the verified color-controller state is retained as its own
requirement. Retail geometry export/normal auditing, light/save binding and actual scene
output remain open. BLOW2Z contains 154 source faces / 259 vertices;
most use ambient 0 and diffuse 1, while the fireball model uses ambient 0.5.
These counts do not establish the final packed geometry or runtime budget.

## Opt-in geometry shading and fenced buffers

The renderer now has an explicit material-aware batch path. `MR64LM01` carries
a 16-byte header (material count u16 at offset 8, remaining header bytes zero)
and 32-byte records: normal, albedo (three f32 each), ambient and material
response (one f32 each), all big endian. Material records must have finite,
nonnegative coefficients and a unit normal within 0.001. The current material
budget is 4,096 records. The packed vertex normal field selects a material;
0xffff retains the original RGBA. Legacy scenes do not bind this path.

`level_draw_lit_batches` transforms positions into world space and normals by
inverse transpose, sums the verified scalar point contributions before ambient,
applies albedo and preserves alpha. It shades copies in two bounded uncached
vertex buffers, with explicit RSP fences before reuse. Whole-draw capacity and
triangle indices are checked before shading; bad material indices fail before
commands reference the scratch buffer. Failed draws leave pool occupancy
unchanged. There is no per-frame allocation and source geometry stays unchanged.
The caller supplies the ordered room-filtered light list (up to eight).

`n5_lit_geometry` exercises production material decoding and batch drawing on
actual Tiny3D geometry. Final `lit-geometry-ares-6` completes 16 frames with
eight framebuffer captures. All were inspected, directly or through identity
to previously inspected images. `check_lit_geometry.py` passes:

- The light moves left / center / right. Brightness centers move from 151.69
  through 159.97 to 168.27 pixels; every view retains 11,449 visible pixels.
- The centered image after eight asynchronously queued draws is pixel-identical
  to its initial image. A shear that leaves the plane unchanged also preserves
  every pixel, checking inverse-transpose normal handling.
- A reflected transform remains visible with the same footprint. Its 1,372
  differing pixels reflect changed triangle interpolation; it is not claimed
  pixel-identical to the unreflected view.
- Duplicate materials at indices zero and one render identically. The 0xffff
  bypass retains a blue surface, while zero active lights produce only the
  gray ambient response. Dictionary header/size, material index and exhausted
  buffer rejection are exercised on N64.
- The fixture uses a 64-pair-per-slot pool: 4,096 allocated bytes, peak 52 pairs.
  These are component buffer counts, not a full-game memory/performance result.

The first captured shear view was blank although the ROM reported success.
The fixture had reused an unfenced model matrix; immutable per-frame model
matrices corrected it. A framebuffer coverage assertion now rejects such a
blank view directly. The failing ROM/captures remain in `lit-geometry-ares-1`.
Subsequent captured normal/queue cases are byte-identical across reruns.

The existing unlit `n5_render` component passes all eight room-coverage cases
and both backface cases (`unlit-render-ares-1`, ten frames); representative
captures were inspected. The material/shader primitive component also passes
on N64 (`lit-materials-ares-1`). All 120 host tests pass after the final runtime
change (`host-tests-lit-geometry-2.log`, 22.013 seconds).

The opt-in converter support described below exports this dictionary and material
indices. Room and object draw dispatch do not yet select it for retail scenes. Live particle
light state, affected-room selection, native light ordering and persistence
remain to be connected. There is no new retail framebuffer, full Temple/T2,
Controller Pak or full-level speed/memory claim from these synthetic views.

## Opt-in material export and native face-input study

`MaterialTable` now emits the validated `MR64LM01` dictionary. It normalizes
normals, deduplicates complete records and rejects nonfinite fields, zero normals
and budget exhaustion. `Converter.batches` accepts an explicit normal callback;
there is no implicit choice of retail shading mode. Normals travel with UVs
through splitting and edge conformance, then enter packed-vertex deduplication
along with the material index. The default exporter retains its original bytes.

Three focused tests cover legacy pairing/padding, dictionary validation,
material-aware deduplication and normal interpolation through mesh/UV splits.
All **123 host tests pass** (`host-tests-material-export-1.log`, 22.361 seconds).
Fresh Temple and Spikes conversions retain all **15 / 17** binary bundles
byte-for-byte against the accepted factory-force export
(`material-legacy-assets.json`). This is conversion evidence; no new complete
Temple/T2 runtime or Pak replay is claimed from it.

The initial native observer hooked an exported scalar function but missed raw
calls. An entry-thunk observer then captured 219 scalar samples, and a separate
cached-face observer captured 494 samples. The cached path uses one face normal
and a representative plane point. Comparing the transformed normal, plane
equation and ambient/diffuse coefficients against source room faces matched
208 samples within 0.001 plane units: 123 BLOW2 and 85 PUSHZ, maximum plane
error 0.000583. Other samples remain unmatched; this is scoped evidence rather
than a complete normal audit. The scalar capture includes invalid coefficient
values and is not used to select the retail vertex-normal policy. All observers
forward the original function and use private archives; failed probes remain.

A private BLOW2 flat-face diagnostic export now contains 43 material records,
12 batches, 260 triangles and 276 packed vertex pairs, with no texture warnings
(`lit-retail-room-1/manifest.json`). Its `MR64LG01` container is deliberately
separate from production level/object formats. `n5_lit_room` loads this geometry,
the dictionary and seven real CI4 texture assets from a separate private DFS.
It uses one fixed diagnostic camera and four point-light states; this is not
ordinary gameplay or a complete native light list.

`lit-retail-ares-1` completes four frames on N64. All four framebuffer images
were inspected. Moving the point changes 28,750 pixels; zero intensity changes
6,664 pixels from the initial lit view. Returning the point to its initial state
restores every pixel. The room uses 276 pairs per fenced slot (17,664 total
scratch bytes), 43 materials and seven textures. These are component allocation
counts, not full-level memory or performance measurements. The zero-light view
is intentionally mostly black because its surfaces have zero ambient response;
this component does not establish that reported black-texture defects are fixed.

The cached native observer completed the wind-gate verifier. Its first 19,720
campaign rows match the scalar-observer run in every field except wall elapsed
milliseconds. It omitted close-on-stop, so post-route rows are retained and
excluded from this comparison. `face-input-fit.json`,
`native-normal-campaign-comparison.json` and `lit-retail-check-1.json` record the
scopes. Production Cat Caves admission still rejects the unsupported periodic
particle profile, and normal gameplay fidelity remains unproven.

## Live particle-light state and sparse restoration

PT02 now validates each light descendant independently from its sound child.
`particles_bind_light` validates and copies its authored keys while the pool is
empty. An unbound light prevents a tick before any scheduler mutation. Births
start white and inactive at the authored child position; their first product
update advances the controller. `particles_light_step` updates before parent
physics, using physical Euler/scale and the preceding position. Hidden lights
freeze position, clock and color while becoming inactive. `particles_light_point`
returns an active positive-intensity light only for its authored home room. It
does not establish the renderer's full light ordering or affected-room overrides.

The production step matches **27,841** native light samples across 14 product
lifetimes: no activation mismatches, zero position error, maximum clock error
4.962e-9 and maximum RGB error 9e-8 (`live-light-native-fit.json`). This check
supplies observed preceding parent positions and the authored zero Euler spin /
unit scale; it verifies the light step, not an independent full gameplay replay.
The existing passive-motion comparison remains separate.

SV05 feature bit 64 is required exactly when the loaded continuous particle
configuration includes lights, and requires bit 32. Light-bearing sparse records
append 29 bytes after their 152-byte base: active u8, clock f32, color 3 f32,
and preceding-parent child position 3 f32. Other records and legacy scenes retain
their prior encoding. A configured light therefore uses 181 bytes per live slot.
The previous position cannot be reconstructed from the already-updated actor
position during load. The validator rejects invalid booleans, clock range,
negative/nonfinite colors, nonfinite positions and a missing feature bit before
applying any state.

The synthetic probe covers birth order, hidden freeze, home-only influence,
missing/invalid controller binding, exact restore-plus-eight-tick continuation,
and nine checksum-valid light-state corruptions without mutation. These checks
pass on N64 (`live-light-ares-1`, `DONE ok continuous particle scheduler`, zero
graphics frames). ASan/UBSan also pass (`live-light-sanitize.log`; leak detection
disabled for process-lifetime fixtures). All **123 host tests pass**
(`host-tests-live-light-1.log`, 21.546 seconds).

Instrumented legacy fixtures remain identical after this extension:
`legacy-save-compatibility-light/result.json` records 487,242 / 147,144 serialized
bytes and their unchanged SHA-256 values. No new-feature Controller Pak write,
retail scene dispatch, full-level memory/speed or framebuffer claim follows from
this state component. The earlier four room captures used diagnostic point
inputs; they do not yet consume the live scene light list. The current in-memory
particle/definition structures also grow; full-level footprint must be remeasured
before admission.

## Authored particle-light controller tables

`compile_particle_light_keys` now exports original point-child color controllers
as `MR64PL01`: a 16-byte header (count u16, six zero bytes), followed by 108-byte
records. A record stores event u16, reserved u16, count u32, period f32 and eight
RGB keys (three f32 each). Unused keys must be zero. Constant white is represented
by one white key. The current particle profile rejects nonwhite base colors,
intensity controllers, affected-room overrides, non-key color controllers and
nonzero controller phase rather than silently omitting those behaviors.

`lights_keys_decode` rejects nonfinite IEEE patterns before float comparisons.
`particles_bind_light_table` validates the entire table, unique event identities,
all record fields and complete emitter coverage before copying any controller.
Missing, duplicate and unreferenced descriptors fail atomically. Binding requires
an empty pool and does not allocate per-frame storage or admit retail scenes.

The two real LAVFACT child controllers export as 124-byte isolated tables with
2.0 / 1.5 second periods (`retail-light-keys-1/manifest.json`). Their event 2
mapping is synthetic for the isolated test. A host probe now loads those actual
binary tables through the production binder, then applies the production light
step. All **27,841 native samples** retain the same errors as the previous
comparison: zero position/activation errors, maximum clock error 4.962e-9 and
RGB error 9e-8 (`bound-light-native-fit.json`). Parent poses remain supplied from
the observed preceding frame; this is not an independent full-game replay.

Five exporter tests pass, including two new controller-format tests. All **125
host tests pass** (`host-tests-light-table-1.log`, 21.512 seconds). The expanded
N64 scheduler component rejects malformed headers, events, count/period/color,
nonzero unused keys, duplicate/unreferenced records and an invalid final record
without partial binding (`light-table-ares-2`, zero graphics frames). The focused
ASan/UBSan probe passes with leak detection disabled for process-lifetime fixture
allocations (`light-table-sanitize.log`). There is no new framebuffer, Pak or
full-level runtime/memory claim from the table checks.

A script inventory finds **35 placed light descriptors plus two particle-light
templates** in Cat Caves: 32 point, two infinite directional and three planar
fill. Seven use key colors, six use multiply color controllers and three have
intensity flicker; 16 have affected-room overrides and four start with zero
intensity fraction (`cat-light-inventory.json`). These source descriptors do not
represent a maximum simultaneous live count. Full scene selection, controller
coverage and rendering must account for them before Cat Caves admission.

## Planar, fill and infinite-directional scalar lighting

`light_point_t` now includes an explicit kind and direction; zero-initialized
legacy point descriptors retain kind zero. `lights_source_strength` dispatches
point, planar, planar fill and infinite directional contributions, and the
production batch shader consumes that typed list. No serialized material or
particle/save record changes here.

Planar lighting uses the front-facing negative normal/direction dot product and
the reciprocal quantized distance to its plane. Fill uses that plane distance
without surface-normal attenuation and affects either side. Infinite directional
uses the front-facing dot product without a distance term. The plane reciprocal
uses the same 12-bit mantissa convention as the verified point kernel. Unsupported
kind 1 and zero-distance planar singularities reject explicitly; singular inputs
are not covered by the current native comparison and remain an admission concern.
Authored directions still need normalization/transformation by the scene loader.

A private isolated native shader probe tests **1,170 samples per kind / 3,510
total**, including positive/negative plane displacement, front/back normals,
13 distances, five diffuse values, two ambient values and three intensities.
Maximum normalized error is 1.550e-7 (planar), 1.000e-7 (fill) and 8.000e-8
(infinite directional), below the 2e-6 threshold (`other-light-fit.json`).
Reserved guest scratch and shader globals are restored; the three initial
ordinary campaign rows remain unchanged except wall elapsed time. Original
function studies and all generated probe output remain private.

The expanded `n5_lit_geometry` completes 19 frames with 11 captures
(`other-light-geometry-ares-1`). Three new images were directly inspected: fill
is uniformly white, infinite directional is uniformly gray (RGB 156), and the
back-facing planar case is pixel-identical to ambient-only (RGB 24). Each retains
11,449 visible pixels. The eight earlier point/unlit/normal/buffering captures
remain pixel-identical to the previously inspected final component
(`other-light-point-identity.json`). The updated checker passes all cases
(`other-light-geometry-check-1.json`).

The privately exported BLOW2 room component also completes four frames with the
expanded source structure (`other-light-retail-ares-1`). All four images are
pixel-identical to the earlier inspected point-light room views
(`other-light-retail-identity.json`); this checks compatibility, not a new full
retail light list.

The scalar/material primitive also passes on N64
(`other-light-materials-ares-1`, zero graphics frames). Host tests cover plane
sides, backface rejection, distance-independent directional intensity, invalid
kinds/directions and singular rejection. All **125 host tests pass**
(`host-tests-other-light-1.log`, 21.486 seconds). These kernels still require the
complete scene light list, affected-room rules, ordering, default light and
controller integration; no full Cat Caves, Pak, memory/performance or hardware
claim follows from this component.

## Room light selection and the eight-light cap

`lights_select` consumes a default descriptor plus candidates already ordered
by their active-list traversal. It filters inactive entries, then applies the
resolved affected-room override or the home-room rule. Room -1 represents the
native null-room query and includes all active candidates. The default light
comes first, and only positive intensities strictly above float 0.0001 consume
one of eight slots. Negative, zero and threshold-equal intensities do not
consume capacity. All input is validated before replacing the output/count.

A private probe calls the actual native collector and light-record baker with
controlled lists: two candidate orders, three room queries, three default-light
intensities and eight activation/room/intensity patterns. All **144 counts and
ordered identity lists match exactly** (`light-selection-fit.json`). Cases cover
overrides that exclude home, empty resolved overrides, inactive candidates,
threshold-adjacent intensities, negative intensity and more than eight eligible
lights. Guest scratch and list/default globals restore exactly; the first three
ordinary campaign rows remain unchanged except elapsed wall milliseconds.
The real default descriptor is point kind / intensity zero at that sampled
initial tick; this does not prove it remains zero throughout gameplay.

Native activation appends a newly active light at the front of its linked list;
the collector traverses from the opposite end. Thus collection is oldest-active
first. Removing and reactivating a light moves it after lights that stayed active.
Tracking those transitions and their order across saves remains scene work;
source event order alone cannot establish native priority. The source constructor
also converts an empty or wholly unresolved authored affected-room list into
home-room fallback. An explicit empty resolved override in the low-level collector
probe is not the authored empty-list behavior. All 16 Cat Caves overrides resolve
to existing rooms (`light-affected-resolution.json`, no unresolved entries).

The synthetic N64 light component passes cap/filter/override cases and rejects
invalid fields atomically (`light-selection-ares-1`, zero graphics frames).
The geometry component now obtains its draw list through the selector and
completes 19 frames / 11 captures (`light-selection-geometry-ares-1`). All 11
images are pixel-identical to the previously inspected typed-light views,
and the image checker passes (`light-selection-geometry-identity.json`,
`light-selection-geometry-check-1.json`). All **125 host tests pass**
(`host-tests-light-selection-1.log`, 22.288 seconds); the focused ASan/UBSan
probe passes (`light-selection-sanitize.log`). These are selector and synthetic
rendering claims, not a complete retail active-light list, full-level memory/
speed measurement or new Pak evidence.

## Shared activation order and restoration

`light_order_t` holds stable scene IDs in caller-owned storage, with a maximum
universe of 2,048 IDs. Activation appends, hiding removes, and a repeated desired
state leaves priority unchanged. `particles_bind_light_order` reserves one ID
per pool slot in that shared universe while the pool is empty. Static scene IDs
can interleave with those particle IDs; the order is not reconstructed by slot
or event number. No per-tick allocation or unbounded sequence counter is used.

The continuous scheduler changes membership on visibility transitions, removes
expired lights and preserves unrelated static IDs when clearing/resetting the
pool. A preflight consistency check rejects missing or orphaned reserved members
before changing particle state. Births remain inactive until their next update.
This does not yet establish normal gameplay's ordering of simultaneous static
and particle activation callbacks.

A private isolated probe calls the actual native activation handler through 64
controlled on/off/reactivation transitions with 16 stable identities. All complete
ordered lists match the portable manager, including orders longer than the
renderer's eight-light cap (`light-order-fit.json`). Guest scratch and list globals
restore, and three ordinary initial campaign rows remain unchanged except wall
elapsed time. Normal-gameplay transition sequencing remains a separate claim.

SV05 bit 128 is required exactly when a shared order is bound, and requires bit
64. After the particle records it stores capacity, reserved particle-ID base and
count (u16 each), followed by ordered IDs (u16 each). Capacity/base must match the
loaded configuration. IDs must be unique and in range, and reserved membership
must exactly match live active particle lights. Validation covers the complete
record before applying any state. Unbound bit-64 scenes retain their old layout.
This stores interleaved static IDs; static controller/intensity state still needs
its own scene integration and persistence.

The synthetic pool test interleaves two static IDs with particle IDs, checks
hide/reactivate/expiry/clear behavior, restores a deliberately non-sorted order,
and reproduces byte-identical state after another eight ticks. Eight checksum-valid
ordering corruptions reject without mutation. These checks pass on N64
(`light-order-ares-2`, zero graphics frames) and ASan/UBSan
(`light-order-sanitize.log`, process-lifetime fixture leak detection disabled).
The pure order/light primitive also passes on N64
(`light-order-primitives-ares-1`, zero graphics frames).
All **125 host tests pass** (`host-tests-light-order-2.log`, 21.196 seconds).
The first broad run found a missing test-build dependency on the lights module;
the dependency was fixed before the final run.

Instrumented legacy save fixtures retain all 487,242 / 147,144 serialized bytes
and their prior SHA-256 values (`legacy-save-compatibility-order/result.json`).
This adds no retail framebuffer, complete scene-state/Pak, full-level memory or
performance claim. Runtime ownership, scene transition sequencing and static
light state remain integration requirements.

## Intensity flicker controller and visible replay

`lights_flicker_step` implements the authored scalar controller with explicit
value/velocity state and a caller-owned random stream. Each active update consumes
two 15-bit draws from the original 32-bit linear-congruential sequence: one adds
random acceleration to the bounded velocity, then the value advances and reflects
at its major bounds; the second supplies the output's minor variation. Hidden
controllers freeze by not stepping. Definitions, state, dt and computed output
are validated before committing state, random seed or output. The scene must
apply the native minimum factor 0.1 before authored intensity/fraction; the raw
controller itself can produce a lower value.

The shared stream is explicit: exact normal-gameplay random-call sequencing across
controllers and other game systems is not established. In particular, color-channel
flicker can consume random values even when the scalar renderer does not use RGB.
The isolated comparisons do not prove native full-scene flicker phase.

`compile_intensity_flicker` emits six big-endian f32 values (24 bytes): major low /
high, velocity low / high and minor low / high. `lights_flicker_decode` validates
finite fields and ordered bounds before assignment. The current compiler covers
the three Cat Caves intensity controllers, with their explicit major bounds and
native constructor defaults (-1 / 1 velocity, -0.1 / 0.1 minor). Subsequent native
constructor snapshots, documented below, verify that authored MINOR values retain
those defaults; the compiler now preserves that behavior. Unknown fields reject. All three
retail controllers export to identical 24-byte descriptors
(`retail-flicker-1/manifest.json`); full scene import remains open.

A private isolated probe calls the original controller over **6,144 updates**:
four bound profiles, three seeds and 512 steps each, including zero dt, varying
positive dt, boundary reflections and zero-width major/minor ranges. Every random
state matches. Maximum absolute errors are 3.87e-7 for value/output and 3.13e-7
for velocity, below 2e-5 (`flicker-fit-1.json`). Reserved scratch and the original
random seed restore exactly; three initial ordinary campaign rows remain unchanged
except elapsed wall milliseconds. This uses controlled seeds, not gameplay's
complete shared random sequence.

The synthetic geometry fixture now completes **22 frames / 14 captures**
(`flicker-geometry-ares-2`). Three new frames were directly inspected. Advancing
flicker changes 2,893 pixels; restoring its value, velocity and seed and replaying
64 steps reproduces every pixel of the later image. This fixture copies that
small state directly; it does not exercise a new scene snapshot feature. The
11 earlier images remain pixel-identical to their inspected predecessors
(`flicker-geometry-identity.json`), and the expanded image checker passes
(`flicker-geometry-check-2.json`).

The pure flicker/codec/light primitive passes on N64
(`flicker-primitives-ares-1`, zero graphics frames), including atomic invalid-input
and two-draw sequencing checks. All **126 host tests pass**
(`host-tests-flicker-1.log`, 22.793 seconds), and the focused ASan/UBSan probe passes
(`flicker-sanitize.log`). An initial ROM build rejected misleading indentation in
the fixture; formatting was corrected before the passing build. No snapshot
format or full scene-state/Pak, memory/performance or retail gameplay claim is
added by these flicker components.

## Composed color programs and native constructor behavior

Native read-only snapshots cover 15 scalar controllers: three intensity and 12
color-channel flickers. All retain velocity bounds -1 / 1 and minor bounds -0.1 /
0.1, including color channels whose scripts author MINOR 0.05 / 0.05
(`native-color-ctor-2.csv`, `color-ctor-check.json`). The scalar compiler now parses
valid authored MINOR fields but preserves the observed defaults. The initial
observer used the wrong vtable offset and captured no controllers; that failed
header-only probe is retained and supplies no evidence.

`compile_color_program` and the portable decoder/interpreter now cover key,
RGB-channel and multiply controllers. `MR64CP01` has a 16-byte header (count/root
u16, reserved u32) and at most eight postorder 112-byte nodes: kind/a/b/c u16 plus
a 104-byte payload for keys, three scalar flicker definitions, or zeros. Topology
must form one tree with the last node as root; unused fields are canonical zero
or 0xffff as specified. Unknown types/fields, malformed topology, invalid floats
and depth/count exhaustion reject explicitly.

Evaluation preserves native LHS-before-RHS and R/G/B order. Missing channels
return one. Every node owns its clock/channel state, and all flickers consume
the explicit shared random stream. State, random seed and output commit only
after the complete step succeeds. Inactive programs freeze by not stepping.
Nonzero authored key phase remains unsupported; none of the converted Cat
programs needs it.

All **13 Cat Caves color programs** (11 placed plus two particle templates)
export, totalling 3,008 bytes (`retail-color-programs-1/manifest.json`). Every
binary decodes and steps 512 times in the host probe
(`retail-color-programs-host-check.json`). These are controller assets, not a
complete scene descriptor table or playable Cat Caves conversion.

A private native comparison reconstructs the real STALFALZ multiply controller
from that binary and invokes the original callback for 512 controlled-seed steps.
The production decoder/interpreter runs the same real binary on both host and
N64 (`color-program-ares-2`). Each platform has zero random-state mismatches and
maximum RGB error 1.79e-7 versus native, below 2e-5
(`color-program-fit.json`). Guest scratch/random seed restore, and three initial
ordinary campaign rows remain unchanged except wall elapsed time. This proves
controlled evaluation, not normal gameplay's complete shared random sequence.

The actual N64 component also rejects malformed headers, root indices and a
signaling-NaN key period before changing the decoded program, and rejects an
invalid clock without changing state/seed/output. All **128 host tests pass**
(`host-tests-color-program-1.log`, 22.036 seconds), and ASan/UBSan passes
(`color-program-sanitize.log`). An initial ROM build caught a portable printf
format mismatch; the fixture uses an explicit portable cast in the passing run.
The N64 component submits no graphics frames: scalar native shading still does
not consume light RGB. No new colored-rendering, complete scene-state/Pak,
full-level memory/performance or ordinary gameplay claim is made here. Static
frame/event binding, controller persistence and scene random-call sequencing
remain open.

## Typed scene light table and runtime update path

`compile_scene_lights` now exports the real event registry's 37 light descriptors
(35 placed, two particle templates), 29 rooms and 408 event identities as
`MR64LS01`. The private table is 7,168 bytes, including all 13 embedded color
programs (`retail-scene-lights-1/manifest.json`). This explicit helper does not
change legacy conversion or bypass the full LAVFACT conversion guard.

The header is 16 bytes: magic, light/room/event counts (u16) and zero reserved
u16. Each 112-byte descriptor is followed by its optional `MR64CP01` program:

| Offset | Field |
| --- | --- |
| 0 | Event, home, kind, flags (four u16) |
| 8 | Resolved affected-room mask (u64) |
| 16 | Additional-active-room mask (u64) |
| 24 | Intensity and initial fraction (two f32) |
| 32 | World/root or parent-local position (three f32) |
| 44 | Authored normalized direction (three f32) |
| 56 | Base RGB (three f32) |
| 68 | Optional scalar flicker definition (six f32, otherwise zero) |
| 92 | Color program byte size (u32) |
| 96 | Authored scale (three f32) |
| 108 | Reserved zero u32 |

Flags select intensity flicker, color program, prototype/template and resolved
room override. Empty authored overrides retain native home fallback. Event IDs
must be unique and in range. Scales, directions, finite fields, controller data,
reserved bytes and complete file extent validate before the destination scene
is assigned. Local rotation currently rejects; none of these 37 descriptors
requires it. A root point light has scale 0.5, which is retained in the descriptor
rather than discarded; applying all frame/attachment semantics remains the frame
adapter's responsibility.

`scene_lights.c` owns definitions, controller state, transactional scratch, shared
activation order and bounded candidate storage, allocated only at initialization.
A read-only frame hook supplies preceding-parent position, transformed direction
and activity. An update freezes hidden controllers, advances fraction fades,
steps intensity flicker then color programs on the shared random stream, applies
the native 0.1 intensity-factor floor and updates activation membership. Any
failure leaves live states, ordering and random seed unchanged. Template lights
are skipped as static sources. Room selection combines static and externally
resolved pooled IDs through the verified eight-light selector.

The fraction API preserves the native studied handler's behavior: a direct SET
changes the current fraction without cancelling an existing fade. An equality
case can continue below zero; its finite negative intensity remains in activation
order and is excluded by selection. This behavior is covered by the component,
but no new controlled native fade/event-delivery comparison is claimed here.
`particles_light_candidate` now exposes active zero-intensity pooled lights before
room/intensity filtering, so scene resolution does not mistake them for invalid
order members. The previous point-only query retains its filtered behavior.

The real table passes the host and N64 lifecycle component
(`scene-lights-ares-2`, zero graphics frames): initialization failure atomicity,
missing-frame rejection, late frame failure rollback, hidden clock/fade/random
freeze, reactivation, SET during a fade, negative intensity, external IDs, reset
ownership and four malformed-table cases. The shared particle/order/save component
also passes with the new unfiltered resolver (`scene-light-particles-ares-1`).
ASan/UBSan passes the real table (`scene-lights-sanitize-2.log`). All **130 host
tests pass** (`host-tests-scene-lights-3.log`, 22.344 seconds).

The room component loads that same full scene table and routes selected authored
lights into production material shading. The BLOWHALZ diagnostic uses its two
root lights (point and planar fill), a native-reference camera and home-only
activity/identity root frames. Its mesh has 59 source faces, 64 exported triangles,
33 materials, 77 packed pairs and four textures, with no export warnings. This
room's complete native normal policy is not established by the earlier BLOW2 audit.

All four `scene-lit-room-ares-1` images were directly inspected. The latest
`scene-lit-room-ares-2` images are pixel-identical to them. Selected counts are
2 / 0 / 2 / 0; active order counts are 2 / 0 / 2 / 2 (the final active lights are below
the render-selection threshold). Hiding changes 36,075 pixels. Initial/reactivated images match
exactly, and hidden/faded images match exactly
(`scene-lit-room-check-1.json`, `scene-lit-room-identity-2.json`). Black surfaces
in the disabled views are intentional; this does not prove reported texture
problems fixed. Only this isolated room is drawn, so neighboring-room coverage
and normal gameplay are outside the claim.

Normal parent/body-part transforms, visibility/activation sequencing, event
message delivery, default-light changes and shared random-call sequencing remain
to be bound and compared. This slice changes no snapshot codec: bit-128 order
restoration alone cannot restore the new static controller state. Static-state
persistence, full Cat conversion, normal controls, full-level memory/performance,
Pak and hardware verification remain open. Candidate 20 is unchanged.

## Retained normal object frames

`Converter.objects(preserve_light_frames=True)` now keeps otherwise omitted
meshless LIGHT bodies through the existing `MR64OB06` exporter. Root placement,
local child placement, paths, scale, body-part attachment and inherited activity
masks use the normal object representation. The explicit default remains false
until normal lighting and its persistent state can be enabled together. Each
object export rebuilds its event-to-instance map, so switching export modes
cannot leave stale instance references.

The actual Cat Caves export retains **37/37** light frames; **35** were previously
omitted. Bodies increase from 286 to 321; objects.bin is 461,672 bytes. The real
408-event registry resolves every light to its own body. The existing
`n5_scene_lights` ROM now loads this objects.bin plus a private diagnostic
`MR64LF01` event/body map. In `light-frames-ares-1`, normal `bodies_init` accepts
all 321 bodies, validates all 37 light bindings, finite initial matrices, root
origins and collision-free light frames, then the existing light lifecycle tests
finish `MR64 DONE ok scene light lifecycle frames=0`. This is initialization
integration evidence; no normal update-phase/activity or new framebuffer claim.

All **132 host tests pass** in 22.058 seconds (`host-tests-light-frames-2.log`).
The first suite invocation used the wrong SDK and failed at host linking;
rerunning with the documented Xcode SDK resolves that environment error.
Two focused synthetic exporter tests cover root/local placement, scale, paths,
inherited activity, omitted unrelated objects, mode switching and the existing
bone-attachment encoding. Fresh default full Temple/Spikes conversions match all
15/17 baseline binary bundles exactly (`light-frames-1/compatibility.json`). The
full Cat converter still rejects the unsupported periodic-particle profile.
Private export script, table, binding manifest, source hashes and logs remain in
`build/n64/diagnostics/cat-lava-20261122-1/`.

## Normal event/body adapter and observed parent timing

`scene_light_frames.c` now binds the scene-light backend to normal `events_t`
and `bodies_t` data. Binding validates every event/body/home/template mapping,
unique light bodies, parent chains and supported local transforms before
changing either destination. Meshless lights use their own completed body pose;
the direction uses the parent/model-part orientation without the light's own
scale skew. Unsupported own paths/rotations/geometry offsets fail explicitly.
Visibility combines home/inherited additional-room masks and event ancestry
plus body enable state. Setting an invalid visible-room list preserves the old
set; a bad frame callback preserves the entire scene update transaction.

A fresh ordinary native Cat wind-gate route (`native-placed-light-1`) finishes
at tick 19,719/PUSHZ/16,800 points and preserves all 19,720 selected campaign
state rows against `native-1`. The observer reads only light records and parent
matrices, with no guest callback or gameplay mutation. Across eight runtime
addresses named FBALLIGHT there are **26,691 active observations**. All fit the
current supplied parent matrix within **0.000015935 units**; one moving address
has 3,831 changing-frame observations and a preceding-matrix error up to
**0.281926 units** (`placed-light-frame-fit.json`). This supports completed
parent poses for the observed named-light path. Anonymous BLOW2 pooled children
retain their independently measured preceding-parent path. This observation
alone does not settle every scheduler phase, attachment type or activation order.

The existing N64 scene fixture now uses the actual 321-body export and a private
408-entry read-only event-frame registry view (`MR64EF01`, 3,280 bytes). That view
contains source body/parent/room/enabled/template fields, no actions; it does not
admit full gameplay or bypass the periodic-particle guard. Every light binding
validates, ticks across all 29 visible-room selections, then deactivates with an
empty selection (`body-light-frames-ares-1`, DONE ok, zero graphics frames).

The existing BLOWHALZ room fixture now runs the same body adapter in its draw
path. It selects **2/0/2/0** lights; active order is **3/0/3/3**, including one
additional-room member omitted by the former home-only callback. All four PNGs
are byte-identical to the directly inspected `scene-lit-room-ares-1` captures
(`body-lit-room-identity-1.json`). Visibility is still a diagnostic room set,
without ordinary controller flow or full-level framebuffer parity.

All **133 host tests pass** in 23.704 seconds. The focused adapter probe tests
completed versus preceding poses, nonuniform own-scale removal, parent disable,
hidden-state freeze, inherited additional rooms, invalid visibility, unsupported
paths, cyclic ancestry and binding/update failure atomicity. It also passes
AddressSanitizer/UndefinedBehaviorSanitizer (`body-light-frames-sanitize.log`).
Main-loop enablement, exact native activation/random sequencing, light message
hooks and static controller persistence still precede normal gameplay admission.

## Normal light SET/FADE message dispatch

The original scripts use `SET_INTENSITY_FRACTION` and
`TARGET_INTENSITY_FRACTION`; the latter has PERIOD plus INTENSITY_FRACTION.
The private native handler audit confirms SET changes the current value without
cancelling an existing fade, while TARGET replaces the target/rate and enables
fading. This slice adds normal export/dispatch; it does not add a new isolated
native callback comparison or prove whole-scene message timing parity.

`compile_events(..., light_messages=True)` now emits new message contents 12
(SET) and 13 (FADE) plus an optional `MR64EM01` parameter table. The normal
`MR64EV03` action stride stays 28 bytes. The table header is 16 bytes: magic8,
record/object/action counts u16 and reserved-zero u16. Each 12-byte record stores
action/slot u16 followed by fraction/period f32. Records follow action/slot order.
SET uses period zero; FADE requires a finite positive representable period.
Negative/nonfinite/underflowing fractions, invalid periods, missing parameters,
missing or non-light targets, templates and message-budget overflow reject.
The default exporter retains the old bytes/unhandled report until lighting and
its persistent state are enabled together.

`events_light_messages` validates full metadata coverage, ordering/uniqueness,
counts, extents, action/message types, target ranges and finite parameters before
replacing any existing table. IEEE exponent checks precede float comparisons,
including signaling NaNs. `scene_lights_bind_messages` verifies table coverage
and resolves all targets against placed scene-light descriptors before changing
the dispatch hook. Missing hooks/parameters or callback failures set the sticky
`events.light_failed` flag, cleared by events reset. Callers enabling the feature
must check that flag; ordinary gameplay has not yet enabled the new assets.

The synthetic compiled scene uses normal zone entry, immediate SET, two delayed
actions, TARGET fade and SET during that fade. Host and actual N64 execution
verify `.25 -> .4 -> SET .5 -> .65 -> 1`, hidden fade freeze, preserved fade rate,
malformed-table failure atomicity, missing-table/invalid-target hook rejection,
and sticky dispatch-error/reset behavior. The N64 fixture completes
`MR64 DONE ok compiled light messages frames=0` in
`light-messages-synthetic-ares-2`.

The real Cat registry exports **14** parameter records (**184 bytes**) across
408 events/139 actions. `light-messages-cat-ares-2` loads the actual serialized
event component and light descriptors, validates all parameters and binds every
target on N64. This run is component validation, not execution of all 14 retail
triggers. The private diagnostic extracts the already serialized event component
from the expected failing full-conversion frame; the periodic-particle guard
still rejects the production profile. No full Cat gameplay is admitted.

All **136 host tests pass** in 21.915 seconds (`host-tests-light-messages-3.log`).
Both synthetic dispatch and real-table validation pass AddressSanitizer and
UndefinedBehaviorSanitizer. Three focused Python tests cover codec/default
behavior, strict source rejection and the full normal dispatcher path. Fresh
Temple/Spikes default full exports still match all **15/17 binary bundles**
(`light-messages-legacy-1/compatibility.json`). Final-code re-export of all eight
component files is byte-identical (`light-messages-export-identity.json`). New
ROMs/fixtures, source hashes and logs remain private under
`build/n64/diagnostics/cat-lava-20261122-1/`. No snapshot codec changes occur here;
static-light controller/random/order persistence remains required before normal
Pak enablement.

## Static scene-light snapshots and restart

`world_t.scene_lights` now explicitly registers optional authored-light state.
SV05 feature **256** appends a typed scene section; both feature bytes are read
when loading. Records without that registration keep their prior exact layout.
The scene table carries an FNV-1a 32-bit identity of its validated descriptor/
program bytes; the save binds that identity, count, capacity and initial seed.
It then preserves the current random stream and default-light source.

Standalone scenes encode their ordered active IDs. Scenes sharing a pooled-light
order reuse bit 128's list and require the exact same order object, a pool base
equal to the descriptor count, and capacity equal to descriptors plus pool slots.
Validation cross-checks **every** saved static/pooled active bit against the one
saved list. Orphan ownership, duplicate IDs, bad ranges and mismatched activation
reject before mutation. Arbitrary extra external light owners are not admitted
by this save extension.

Each descriptor stores its event ID, active/fading flags, current fraction,
target/rate, cached position/intensity/direction and RGB. Intensity flicker adds
its two mutable floats. Color programs store only used node fields: KEY clock
and cached RGB; CHANNEL cached RGB and selected flicker value/speed pairs;
MULTIPLY cached RGB. Unused scratch/state slots are reconstructed canonically.
Immutable definitions are loaded from the bound assets. Finite negative fractions
and intensities resulting from SET during a prior fade remain valid; hidden
poses and clocks are preserved rather than recalculated from moving parents.
Frames, callbacks and ownership pointers stay live and derived scratch is not
serialized. Restart now clears pooled membership first, resets static state and
seed/default light, then follows the existing body/event/campaign restart path.

The actual 37-descriptor table passes exact state restore, exact 20-update
continuation and **17 checksum-valid malformed scene-state cases** on both host
and N64 (`scene-save-ares-2`). Coverage includes feature/config/asset/seed binding,
unsupported default kind, order bounds/membership, invalid booleans, negative
targets, signaling/quiet NaNs, invalid KEY clocks and infinite cached colors.
A shared static/pooled fixture restores the same interleaved order, rejects a
contradictory static active bit, and passes on N64 (`shared-scene-save-ares-2`).
The 37-light section adds **2,657 bytes** to the minimal save fixture (total
5,564 bytes). The actual 321-body/408-event/light registry component uses
**9,858 bytes**; it omits actors, animations, real campaign progress and live
particles, so it is not the complete retail/Pak budget.

All **137 host tests pass** in 23.235 seconds. Real-table and combined-pool probes
pass AddressSanitizer/UndefinedBehaviorSanitizer. Every serialized byte from the
two legacy fixtures remains identical: 487,242 / 147,144 bytes, hashes
`02bf626b3e6ddcd90c8121d61135868343358ed85b19ff3f5c6ee0e706d481a9` /
`39f83ea17b616b4732f6accf56acc217efa054ad2bd629189da42a398ea65bb8`
(`legacy-save-compatibility-scene/result.json`). The normal host build/replay
completes its 5,013-input opening trace; this is not the full Temple route.
The freshly rebuilt room ROM retains all four inspected PNGs exactly
(`scene-save-room-identity-1.json`). No new audio or physical Pak claim.

Main-loop asset selection/scheduling, inclusion of light-message parameters in
normal asset/save identity, native global random/activation order, full live/save
budgets and earned-Pak fresh-process proof remain required before full admission.
The production Cat converter still rejects the periodic-particle profile.

## Normal gameplay controller integration and earned Pak continuation

The converter's explicit `--scene-lighting` mode now retains every light body,
compiles scene descriptors and normal message parameters, and includes both in
the canonical save identity. `MR64_SCENE_LIGHTING=1 scripts/n64/assets.sh ...`
stages the two assets; the default remains unchanged. The mode rejects viewer
exports, whose event/frame bindings are absent. Its manifest labels rendering
`legacy_baked`: this slice enables controller state, not dynamic material shading.

Both ordinary N64 live/replay loops now select the optional descriptor/message
pair together, bind events/bodies and message delivery, register scene state for
saves, and tick after completed actor/animation poses. Partial files, missing
parameters/pooled bindings and dispatch failures reject explicitly. The host
feedback loop uses the same selection, bindings and phase. Scene configuration
owns its lifetime alongside the normal world; the existing restart path resets
it and save/load retains live binding pointers.

Actual Temple inputs exposed four data cases beyond the Cat-only component:
finite directional lights, local OBJSTR rotations, unresolved room references,
and surplus direction arguments; Temple also contains a negative authored
intensity. The loader now retains finite directional **state** (kind 1), while
`lights_source_strength` continues to reject its unverified shading kernel.
Normal frame export permits local rotation only with an explicit retained body;
the direction adapter removes that light's own placement matrix before applying
parent/model-part orientation. Unknown room names are ignored and an all-empty
resolved affected list falls back to home, matching the earlier native
constructor audit. Vector decoding reads its three components; surplus values
produce manifest warnings. Finite negative intensity is retained and omitted by
the existing positive-intensity selector. These are actual input handling fixes,
not evidence that finite directional rendering is complete.

A full ordinary Temple N64 run (`normal-scene-ares-1`) loads **54 controllers / six
messages**, completes 26,528 input updates / **26,529 state rows**, and reaches
SEEYA at **12,700 points, eight treasures, two lives and one death**. Every
compared gameplay state matches both the normal host and earlier baseline
exactly: max position error **0**. Host reset/load at ticks 100/12,000/24,600
produces 12,796/12,798/12,816-byte records and preserves the complete exact route.
The regular capture set was retained; ENTER/EXIT close surfaces and the PLACE
boss view were directly inspected. No new dynamic-light pixel claim or general
texture-defect fix is made.

The normal N64 earned checkpoint at input cursor 24,000 saves **12,810 bytes**
(**51 pages**, SV05 features **280**, CRC **86fb438d**) and restores exact state
and body transforms. The writer completes with all **26,529** states matching.
A new ares process loads that persisted note and completes all **2,529** remaining
states exactly (`normal-scene-pak-read-1`). Its media bytes remain unchanged:
SHA-256 `f896e61350fe5db1767f9f55f74923633e0dff00753746b27affe509a4d7567a`.
All 14 writer captures are byte-identical to the normal replay captures. This is
an earned **ares virtual Controller Pak** proof; it does not establish physical
hardware, every level's worst checkpoint, full/corrupt media cases or unrelated
note preservation for this feature.

All **140 host tests pass** (24.162 seconds); incompatible CLI options also
preserve an existing export before `--replace` can delete it. The source signature test binds both
light definitions and message periods; frame tests exercise own rotation versus
parent rotation and nonuniform scale. The frame adapter passes ASan/UBSan.
Fresh defaults, including the actual default staging script, preserve every
Temple/Spikes binary bundle (**15/17**); final normal Temple re-export is identical
in all binary components (`normal-scene-export-check.json`). Spikes controller
export succeeds (**46 descriptors / three compiled messages**); its new normal
controller runtime is not yet verified. Source metadata, full replays, Pak audit,
parity results, captures and game-bearing ROMs stay in the ignored diagnostics.

Candidate 20 is unchanged. Full memory/performance/audio gates for this optional
path, native global controller order/random calls, normal material/cache dispatch
and finite directional shading remain open. Full Cat conversion still rejects
its unbounded hidden-product accumulation until a resource/save policy is
implemented and verified. No owner package or PR is delivered for this foundation.

## Remaining work

Finish retail scene sprite/light/audio integration and native light ordering, settle a resource
policy for independent activation masks, budget sparse saves, then admit the
complete retail profile in the converter. Run ordinary Cat Caves host/N64
controls with inspected framebuffer/audio evidence. Recheck shared Temple/T2
runtime, saves, memory and performance when the feature stabilizes. No new
full-level, framebuffer, audio, physical-input or hardware claim is made here.


## Experimental normal room materials and finite directional response

This is an optional, unaccepted rendering experiment. The owner package remains
candidate 20. It preserves gameplay but introduces a conspicuously black
WATERWAY wall compared with the previous baked captures. Native room/material
comparison is still required; neither texture correctness nor full lighting
fidelity passes from this evidence.

The finite directional scalar kernel matches 7,020 controlled native samples,
with maximum normalized error 8.3295e-7. A further 73,710 samples cover all five
source kinds with signed ambient/diffuse coefficients; maximum normalized error
is 1.55e-6. Both remain within 2e-6. Guest scratch and shader globals are restored.
Actual source materials include negative coefficients, so the dictionary and
shader retain finite signed ambient/response while rejecting negative albedo.
Final output clamps low and high before channel conversion.

Explicit `--scene-lighting --room-lighting flat` produces MR64LV05, an MR64LM01
room-material dictionary and a 16-byte MR64RL01 bounded scratch descriptor.
LV04/default output stays separate. Material indices occupy packed norm fields;
flat normals follow authored triangle winding and remain experimental. Temple
exports 1,485 materials / 4,298 packed pairs. The canonical controller save ID
remains exact to the controller-only export; materials are rendering data.
Objects retain their previous baked path. Invalid combinations reject before
replacement can delete an existing export.

The normal room draw selects the current authored lights, transforms positions
and normals into physical world coordinates and bypasses recorded legacy room
blocks. Two fenced vertex slots keep submitted GPU data immutable. Initial
visibility/membership can be primed without advancing fades, RNG or controllers.
A separate CPU color cache stores at most two colors per declared packed pair,
plus bounded per-room keys. The key is the complete ordered selected source
list (kind, position, direction and intensity); static room geometry/materials
remain immutable. No pointers into streamed geometry are retained in this cache.

`normal-room-ares-1` and `normal-room-cache-ares-1` both complete Temple with
13,483 frames / 26,529 states, 12,700 points, eight treasures, two lives and one
death. Both match `normal-scene-host.csv` exactly. All 14 captures match each
other pixel for pixel. The new lighting changes every captured view relative to
the baked baseline; equality is not a fidelity requirement there. Cache counters
report 25,152 hits / 4,603 misses, 3,681 allocated of 4,298 pairs and 980 peak
scratch pairs. Raw mean draw time improves 25.893 to 13.009 ms; raw worst draw
remains 75.685 ms. These raw counters do not establish completed-frame fps.

Three experimental views were inspected directly (ENTER, WATERWAY and the
native WATERWAY entrance). The black wall needs a closer native camera/input
comparison. Read-only native cached-shader observations yield 22,940 WATERWAY
samples: 12,986 match source flat face normals/materials and planes within
0.000112 world units (10,727 WATERWAY, 927 DRIGHT, 1,029 DLEFT and 303 BOB).
The remaining observations include moving objects and are unresolved; this is
partial support for the flat-face policy, not proof for every room/object.

All 144 host tests pass (`host-tests-normal-room-1.log`, 25.307 seconds), including
new LV05/canonical identity, signed-material and incompatible-option checks.
The new test exposed an import that worked only from the CLI; its package import
is corrected. Actual assets and builds, kernel inputs, native wrappers, captures,
parity JSON and failed exports remain ignored under the private evidence root.
The completed `normal-room-av-ares-1` experiment FAILS the 30 fps gate:
22.772539 completed fps, with all 13,483 submitted frames completed and all four
retained capture waits accounted for. The allocation-observed conservative
footprint is 6,944,768 / 8,388,608 bytes, including the 65,536-byte stack reserve.
Four actual AI/framebuffer windows pass extraction, with zero reported clips
or underruns; their audio counters do not establish visual/native parity. All
26,529 AV gameplay rows remain exact to host. This timing failure is retained
in `normal-room-av-profile-1.json`; it is not relabelled a pass. A subsequent
recorded-command experiment is in progress and has no performance verdict yet.
Final host suite: 144 pass in 28.049 seconds (`host-tests-normal-room-2.log`).
Full Cat gameplay, resource bounds, campaign coverage and N5 remain open.


A closer ordinary native WATERWAY run stops at tick 10,101, near the west wall
(-57.518, -52.216, -63.802, yaw -1.656). Its retained view has visible texture
where the experimental N64 view is black. Poses differ by under one world unit
and about 0.17 radians, so this is a nearby-view comparison, not pixel parity.
Read-only selected native sources transform back to the expected world point
(150) and directional source (250), matching the portable positions/direction
to about 4e-6. The original scalar-to-raster transfer/cache path still needs
study; the scalar kernel alone does not establish textured output fidelity.


The recorded-command follow-up also completes the normal Temple route:
`normal-room-blocks-ares-1`, 13,483 frames and all 26,529 host-exact rows.
All 14 PNGs remain pixel-identical to the color-cache experiment. Room commands
bind matrix segment 2 and current fenced vertex segment 3 outside the block;
recorded topology and texture commands are invalidated by the existing room
stream/residency policy. Raw mean draw time falls further to 10.308 ms, with a
70.754-ms worst draw. This is not a new completed-fps pass: the corresponding
AV ROM is compiled but has not run. The previous measured 22.772539-fps failure
remains the current full timing result. Additional shader cost/fidelity work is
needed before acceptance. No source commit, PR or new owner package is claimed.


## Subsequent palette correction

The black ledge investigation now has a measured correction. Capture cadence
reconstruction locates the actual frame at tick 10,775 and a north-facing ledge;
the earlier west-facing native view was not decisive. The measured native palette
transfer, including its 17% darkest-color floor, signed encoding, exact 65,024
entry reconstruction and passing corrected Temple route are documented in
[room palette transfer](../room-palette-transfer/RESULT.md). All 144 host tests
pass. This supersedes the black-ledge diagnosis above without turning the prior
performance failure or broader visual-fidelity gaps into passes.
