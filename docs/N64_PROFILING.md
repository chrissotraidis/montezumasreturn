# N64 gameplay profiling and retained captures

The merged source independently passes at 31.258235 completed fps and a
5,789,696-byte footprint; worst draw is 44.826 ms. Source-branch early/steady
checks are 31.217288 / 31.264653 fps. [Source evidence](evidence/N5/temple-source/RESULT.md)
keeps these distinct from candidate 6's integration measurements below.


Latest Temple polish measurements are in [the early-scene evidence](evidence/N5/temple-early/RESULT.md):
ordinary early/steady 30.510595 / 31.258661 fps; recorder/profile full run
31.258231 fps, 5,789,696-byte footprint, worst draw 44.130 ms. Actual launcher
still has a 29.92 fps local window. Do not infer hitch-free play from averages.


`bash scripts/n64/temple.sh <fresh-label> n4_profile` builds the normal
Temple controller replay with optional instrumentation. `n4_av` adds four
private evidence windows: opening, the first enemy hit, the first Gog hit,
and completion. Both use the production pinned SDK and normal music/effect
codecs. They run with video synchronization and SDL audio on the pinned macOS ares
v148. Earlier CoreAudio-labelled captures retain AI-buffer evidence only; that
unsupported driver name did not establish live speaker output. Outputs remain
in ignored `build/n64/campaign/<fresh-label>/`.

The production-pipeline proof is
`bash scripts/n64/temple.sh <fresh-label> n4_av_pipeline`. It preserves the
interactive ROM's CPU/RSP/RDP overlap. The original `n4_profile` and `n4_av`
remain serialized diagnostics: they wait for every frame before continuing
logic. Their results remain recorded and are not relabelled as production
measurements.

The pipeline proof uses the same detach/completion callback as production
presentation. It counts completed frames, timestamps each completion, and
drains the final submissions before reporting. The checker requires identical
submitted/completed/fence counts and four retained-image waits; the 30 fps and
8 MiB gates are unchanged. Only the four requested framebuffer copies wait on
the CPU. Both production and proof wait for each of the two matrix buffers'
RSP syncpoints before reusing it; a third display buffer cannot cause a matrix
set to be overwritten while queued geometry still reads it.

Every campaign state row is retained in RAM and transmitted after timing
and playback stop. Full row parity, native event ordering, regeneration,
music requests and effect bindings are still checked. Ordinary integration
ROMs retain their existing immediate trace/framebuffer output. The proof
ROM measures CPU sections independently and reports the frame count and
elapsed emulated time. The host harness timestamps progress reports so
emulated time can also be compared with wall time.
The probes accumulate each recorded input's original delta into a playback
deadline and pump audio while waiting; they cannot race ahead merely because
the CPU finishes a tick early. Missed deadlines are measured rather than
discarded or hidden by resetting the clock.

## Memory

Linker wrappers observe `sbrk`, `sbrk_top`, malloc, calloc, realloc and
memalign from startup. The arena high-water tracks every successful heap
boundary change, including transient allocations during asset loading.
The conservative footprint is the static image end plus the largest
simultaneously reserved arena/top allocation and the SDK's 64 KiB stack
reservation. This measures reserved RDRAM, not just live malloc bytes.
The separately reported `used_observed_peak` samples mallinfo after public
allocation calls and at frames; internal realloc transients may be absent
from that live-byte statistic, but cannot escape the arena high-water.

The proof's retained traces and optional audio/images count toward its
actual footprint. They are absent from the interactive ROM. The 64 KiB
stack is a reservation, not a measured stack high-water.

## RSP and RDP

A 1 ms timer samples the RSP HALT bit and RDP command/pipe busy status.
The report includes sample counts, maximum callback gap, and activity
estimates computed from the observed duty fraction. These are statistical
activity measurements, including waits, rather than individual microcode
instruction counts. CPU times include the timer's overhead.

