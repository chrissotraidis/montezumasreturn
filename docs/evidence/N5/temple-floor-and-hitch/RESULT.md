# Temple native floor and draw-hitch investigation

21 November 2026, from merged PR #72 / beb86ce. The source slice passes its scoped gates; candidate 15 now packages the verified change. Full N5 remains open.

## Native floor evidence

Private run root: build/n64/diagnostics/temple-floor-20261121-1.
The first adaptive CompleteTemple run times out at the SouthBridge approach
at tick 16,673. Its first yaw divergence from the accepted recording is tick
16,143. This failed run remains separate. An earlier setup attempt stops before
launch because the shared n64/ref symlink resolves outside this worktree's
permitted diagnostic output root.

Replaying the accepted temple-full-2 held keys by controller sequence completes
Temple, passes the original earned-exit/profile verifier and matches all 26,110
reference rows in every column except wall-clock elapsed_ms. The script exits
zero. There is no player/camera injection in this native-replay run. Selected
actual approach and exit captures were inspected; the original output is
320×200 with an inset scene, distinct from N64's 320×240 output.

Two private camera controls use the same recorded inputs. Changing only five
camera globals and restoring them after drawing has no visible effect: cached
matrices preserve the moving view. It is an ineffective same-view control.
The second control also rebuilds and restores the native cached matrices using
the original matrix helpers. Its TREASURE background now holds steady at the
requested eye (-100.47467804, -36.950313568, -165.266021729), yaw -1.579935551,
pitch zero. Six actual views were inspected. Both controls still match all
26,110 restored reference rows and pass the exit/profile checks with script
exit zero. Original-derived modified translation stays ignored and private.

The native fixed view shows a dark floor border. The inset projection has not
been calibrated to the N64 projection; a labelled trial central crop is not a
pixel correspondence proof. Source CPU rays also ignore objects. This evidence
does not establish that native leaves the same 29 pixel centres uncovered.
TREASURE remains unresolved; no invented floor repair is selected.

## Reproduced draw hitch

Private roots: build/n64/diagnostics/temple-hitch-20261121-{1,2}.
Both diagnostic ROMs replay the first 16,640 normal controller inputs and match
all 16,641 expected states. No player/camera injection occurs. The private
pipeline omits retained AV capture windows and records section timers in RAM,
then prints them after play. These are diagnostic costs, not replacement
production AV gates or pure GPU/ROM-I/O measurements. Audio counters pass.

The baseline reproduces the worst draw at input 16,608: 60.217 ms total,
52.514 ms scene. Only JEFFER and EXIT are drawn immediately before it. TOJAG
and PLACE enter the submitted draw set at that input; PLACE mesh submission takes 15.800 ms,
and its object pass 30.516 ms. Subsequent PLACE mesh passes take roughly
10–12 ms and objects roughly 6–8 ms. Detailed object profiling is the next
measurement; these aggregate phases cannot identify loading, posing or command
creation individually.

A private control retains unneeded sprite bytes across residency boundaries
inside the existing 256 KiB LRU instead of forcibly freeing them. At input
16,608, scene cost falls to 46.164 ms; PLACE mesh is 10.905 ms and objects
28.855 ms. However, the prefix still has a 57.156-ms worst draw at input 1,571.
Retained textures rise from 115,232 to 190,576 bytes; payload peak rises from
648,336 to 723,680 bytes. This is not an accepted hitch fix and has no new
owner package. Do not broaden these prefix measurements into full-game timing
or memory claims.

Candidate 14, original inputs and the root checkout's unrelated work remain
unchanged. Its previous production gates retain their documented scope.

## Bounded texture prewarm and command reuse

A third private prefix separates individual object passes. The cold 26-node
boss model accounts for 23.547 ms at input 16,608 (5.507 ms posing, 18.040 ms
drawing), versus 5.318 ms on the next draw. The model was absent from its cache
and outside the protected logical resident set. All 16,641 states still match.

A fourth prefix preloads the complete 89-texture catalogue before gameplay.
Uncompressed sizes queried through asset_fopen total 197,224 bytes, within the
existing 262,144-byte texture limit. Worst draw falls to 50.163 ms; all 16,641
states and audio counters pass. A synthetic oversized 178-entry catalogue
correctly declines preloading with zero cached texture bytes. Its initial
attempt fails the later gameplay asset-count check because the enlarged test
catalogue was left installed. Restoring the original catalogue after checking
the fallback passes the 501-state opening and audio. This is a synthetic budget
control, not a claim about a larger campaign level.

