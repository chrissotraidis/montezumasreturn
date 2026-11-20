# Temple payload residency

The N64 loader keeps room, model and animation payloads in bounded DragonFS
caches. Logical state and small immutable indices remain resident: room links
and bounds, instance scripts and room masks, joint topology/rest transforms,
controller programs and animation state. This keeps logical visibility, actor
clocks, collision ordering and SV05 progress independent of cache membership.

The persistent room set is Max's current room and its direct portal neighbours.
Models belong to that set through placed instances, additional-active-room
masks, moving actors' current rooms and active particles. Texture membership
comes from the batches of those rooms/models. Animation membership includes the
bound roles and controller definitions of those instances. Curves are loaded
on demand with LRU replacement within the allowed set; membership does not
preload every possible clip.

Farther logical/PVS queries and draws borrow temporary entries. At the end of
each displayed frame, entries outside the persistent set are released and
runtime assertions verify that no temporary payload survives. Room changes
also prune. The older movement/viewer probes deliberately draw beyond the
persistent set; those queries exercise the temporary path. Logical PVS depth
is unchanged.

| Payload | Cache limit | Replacement |
| --- | ---: | --- |
| Room batches, triangles and zones | 192 KiB | Protect persistent entries |
| Model batches and rest collision | 320 KiB | Protect persistent entries |
| KIP tracks and keys | 256 KiB | LRU; prune disallowed clips |
| Decoded CI4 sprites | 256 KiB | Protect persistent textures |

Allocations use actual entry sizes with 16-byte padding, rather than reserving
all four pools. Sprite loading briefly needs the next sprite's buffer before
pruning; the final allocation high-water includes that scratch. These limits
are payload limits, not a substitute for the recorder-inclusive 8 MiB proof.
Collision grids are built lazily and released with their room chunk; their
small stamp index stays global. Renderer matrices and gameplay state also
count separately in the final memory proof.

LV04, OB06 and AN01 file layouts and payload bytes are unchanged. Their small
headers retain original virtual offsets. Accessors translate offsets into the
currently loaded room/model/clip slice; body collision never retains a pointer
into an evictable model chunk. Hierarchical joint metadata remains stable while
curves are replaced. Sampling a cross-clip transition copies the current sample
before fetching the previous clip.

`stream.c` obtains DragonFS ROM addresses and uses blocking PI DMA with explicit
cache writeback/invalidation into aligned buffers. GPU-referenced geometry is
freed only after `rspq_wait()` drains both processors. Persistent static display
lists are invalidated before changing their resource set. Temporary draws do
not retain display lists. Sprites used by persistent blocks remain protected;
block recording prefetches payloads/textures before entering the recording.

`residency.c` is portable and accepts an I/O callback. The synthetic host fixture
covers strict membership, bounded LRU replacement, GPU completion, refusal to
free GPU bytes without a drain, and retryable teardown. The file-backed
animation probe compares raw and cached samplers, including empty clips,
replacement and transitions. It rejects key references into another clip.

Actual ROM evidence uses `MR64 residency` change masks, load/eviction counts,
payload peaks and frame-boundary assertions. `check_residency.py` independently
checks each mask against the converted room links. Reproduce the integrated
proof with:

```sh
bash scripts/n64/temple.sh <fresh-label> n4_depth_temple
```

Collision model/current-before frames are derived once per shared pose epoch,
so substeps reuse exact matrices while retaining contact order and surface
velocity. Models with at least sixteen collision triangles additionally build
conservative local bounds lazily. A whole-model box rejects empty queries;
ordered triangle lists cover a padded selection region and are reused only
while the next query fits completely inside it. Surviving triangles still
use the original primitive test in the original order. Bounds
are released with their model payload and count in the memory high-water. Actor synchronization, moving-body updates and checkpoint refresh
invalidate cached frames through the existing epoch. They are derived state, not
serialized progress. The two renderer matrix sets have RSP syncpoints before
reuse; eviction still drains both processors.

Final synchronized timing, allocation high-water and audiovisual capture use
`n4_av_pipeline`; see [N64_PROFILING](N64_PROFILING.md). See the slice's
[evidence](evidence/N4/room-residency/RESULT.md) for measured results and limits.


## Warm texture lifetime during Temple polish

Sprites for transient draws remain warm between frames within an unchanged
residency interval, under the same 256 KiB LRU budget. Pinned room/model
textures remain protected; eviction drains queued GPU users. Room-residency
changes still release unneeded sprites. Room/model/clip payload trimming and
its strict boundary assertions are unchanged. This removes repeated sprite
loading/freeing peaks without changing texture contents or camera coverage.
See [pitch-cull and warm-texture evidence](evidence/N5/pitch-cull/RESULT.md).

## Model command recording during Temple hitch polish

The working engine now records one command block per resident model, with
Tiny3D segment 1 selecting the current fenced per-instance node matrices.
Every node retains its exact matrix push/draw/pop; static wrappers record their
own base selection. Transient models remain direct and all invalidation,
GPU drains and payload budgets remain unchanged. The shared-instance synthetic
regression and its negative control pass. Full normal Temple verification passes
at 31.258272 completed fps / 5,769,216 bytes; all payload budgets and 13,511
frame-boundary prune audits pass. That historical measurement included profiler overhead; current integration
validation records 44.130 ms worst draw after the HUD-fence correction.
The isolated source branch independently records 44.826 ms; see
[its source evidence](evidence/N5/temple-source/RESULT.md).
See [transition evidence](evidence/N5/temple-hitch/RESULT.md).