The frame completion fence measures the time from submitting the end of
the frame until the queued RSP/RDP pipeline completes. It is a conservative
RDP completion-latency bound that includes queued RSP geometry and audio;
it is not a pure RDP execution time. In ares 148 the Vulkan backend submits
work to paraLLEl-RDP and waits for its timeline at SyncFull. Its emulated
busy registers can switch between 0 and 1 rather than count cumulative
RCP cycles. The tool checks monotonicity and reports unsupported busy
counters as null timing, never a fabricated zero or a wrapped huge value.
See the official [DPC register implementation](https://github.com/ares-emulator/ares/blob/v148/ares/n64/rdp/io.cpp)
and [Vulkan submission/completion implementation](https://github.com/ares-emulator/ares/blob/v148/ares/n64/vulkan/vulkan.cpp).
Actual GPU busy nanoseconds and physical N64 timing are not established by
these emulator measurements. In the pipeline proof, completion callbacks
measure that latency without blocking the next logic tick. Callback latency
and CPU draw submission overlap and must not be added as serial costs. The
reported whole-run elapsed time includes completion of the final frame.

The SDK's built-in RSP queue profiler could not coexist with the pinned
mixer/ULC microcode within the 4 KiB instruction/data memories. Three
private build experiments and the resulting method change are recorded in
Decision 20. The canonical SDK and source dependencies remain untouched.

## Audiovisual windows

The AV probe copies four completed 320×240 RGBA16 framebuffers and four
64,000-frame stereo windows from the same buffers passed to AI. It exports
them only after the run, so ISViewer image/PCM transmission cannot stall
playing, change animation timing or drain the audio ring during the proof.
`n64/tools/av_log.py` checks the window order, lengths, non-silence, clipping
and matching framebuffer files. It writes labeled PNG/WAV files plus timing
metadata. This is four actual paired capture windows, not continuous video.

Metadata identifies the request’s controller tick/stage time, the next
completed rendered frame and the first generated audio sample. The opening
request is made at initial state; its image is the first subsequently
completed frame. Generated audio is ahead of playback by the
normal AI queue latency (up to 240 ms); the windows do not claim sample-exact
synchronization with the displayed frame. The completion window retains
the real final state while the last two seconds of sound reach AI.


The [final N4 integrated audit](evidence/N4/completion/RESULT.md) supersedes
prior timing figures: `final-n4-av`, source `f93c081`, completes 13,218 frames
at 30.2960 fps with a 5,650,432-byte recorder-inclusive footprint. Four real
AI/PNG windows pass. Keep its 69.658-ms draw spike and 14.552059-second sampled
deadline backlog explicit; a passing average does not remove local hitches.


## Temple ordinary-live polish regression (20 November)

`bash scripts/n64/idle.sh <fresh-label>` measures the production live loop
with neutral real joypad polling, SDL audio and video synchronization. It
warms for 1,000 ticks, then counts 500 submitted frames over 1,000 ticks and
drains their queue before taking the end time. A screenshot is taken after
the measured window. This local NGCAVE test is separate from the whole-level
AV average and still requires 30 fps.

Geometry command caching reaches 27.007471 fps. Exact local animation samples
and fenced matrix reuse improve the isolated gate to 29.475710 fps, still a
failure. Exact per-tick room-contact reuse then passes at **30.371920 fps** after the miss-overhead correction:
500 completed frames / 16,462,575 us. Moving-body contacts remain direct and
no point/radius rounding is used. The final-source whole-level production AV/memory
run `t1-temple-polish-final-av-20261120-1` passes: 13,483 completed frames at
31.204906 fps, 5,748,736-byte recorder-inclusive footprint, zero audio clips or
underruns. Worst draw remains 131.478 ms; the average does not erase hitches. See the [polish evidence](evidence/N5/temple-polish/RESULT.md)
for diagnostic scopes, rejected controls and current verification, and the
[Temple ledger](N64_TEMPLE_PLAYTEST.md) for owner acceptance.


The later pitch/frustum correction and bounded warm textures supersede that
full-run number: `temple-visual-final-av-20261120-1` passes at **31.237781 fps**
with 13,483 completed frames and **5,711,872-byte** recorder-inclusive footprint.
The current actual neutral-input idle gate is **30.380352 fps**; canonical
N2/N2b/N2c worst frames are 31.732 / 30.264 / 28.226 ms. The real packaged
launch still reports early/moving windows down to 24.38–28.98 fps before settling
near 31. Worst full-run draw is 129.412 ms entering EXIT at input tick 13,887 (CSV state 13,888). These
remain explicit local polish failures alongside the passing aggregate gates.
Candidate 4's launch is verified; owner physical play/listening remain pending.


The shared-model command-block follow-up supersedes those candidate-4 figures.
`temple-model-block-final-av-20261120-1` completes 13,483 frames in 431,341,822 us
(**31.258272 fps**), at **5,769,216 bytes** including recorder/stack reservation.
Worst draw falls from 129.412 to **90.506 ms** at the same EXIT crossing; scene
worst is 75.445 ms. Node poses and payload/GPU lifetimes are unchanged. The
instrumented pair attributes the improvement to model command recording
(61.888→37.050 ms), with inclusive section scopes. Ordinary NGCAVE idle is
31.290394 fps, but candidate 5's actual launch still has a 27.52 fps window.
Full AV, baseline, controls and the new shared-instance pixel regression pass;
owner physical play/listening and remaining local hitches stay open. See
[the complete proof](evidence/N5/temple-hitch/RESULT.md).


## Observer-cost audit (20 November)

The standard full AV profile includes per-allocation `sys_get_heap_stats` calls;
it is not uninstrumented ordinary play. A private normal-crossing audit records
163 such queries / 45.109 ms in one update, including 7.927 ms inside sprite
asset loads. The ordinary `n4_play` ROM has no allocation wrappers. Earlier
90.506 ms standard-profile timing is valid at that instrumented scope, not an
exact production hitch measurement.

A private control keeps conservative arena/top footprint observations on every
allocation/growth hook and samples expensive live-used statistics at frame/
start/report boundaries. It preserves 14,021 states, the EXIT image and the
same 5,687,296-byte partial footprint, but records 41.439 ms worst draw. Both
observers capture an allocation freed before a frame sample; a frame-only
footprint negative control fails. No game speedup or lower memory usage is
claimed. The profiler correction is now adopted and full-level validation passes:
`temple-observer-final-av-20261120-1`, 26,529 exact states, 13,483 completed frames
at 31.258304 fps, the same 5,769,216-byte footprint and four identical captures.
Worst profiled draw is 43.330 ms. The ordinary play ROM rebuild is byte-identical
to candidate 5. The asset-free transient-memory regression is now in the baseline,
and the verifier reports the sampling scopes explicitly. Draft PR #60 isolates
this tool correction with 82 clean-branch tests/pulse; the polish tree has 88
passing tests. Next work targets the actual ordinary animated scene. [Details and next action](evidence/N5/temple-hitch/RESULT.md).