The sixth prefix combines complete texture prewarm with recorded geometry for
warm, evictable rooms/models. Existing model eviction invalidates model command
blocks; room eviction now frees its command block before releasing payload
bytes, after the stream's GPU fence. Recording outside the protected resident
set is enabled only when the whole texture catalogue stays loaded. Larger
catalogues preserve the prior demand-loading/direct-drawing behavior. Logical
room activation, controller inputs, asset data and save format are unchanged.

All 16,641 prefix states and audio counters pass. Worst draw is 43.576 ms at
input 16,608, scene 38.842 ms; PLACE mesh takes 5.096 ms. The cold boss pass still
takes 21.621 ms, then 1.072 ms on the next draw. This reduces the reproduced
hitch but does not eliminate it. These diagnostic results are not production
frame-rate or full-route image acceptance.

## Public-source validation

Private run root: build/n64/diagnostics/temple-warm-source-20261121-1.
All 107 host tests pass (including three semantic-checkpoint tests). All seven
baseline ROMs, N3 5/5 routes, rendering/projection, memory and controls/media
checks pass. Early/steady timing is 30.531997 / 31.257447 fps. The synthetic
shared-model GPU test compares direct, resident and warm-texture command paths
across two instances and six poses: all 18 rows pass with zero differences in
921,600 compared pixels. Its four retained images were inspected.

Production AV in campaign/temple-warm-av-20261121-1 matches all 26,529 host/ROM
states and the native room/score/kill/life event order. The host rows and input
recording also match the accepted precision source exactly. All 13,483
submitted frames complete, with four retained-capture waits: 31.258221 fps and
a 6,395,904-byte recorder-inclusive footprint under the unchanged 8 MiB gate
(122,880 bytes above the accepted precision build).
Worst draw is 44.850 ms at input 16,608, versus 60.938 ms in accepted precision
source; scene is 37.952 ms. A local hitch remains. Audio counters pass with
13,876,736 AI frames, peak 18,951, RMS 1708.9032 and zero clips/underruns. These
are counter/capture checks, not physical listening. All four AV images and
31 controls/media images were inspected and are pixel-identical to their
accepted precision counterparts.

Main and secret-route capture runs match 26,529 and 21,922 states respectively.
All 529 main and 246 side images and their tick/eye/yaw/pitch/room metadata
match the accepted precision captures exactly. This transfers the prior
visual verdict by exact equality; it is not a claim to have individually
re-viewed all 775 new files. TREASURE retains its known 29 exposed pixels;
side captures expose none. A private paired render control in temple-warm-pair-20261121-1 matches all
16,641 states and audio. It retains the normal draw cadence, then compares
each actual warm draw with a second draw of the identical state through the
previous resident-only/direct-transient branch after draining GPU users and
invalidating object commands. All 61 pairs (ticks 16,521–16,641, including
input 16,608 / logged tick 16,609) have identical pixels and camera metadata
and zero exposed background. All 122 actual images were inspected in four
contact sheets. The distant PLACE/boss work is submitted behind nearer room
geometry in this view; this is a rendering ablation, not an unobstructed boss
view, independent second route, or performance proof.

The current earned Pak writer, reset/load and fresh-process reader pass
26,529 writer and 2,529 continuation states. The 13,853-byte record retains
CRC 45a64b76, preserves the unrelated 512-byte sentinel and leaves Pak bytes
unchanged after reading. All 18 writer/reader images were inspected. Current
writer AV images and reader images match the precision reference exactly.
An initial reader comparison mistakenly used the older 512-precision camera
build; that difference and corrected comparison are retained explicitly.
Legacy and camera-format readers each pass 2,529 states and audio, preserving
the supplied Pak copies. Their eight actual images were also inspected.

## Shared T2 regression and checkpoint harness

The shared renderer's normal-start T2 component matches all 33,927 host/ROM
states, including the earned mixed-skull save and authored T2DOWN exit. It
uses the complete prewarmed 70-texture catalogue. The original postcheck fails
because fixed host restore tick 31,900 now falls outside the mixed-skull
encounter. All actual ROM restore checks pass. The failed report is preserved.

The driver now selects an observed mixed living/dead SKB0/1/2 state in SKBROOM
when fixed checkpoints miss it. Its independent host audit replays the exact
existing recording with the extra checkpoint, requiring identical full player
rows, entity bytes and controller inputs, and a real restore at that state.
At tick 31,764 the audit passes: all 33,927 player rows and entity bytes match,
inputs are identical, and both host/ROM mixed-state requirements pass along
with all fourteen factory products and the authored exit. Three synthetic
tests reject absent/incomplete/nonfinite mixed states and entity changes
hidden by unchanged player rows. No gameplay correction or relaxed encounter
requirement is involved.

