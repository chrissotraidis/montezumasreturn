# Compact continuous-product checkpoints

Status: **HOST, ACTUAL N64 COMPONENT PAK AND LEGACY COMPATIBILITY PASS.**
Private evidence root: `build/n64/diagnostics/cat-lava-20261122-1`.
Candidate 23 remains the owner build. Normal Cat conversion remains guarded;
this slice does not establish a third normal-start level completion.

## Requirement and change

The [native stationary hold](../continuous-particles/RESULT.md) grows from two
to 82 hidden products in 180 seconds. A small pool inferred from a moving route
is invalid. The existing full-state save layout also makes a synthetic
82-product checkpoint exceed the unchanged 14,336-byte two-copy Pak cap.

SV05 feature bit **1024** adds lossless zero masks for continuous-product float
groups. Only exact positive-zero bits are omitted; signed zero, subnormals and
all other finite values retain their bits. Every live slot, emitter clock,
body, sound state and light state remains represented. The canonical writer
selects this form only when the prior path/scene encodings still exceed the
Pak target and the particle masks reduce size. It does not depend on caller
buffer capacity. Existing fitting records retain their prior bytes. Old dense
records remain readable; an older decoder rejects the new feature explicitly.

The shared sparse-float helper also serves the existing scene-light codec;
scene and particle selectors have separate savings and flags. Unknown mask
bits, explicitly stored positive zero, non-finite values and missing/dependent
feature flags reject before state application. A short output buffer fails.
The live pool and explicit exhaustion policy are unchanged: no record is
silently discarded or overwritten to make a save fit.

## Native allocation study: static scope

Private read-only decompilation follows factory production through ordinary
object construction and allocation. `00450f94` diagnoses a failed allocation
and enters the formatted error path `004450bc`; `00444f6c` performs graceful
exit/error handling and calls the termination wrapper with status one.
Production links each newly constructed object without recycling a live one.
This is static reference evidence, **not an induced native out-of-memory run**
or a proof of an infinite allocation bound. Files remain ignored:
`local/n64/decomp/lava-allocation-{policy,failure,fatal}-20261122-1.c`.
Native checkpoint/transient semantics and the full Cat resource budget remain
open. No original-derived source is copied into the portable engine.

## Measurements and tests

The expanded synthetic fixture independently hides products while their factory
advances, reaches 82, saves/restores, resumes for 20 updates and reproduces the
same bytes. It also reaches a 128-slot allocation budget and checks explicit
failure without overwriting the first live product. That budget is a test
configuration, **not a claimed native bound or production Cat admission**.

- Previous writer, same state: **15,365 bytes**, including compact paths.
  New writer: **9,305 bytes**, a **6,060-byte** reduction.
  The uncompressed-path size would be 15,413 bytes.
- With two static scene lights and shared activation order, path/scene/particle
  compaction works together: **9,391 bytes**, features **2040**. Exact restore
  retains all 82 products, scene state and the common order.
- Actual N64 128-slot particle storage: **25,088 bytes**. Host ABI storage is
  26,624 bytes; these are pool allocations, not full-level memory measurements.
- All **145 host tests pass**, 26.842 seconds. Signed zero and subnormal bits,
  malformed CRC-valid masks, missing flags, exact continuation and exhaustion
  are exercised. The existing actual N64 compact-scene primitive also passes.
- The actual Controller Pak writer saves **two 9,305-byte / 37-page notes**,
  reloads generation two exactly, and preserves a separate **512-byte note**.
  The canonical writer completes its **31.455-second** emulator flush wait.
- Fresh-process reader loads generation two; a separate reader loads generation
  one after the newest record is changed to a **CRC-valid invalid mask**.
  Both preserve the unrelated note and reproduce the expected snapshot bytes.
  Read-only input media remains unchanged. Both readers also pass the combined
  scene/particle selector test; these are component ROMs with zero graphics frames.
- A separately compiled previous writer produces byte-identical small records.
  The new reader accepts its dense 82-product record, then emits the exact new
  compact form. The prior decoder rejects the new feature, as required.
- An actual fresh Temple earned-Pak reader completes **2,529 exact states**
  with **four unchanged, individually inspected images**, clean audio counters
  and unchanged input media. This is continuation coverage, not a new full
  live-performance or native-fidelity acceptance.
- The full Temple host route retains **26,528 byte-identical snapshot rows**
  against merged source `68ef1ac`, not merely equal lengths. Shared engine
  sources used by the runtime checks are frozen in `compact-particle-source-1.json`.

Actual writer media SHA-256:
`149f238cbe9cd43b210d132599089c2c76bcfb593dfe0aceb1c04fe23cce6fec`.
The initial writer and final fixture writer produce identical media. The initial
fixture lacked only the later combined-selector assertion; both readers and
canonical writer include it. Headers have features 1144 and generations 1/2.

Reproduction: build `n5_continuous_particles.z64`, `n5_continuous_pak.z64`,
`n5_continuous_pak_reader.z64` and `n5_continuous_pak_fallback.z64` with
`scripts/n64/build.sh`. Run each with isolated ares media; writer requires
`--save-memory` and its complete flush wait. Readers use copies of the earned
Pak and the same ROM basename, with autosave disabled. Details and hashes:
`compact-particle-delivery-audit-1.json`, `compact-particle-pak-notes-1.json`, actual `compact-particle-pak-*-ares-*`
logs/results and `compact-particle-legacy-1/result.log`.

Initial setup failures are retained: one host run used Python 3.8 and could not
import the existing XMIDI annotations; the pinned venv passes. One component
build omitted the existing private scene-compact asset directory; specifying
`FS_ROOT=.../compact-scene-fs-1` resolves it. Early corruption-test offsets omitted
the existing compact-path savings; the corrected fixture checks the actual mask.

## Remaining scope

This is a normal snapshot/Pak implementation change supported by native behavior
and synthetic N64 component evidence. Full Cat conversion, native dynamic light
ordering/RNG, bounded full-level memory/performance, complete route/campaign
and native checkpoint semantics remain open. More complex live states can still
exceed Pak capacity and must return the existing explicit save-size failure.
No new framebuffer, audio or hardware acceptance is claimed. Temple candidate
23 and its recorded early live FPS limitation remain unchanged; full N5 is open.
