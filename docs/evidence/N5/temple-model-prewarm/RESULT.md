# Bounded model catalogue prewarm

Status: **PASSED — scoped Temple/T2 runtime, visual, memory and save gates.**
Candidate 17 packages this verified source.

The candidate-16 production draw hitch measured 42.608 ms at input 16,608.
The preceding object audit identified the cold 26-node Gog model on its first
visible draw. Model payloads already remain warm across frames inside the
existing 320 KiB LRU; logical room protection and GPU-fenced eviction remain
separate from that physical cache policy.

## Catalogue and controlled prefix

Private root: `build/n64/diagnostics/temple-model-warm-20261121-1`.
The actual MR64OB06 model tables contain 58 Temple models / **300,000 aligned
payload bytes**, and 54 T2 models / **266,992 bytes**. Both fit the unchanged
327,680-byte model cache. The largest Temple payload, Gog, is 50,048 bytes.
The source extraction and all converted bundles remain unchanged.

Two private ROMs use current candidate-16 source and the first 16,640 normal
controller inputs. Both preserve all **16,641 state rows**, complete all
8,537 submitted frames and pass actual audio counters. They omit retained AV
windows and store draw-hitch rows until timing stops; they are diagnostic
prefixes, not replacements for production AV/memory or image verification.

| Measurement | Control | Preload fitting model catalogue |
| --- | ---: | ---: |
| Input 16,608 draw | 41.770 ms | 28.442 ms |
| Worst draw over entire prefix | 41.770 ms at 16,608 | 29.845 ms at 1,571 |
| Mean draw | 4.833 ms | 4.913 ms |
| Recorder-inclusive measured footprint | 4,311,040 B | 4,319,232 B |
| Model payload peak | 290,544 B | 300,000 B |

Preloading all 58 models takes 60.811 ms before the gameplay clock starts.
The prefix therefore removes the cold boss draw without moving an over-budget
draw to another active-play frame. Its mean draw rises slightly; the complete
production result below establishes the resulting performance/memory tradeoff.
This does not establish an every-frame logic deadline or hardware behavior.

## Full Temple production result

`temple-model-av-20261121-1` passes all 26,529 state rows exactly, native event
order, and earned completion. All 13,483 submissions complete with four
retained-image waits: **31.258206 fps**, **6,416,384 / 8,388,608 bytes**.
Worst draw over the complete route is **30.919 ms at input 1,571**, versus
candidate 16's 42.608 ms at 16,608. The cold boss draw is no longer the peak.
All four retained images were inspected and match candidate 16 pixel for pixel.
Actual AI totals 13,876,736 frames, peak 18,776, with zero clips, underruns or
coherent-read mismatches (30,720 audited values).

The full run's mean draw rises 4.845 → 4.900 ms; measured footprint increases
12,288 bytes. The late boss window at inputs 23,000–24,000 remains below target:
500 submissions over 17,483,509 microseconds / **28.598378 fps**, versus
28.749045 previously. Sampled backlog at 24,000 is 1.515021 seconds (previously
1.423403); it recovers before the finish. These local submission windows are
separate from the drained full-run result. The improvement addresses the cold
model draw, not every combined logic/render deadline or late boss-fight dip.

## Public implementation and regression coverage

`residency_prewarm` first checks every aligned payload size against the existing
cache limit. A catalogue that exceeds the limit or contains an invalid size
is refused before any reads, evictions or ownership changes. Fitting payloads
load through the existing allocator and reader; an allocation/I/O failure may
leave a bounded, usable partial cache for normal demand loading.

`objects_prepare` invokes this before gameplay. It does not change keep flags,
room activation, collision, animation, camera state, assets, save identities,
cache capacity or GPU-fenced eviction. Larger catalogues keep their existing
demand-loading behavior. No geometry is added or hidden.

All **107 host tests pass**. The synthetic cache lifecycle probe now verifies
an exact padded fit, repeat reuse, preserved pending GPU pointers/keep flags,
and refusal of oversized, zero and UINT32_MAX sizes without reads or mutation.
Fresh production baseline/render/local memory/timing and scripted control/media
checks pass. Full Temple AV/Pak/older readers, 775 dense main/side images and
shared T2 AV/Pak/newest/fallback runs are serialized under
`build/n64/diagnostics/temple-model-source-20261121-1`.
Full Temple production and Pak pass: 26,529 writer states and all 2,529
fresh-process continuation states match. Legacy and camera-feature readers
also preserve all 2,529 remaining states, with clean audio and unchanged media.
All 26 current-writer/current-reader/older-reader images were inspected and
match the accepted candidate-16 source pixel for pixel.
All 529 main and 246 side images match candidate 16 pixel for pixel, with
identical camera metadata and 26,529 / 21,922 exact gameplay states. Their
identity transfers the prior accepted visual review. Main retains the known
29-pixel source opening at tick 26,077 / frame 13,513; side has zero exposed
background. All relevant public source is frozen in that directory's
628-file source manifest and remains unchanged; private capture copies have
their own verified manifests. All runs are terminal. The shared SDK remains
clean at `39d0d6096130836a65710da6730290701d060272`; protected root source
hashes remain unchanged.

## Shared T2 validation

The fresh `temple-model-t2-av-20261121-1` ROM uses the unchanged accepted T2
assets and normal controller recording from `temple-audio-t2-20261121-1`.
It preloads all 54 models / 266,992 bytes inside the unchanged cache limit.
All **33,927 states match exactly**, with **23,937 / 23,937 completed frames**,
**30.850318 fps** and **6,277,120 / 8,388,608 bytes**. Both earned 11,707-byte
save generations, generation-2 reload and the unrelated 512-byte Pak sentinel
pass. The measured footprint rises 53,248 bytes from candidate 16. Worst draw
is 27.619 ms at input 31,066 (previously 26.774 ms); late accumulated stalls
remain. This preserves the prior portable behavior and its documented native
differences, rather than establishing new native parity.

Actual AI totals 24,761,856 frames, peak 20,843, zero clips/underruns/coherent
read mismatches (61,440 audited values). All four retained images were
inspected and match the accepted source pixel for pixel. Fresh-process newest
and corrupt-newest fallback each preserve all **7,080 states**, clean audio
and unchanged media. All sixteen reader images were inspected and match the
prior readers and each other exactly. Save asset ID `78d03c25`, feature flags
31 and the existing SV05 record layout remain unchanged.

Native fidelity/background presentation, physical controls/listening, owner
acceptance and the full N5 campaign/ending/cartridge audit remain open.

## Candidate 17 owner package

`build/n64/playtests/temple-polish-20261122-17` comes from clean source
`951ba0ec69dabd01dd86f51922252521f22ee1d2`, merged in
[PR #78](https://github.com/chrissotraidis/montezumasreturn/pull/78) as `05c6df5`.
All 582 package source hashes match that commit, current source and merged
main. ROM size is 5,046,272 bytes; SHA-256 is
`309547d0fadc2d8d40106c0935328363b7e3cad68092e8a168ce623de913279b`.
The root checkout's same relative playtest path contains the Finder shortcut.
Candidate 16 and its saves remain preserved. The private guide clarifies the
unchanged save format and the remaining late boss-fight pacing limitation.

The Finder shortcut renders NGCAVE at TIME 0:17 on its first actual ROM load,
without reload. The saved screenshot at 00:52:24 (TIME 0:37) was inspected.
Normal Quit unloads the ROM, then closes ares; the final app inventory confirms
it stopped. This verifies GUI launch/render/shutdown. Physical controls,
listening, GUI save/load, owner acceptance and full N5 completion remain open.