The older November 19 T2 route has 34,052 states and differs in score/timing.
Those gameplay/fixture differences predate this cache slice; host simulation
does not compile the changed renderer. Historical native/full-trajectory
parity is not claimed. T2 Pak scripts also update their expected size from
11,706 to 11,707 bytes for the previously added camera-state byte; current
component snapshots already show that size. All 157 actual component images were inspected in four sheets. Exactly seven
images have a majority-black scene, each at an explicitly logged factory
inspection camera outside room geometry. They remain diagnostic views, not
ordinary player views or texture-failure evidence. Full T2 production AV/Pak in level-runs/temple-warm-t2-av-20261121-1 passes
all 33,927 host/ROM states, four retained AI/framebuffer windows, residency and
audio. All 23,937 submissions complete at 30.748455 fps with a 6,227,968-byte
footprint. Worst draw is 28.515 ms at input 31,635. Both 11,707-byte Pak
generations round-trip at the earned checkpoint, preserving the unrelated
512-byte note; combined I/O is 2.766781 seconds, a remaining save pause.
All four actual AV images were inspected. Audio has 24,843,776 AI frames,
peak 20,843, RMS 1524.5295, zero clipping/underruns and zero audited cache
mismatch. Fresh-process read/fallback in level-runs/temple-warm-t2-pak-20261121-1 passes
7,080 states and audio per reader, preserving the unrelated 512-byte note and
leaving media bytes unchanged. All 22 actual writer images and sixteen reader
images were inspected; the eight newest/fallback image pairs match exactly.

The standalone writer completes all 33,927 states, both writes and the real
round trip. Its original physical-header postcheck then fails because it
expects feature flags 15; the earlier camera slice added bit 16, making the
current flags 31. Both actual saved headers show 31. The completed writer,
failed log and Pak remain preserved. A corrected physical-header audit checks
both 11,707-byte generations, current asset ID 78d03c25 and flags 31, then the
public script's unchanged read/fallback bodies run against those bytes. Both
pass. This is a checker repair, not a format change or replayed writer.

The final public 619-file source audit records only that assertion change
since the earlier freeze; all engine files remain unchanged. Main, side and
paired capture engines also match their frozen 121-file manifests. The root
checkout's unrelated world.h/mr64conv.py hashes remain unchanged.

Candidate 14 and its saves, original inputs, and unrelated root work remain
unchanged. Source 21386eac6d3c03aa3f88720248cd630407470129 is merged in
[PR #73](https://github.com/chrissotraidis/montezumasreturn/pull/73) as
bb503bf5bd644b636de385662026ad9e271e1d66.

## Candidate 15 delivery

Private package: build/n64/playtests/temple-polish-20261121-15. The root
checkout has a new shortcut with the same relative folder/launcher name.
Clean package source is 21386ea, with an empty source diff. All 579 source
hashes match the package commit, current tree and merged main. ROM size
4,915,200 bytes; SHA-256
da3d9f3a8b950a2594b784ca2cf2d906aa02edde76d93a5ea8efc1f05593db68.

Finder's actual launcher opens one ares process. The first ROM load renders
FUNNEL at TIME 0:08, score zero, three hats and 0/84 treasure; no reload or
settings change is used. It then renders NGCAVE. Its actual screenshot
Montezumas-Return-Temple 2026-11-21 21-24-39.png shows TIME 0:53 and was
inspected. Normal Quit menus unload the ROM and close ares; final app
inventory shows isRunning=false.

A focused image click followed by Return holds of 200/1,000 ms and a Right
hold of 1,500 ms does not pause or turn. The live log continues paused=0
and the stationary NGCAVE pose. These automated events do not reach ares's
polled game input; they supply no physical-control or GUI save/load pass.
The synthetic controller tests and real Pak tests retain their separate
scope. Native TREASURE projection correspondence, physical controls/listening,
owner acceptance and the full N5 coverage audit remain open.


## Later native coverage classification

The [measured projection and framebuffer control](../temple-native-coverage/RESULT.md)
now classifies the thin TREASURE strip as a source-edge coverage gap also
present in the original renderer. It supersedes the earlier uncalibrated
comparison as the latest evidence; exact background presentation remains open.
Candidate 15's source, artifacts and scoped validation above are unchanged.
