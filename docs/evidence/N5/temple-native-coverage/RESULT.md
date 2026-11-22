# Temple native floor coverage and local pacing

21 November 2026. From merged candidate-15 source 21386ea / delivery ad0617d.
This is diagnostic evidence; no asset, engine, save-format or owner-package
change. Candidate 15 remains current. Full N5 and owner acceptance remain open.

## TREASURE: distinguish source coverage from packing

Private root: build/n64/diagnostics/temple-projection-20261121-1.
The ordinary native controller recording is unchanged. Private render-only
controls rebuild the original cached camera matrices at the existing N64 gap
view, then restore those matrices and camera globals. Original-derived source,
objects, builds, captures and traces remain ignored. The audited input and
extraction are untouched; the resolution control edits only a private writable
Monte.cfg copy through the original supported 640×480 setting.

The original renderer's actual projection is traced after drawing:

| Mode | View rectangle (x,y,w,h) | Focal X/Y | Centre X/Y within view |
| --- | --- | --- | --- |
| 320×200 | 56,36,205,128 | 102.499992 / -85.3333282 | 102 / 63.5 |
| 640×480 | 112,85,413,310 | 206.499985 / -206.666641 | 206 / 154.5 |

These are runtime values, including the original viewport rounding. They
replace the previous trial central crop. Both use the N64 gap view: eye
(-100.47467804,-36.950313568,-165.266021729), yaw -1.579935551, pitch zero.
The current N64 image is warm-source main frame 13513, tick 26077; older sky
capture 13498 has a different capture number for the same pose.

Projecting source faces through the traced original camera, with near-plane
clipping before projection, puts the two relevant edges at approximately
216.8273 and 217.8424 in equivalent N64 screen Y at X=100.5. The N64 sample
at Y=217.5 lies between them. The corresponding default native interval is
Y=151.1412–151.6826, between integer native pixel centres. The supported
640×480 view samples that strip near row 365. These CPU calculations explain
why the smaller reference image can hide the opening; they are not an RDP
coverage measurement. An earlier projection of the eye-crossing face without
clipping produced a false interior interval; its explicitly invalid JSON is
preserved, and the corrected report clips first.

The decisive control writes a varying palette-index marker into a 53×5 strip
of the original framebuffer immediately after renderer setup and before world
drawing. It changes no player, room, actor or progression state. Comparing its
actual 640×480 frame 54540 with the unmarked reference changes exactly **70
pixels**, all inside the marked strip, on rows **365–366**. Of the 29 N64 clear
pixels mapped to their nearest native samples, **28** change under the marker.
The remaining sample is not classified from colour equality alone. This is
observed framebuffer dependence at the same source edge, alongside the earlier
all-source ray misses; it is not a claim that the two machines share identical
pixel centres or raster rules. The actual reference images and marker strip
were inspected.

The thin TREASURE opening therefore also exists in the retail renderer's
coverage. Treating it as a packed-mesh-only crack and extending invented floor
geometry would misclassify the evidence. The N64 clear colour and the original
framebuffer's retained contents present the opening differently; exact backdrop
presentation remains a fidelity question. This finding does not excuse other
texture popping/overlap or establish native parity outside this view.

## Native replay and failure accounting

| Run | Observed state rows | Verdict |
| --- | ---: | --- |
| native, 320×200 projection trace | 26,110 | Every field except wall-clock elapsed_ms matches; earned exit/profile verifier and process exit 0 pass |
| native-highres, early close control | 26,098 | Every observed prefix row matches, but twelve final rows are missing; close-on-stop prevents the original earned-exit verifier, process exits 1 |
| native-poison, 640×480 framebuffer control | 26,110 | Every field except elapsed_ms matches; earned exit/profile verifier and process exit 0 pass |

All three controller-key files are byte-identical to the accepted native
recording. The failed early-close report is preserved and is not a full-route
pass. The final control allows the original earned exit to finish normally.
The 320×200 projection run also terminates normally; its longer diagnostic
wall-clock cap is not a new gameplay requirement.

## Current FLEX pacing

The current production candidate-15-source run, temple-warm-av-20261121-1,
reports **501 submitted frames / 17,970,633 us = 27.878818 fps** between progress
4,000 and 5,000. This local submitted window is separate from its drained
31.258221-fps full-route result; a sustained-30 claim is not established here.

A private 6,000-input prefix, temple-flex-20261121-1, keeps normal input and
presentation cadence, buffers telemetry until play ends and tallies CPU sections
only within ticks 4,000–4,999. It omits retained AV windows, so its timing is a
diagnostic, not a replacement production gate. All **6,001** states match;
all **3,099** submissions complete; audio counters pass with zero clips,
underruns or audited cache mismatches. Its local progress window is 501 frames
in 17,945,011 us (approximately 27.92 fps).

| Timed section | Total within 1,000 ticks | Worst call |
| --- | ---: | ---: |
| Player | 3.972836 s | 5.887 ms |
| Music/audio pump in logic | 3.262961 s | 12.983 ms |
| Particles | 2.739987 s | 18.809 ms |
| Animation | 1.323848 s | 1.594 ms |
| Effects | 1.021576 s | 3.492 ms |
| Draw, 501 calls | 4.070749 s | 24.359 ms |

Draw sub-sections and completion latency overlap these totals and must not be
added again. A second private probe, temple-flex-20261121-2, also passes all 6,001 states,
3,099 completed submissions and clean audio counters. Its window is 501 frames
in 18,025,624 us (approximately 27.79 fps). Across both logic and draw pump
calls it records 1,128 mixed buffers / 2,002 pump calls:

- Mixer call elapsed time: **3.945712 s**.
- Cache invalidation and PCM peak/clip/energy diagnostics: **0.355414 s**.
- Audit/copy/sink and cursor updates: **0.008858 s**.
- AI submission: **0.021131 s**.

These phases overlap the outer profile sections. Mixing includes waiting for
the RSP; it does not isolate CPU coefficient decoding or imply that audio
quality should be reduced. The pinned mixer source completes each synchronous
poll with a high-priority sync and also has an asynchronous driver path.
Scheduling/decoder attribution is the next investigation, with buffer lifetime,
AI readiness, retained captures, clip/RMS and save-I/O boundaries preserved.
No optimization is accepted from these timers alone. No logic, audio quality, particle capacity
or simulation step is reduced by these measurements.

The first prefix setup fails to compile because the pipeline path references
AV helpers. Its shell lacked stop-on-error and launched an owned blank ares
process after the failed build. That specific process is terminated; the
missing-ROM/no-state failure and build log remain preserved. The corrected
private prefix explicitly omits AV copies, uses the production pipeline,
builds and terminates successfully. Subsequent run scripts stop on errors.

The native coverage result rules out a speculative mesh repair. Continue
Temple polish from the measured local pacing costs, preserving gameplay,
images, audio and save behavior before proposing a new owner build.
