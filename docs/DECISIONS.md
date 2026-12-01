# Decisions

1. Start with the supplied U.S. retail software executable. No second region
   was supplied; retain the Glide build for later comparison.
2. Use the pinned Recomp Toolkit to test game-specific static translation.
   It supplies DirectDraw, DirectInput, Win32, audio and a native host. Disable
   its runtime translation fallback. Reconsider if original renderer code
   demonstrably requires runtime code generation that cannot be mapped to
   audited AOT bodies or replaced faithfully.
3. Keep the original CD check. Present the original ISO to Win32 as D: using
   an actual ISO9660 mount, its reported volume label, and case-insensitive
   read-only file access. Do not patch the game to bypass the check.
4. The Watcom inline decimal table helper has a small native override with
   the same register, stack and return effects. The inner call's return
   address points to constants; it is not a continuation.
5. The native software path presents the complete guest framebuffer as one
   image. Mixing it with inferred Direct3D layers lost the frame border and
   HUD in gameplay. The original rasterizer still determines every pixel.
6. Keep callback targets found through runtime observations or validated
   PE relocations in the private map generator. Do not enable fallback
   interpretation for callbacks the first analysis missed.
7. On mobile, expand the verified 320×200 live gameplay view at the host
   compositor. Preserve the original HUD bands and the proportions of the
   3D image. Offer Original Frame to restore all source pixels. Original
   menus keep their full image and input geometry; the engine and Mac
   presentation continue to use the original framebuffer.
8. The first expanded view cropped too much on wide phones and left
   disconnected strips around the picture. Default to Balanced with a
   bounded landscape crop, draw a compact HUD from original game state,
   and retain Full Width and Original Frame as separate choices.
9. Offer the original renderer's larger software modes as Detail and
   default to 640×480. The retail `monte.cfg` parser accepts 640×480 and
   800×600 and rejects 1024×768; the Temple regression passed at both
   sizes. The host rewrites only the profile copy's `R` line before boot,
   the way the Windows autorun did, so the disc and the game code stay
   unchanged. Balanced framing uses the measured 3D window for each mode.
   Original (320×200) remains the verified campaign baseline.
10. The Mac gets a native three-dot menu and a Game menu bar item instead of
    the toolkit's developer settings page. Opening it during play sends the
    original Pause first, so the game is held by its own menu. Key changes
    stay in the original Controls screen.
11. The N64 port is a new libdragon and Tiny3D engine that loads the
    player's converted disc data, following [the N64 goal loop](N64_GOAL_LOOP.md).
    The first run covers N0–N4 (Temple playable in ares), requires the
    Expansion Pak, targets ares first with simple64 and RetroArch ParaLLEl
    checked at N2 and N4, and skips movies until N5. Milestone PRs merge
    when their checks pass. Reverse if the 8 MB budget or Tiny3D's
    emulator requirements block Temple.
12. N3's tolerances (set during N3; Chris may change them): from the
    reference state, position within 0.25 units, facing within 0.1 rad and
    per-tick velocity within 1.0 unit/s over 80-tick routes. Velocity uses
    1.0 because single-tick spikes at wall and edge contacts are larger than
    any useful tighter limit while position stays within 0.25.
13. During N4's nested-pickup work, three centre/frame implementations
    reached the finish but failed the native pickup ordering. Options:
    tune the route, fit a pickup radius to the score, or measure the native
    pickup and body positions directly. Choose a fresh native DRUM/TREASURE
    entity capture to distinguish animated model centres from interaction
    centres; retain the original event order as the pass condition. See
    `docs/evidence/N4/nested-pickups/RESULT.md` for the failed experiments.
14. Prove the N4 route with open-loop controller replay and shared math.
    Target-specific host/libdragon math drifted by tick 1,481. Options were
    shared math, an in-ROM closed-loop controller, or segmented proofs.
    Shared Unlicense libdragon approximations with fused operations off
    gave identical host/ROM state rows for the entire run. The resulting
    earlier eye-gate approach needed a controller adjustment: a fixed
    wait, centring alone and short repeated jumps failed; centring and
    held jumps passed the moving panel. Keep the shared-math replay while
    state parity holds; use closed-loop or segments if a future behavior
    defeats it. Evidence: `docs/evidence/N4/rom-actors/RESULT.md`.
15. Reserve 20 MB for pre-rendered N64 music and reduce the optional,
    deferred movie estimate to 10–15 MB. The disc has 121 XMIDI occurrences,
    91 distinct byte streams and 4,856.442 seconds of distinct music. Mono
    32 kbps ULC predicts about 19.43 MB plus small headers/alignment, within
    20 MB. A Temple ARRIBA comparison gives 15.35 dB aligned SNR at 32 kbps;
    the 24 kbps prototype is smaller but loses more detail. Opus in the
    pinned converter gives 15.23 dB and a larger file on this sample, with
    a more expensive decoder. Keep ULC pending the ares performance proof.
    The other upper estimates total 27 MB, so music plus the 15 MB optional
    movie estimate totals 62 MB, below the unchanged 64 MB cartridge cap.
    The subsequent complete music size audit produced 19,352,920 bytes with
    no pre-render clipping, confirming the allocation.
    Movies remain N5 work; this is a budget allocation, not movie support.
16. The ULC music prototype passed the opening capture but failed at a
    DANGER1 loop seam in ares: the 24/32 kbps full runs saturated samples,
    although the host decoder did not clip. Long capture comparison also
    needed the mixer's twelve-bit frequency-step quantization accounted
    for; that model error was corrected. Aligning the synthesized score
    to whole ULC blocks did not fix it and was reverted. Options are a
    different streamed codec, a maintained libdragon decoder patch, or
    scheduled finite playback with engine-controlled loops. Test pinned
    libdragon Opus next, retaining exact XMIDI timing and the 20 MB music
    cap. Do not treat the initial eight-second music capture as a loop pass.
    Opus avoided saturation but ran around 25–26 fps, below the target.
    Scheduled finite ULC playback on mixer events then passed the same
    16–20 second loop-seam capture: no saturation or starvation, 31 fps,
    correlation 0.991 and SNR 17.34 dB. Use that engine-controlled loop path;
    it retains the original score timing, pitches and existing allocation.
17. Reserve 14 MB for N64 effects and reduce the optional, deferred movie
    estimate to 4–9 MB. The whole-disc PCM audit finds 874 WAV occurrences,
    683 distinct inputs and 12,854,628 compressed bytes at 22.05 kHz mono,
    four-bit VADPCM with the pinned converter's Huffman packing. The former
    8 MB allocation was an estimate and fails that measured audit. Options
    are lower bit depth/rate, slower block codecs for many simultaneous
    effects, or moving space from optional movies. Retain the tested
    four-bit sample quality and fast RSP codec and move 6 MB from movies.
    Other upper estimates total 19 MB; music 20 + effects 14 + movies 9
    gives 62 MB, below the unchanged 64 MB hard cap. Special MIDI effects
    and metadata must also fit the 14 MB allocation; the measured PCM leaves
    about 1.15 MB for them. This is a budget audit, not N5/movie support.
18. Keep block-codec effect voices on two dedicated mixer channels and
    VADPCM effects on twelve others (plus the two existing room-music
    channels). The first effects route asserted at tick 24,793 after Gog:
    the pinned mixer changes the sample unit width while retaining the
    preceding block codec's large append margin, before installing the new
    margin. A ULC-to-VADPCM channel reuse can therefore fail the buffer-size
    assertion. Options are a dependency patch, forcing all effects to one
    codec, or keeping codec classes on separate channels. Test the channel
    split without modifying the pinned library; retain finite mixer-event
    loops and record the fresh route result before claiming a fix.
    The fresh split-channel route finishes all 25,785 rows without the
    assertion, saturation or starvation; all fifteen pickup sound bindings
    match the host. Its timing spikes remain a separate profiling gate.
19. Stop and restart the N64 AI push ring around blocking Controller Pak
    filesystem work, retaining mixer state and its cached output rate and
    buffer size. Two push-to-silence-callback variants restored progress
    correctly but starved audio after loading. The pinned driver advances
    different write/play cursors in those modes; returning to push buffers
    left a hole/stall in the ring. Options are chunking filesystem work
    around audio pumping, switching all mixing to interrupt callbacks, or
    explicitly restarting AI during paused I/O. Use the driver restart:
    the fresh checkpoint run finishes with no saturation/starvation and the
    menu proof also passes. The first probe/reboot with snapshots already
    proved exact gameplay state; that did not establish sound continuity.
    Source inspection also corrected the old six-buffer description:
    `audio_init(..., 6)` means 240 ms of headroom, not six buffers. Keep that
    allocation explicit for now; latency/performance tuning remains in N4.

## 20. Measure N4 coprocessors without enlarging codec microcode

The pinned SDK's `RSPQ_PROFILE=1` build fails: the mixer exceeds DMEM by
8 bytes. Reducing the queue buffer by sixteen bytes still overflows ULC
DMEM by 16 bytes and IMEM by 104 bytes; disabling RSPQ debug with the
original queue size still exceeds ULC DMEM by 32 and IMEM by 88 bytes. These three private SDK experiments are recorded in
`build/n64/profile-sdk{,-smallqueue,-nodebug}-build.log`. The production SDK
and pinned source trees are unchanged. Do not shrink codec buffers or
silently omit music to obtain a gameplay profile. Test CPU-side hardware
counter reads and timer sampling of RSP HALT instead, recording resolution,
sampling gaps and emulator counter validity. Heap arena high-water can be
tracked independently through linker wrappers around the allocator hooks.

## 21. Replay the verified opening across the new death delays

The factory lifecycle work adds authored die times before DEATH actions.
Three feedback-only FALL skull attempts failed: the original policy lost a
hat, tighter phase tolerance still missed, and a wider centering interval
failed too. Replaying the entire preceding controller recording preserves
FALL but then reaches Waterway's gate before the delayed death action opens
it. Use its first 10,000 key/dt samples as an opening while advancing the
feedback fixture, then continue with feedback controls. The host now reaches
SEEYA with native room/score/kill/life order and 12,700 points. No state is
injected. The private input hash, regeneration revision, failures and commands
are in `docs/evidence/N4/factory-lifecycle/RESULT.md`; ares now agrees on
all 25,885 rows and native event order. The opening regenerates with the same
hash from an isolated archive of `b64749e`, so a fresh machine needs no new
private handoff recording.
The TOJAG timed walk now continues to the actual room transition when needed.

## 22. Keep the strike regression outside Waterway's defense radius

The variable-damage/recovery integration changed Waterway fight timing.
Three host routes failed after entering JEFFER with only 0.16 health: the
unchanged lift policy lost a hat while kiting, jumping through the first wait
still died during boarding, and a west approach plus circling during the idle
wait missed the lift after another early death. Their private logs are
`build/n64/strike-route-{first,jump,circle}.log`. None is a passing gameplay proof.

Options are to keep tuning the lift evasions, add a health-pickup detour, or
fight Waterway from beyond his authored 1.12-unit defense reach. Test the
last option: use ordinary turn/move/punch inputs at 1.4–1.65 units, inside
Max's existing strike box, and retain the established JEFFER route. No health,
actor state or platform phase is injected. The adopted route passes the complete host/native event audit and all
26,421 exact ares rows at 12,700 points. A separate final-approach alignment
avoids an extra 500-point Treasure pickup in the first standoff run. See
`docs/evidence/N4/strike-response/RESULT.md` for the checks and remaining limits.


## 23. Bound payloads and preserve portal activity

Keep logical state/small indices and joint metadata resident. Persistent room,
model, curve and texture payloads follow the current room and direct portal
neighbours; bounded temporary reads preserve existing farther queries and are
pruned at each frame boundary after GPU completion. Do not shorten logical
PVS or actor clocks to meet memory limits. Payload eviction invalidates static
blocks and derived collision bounds/lists. See [the design](N64_RESIDENCY.md).

Three failed synchronized methods prompted a recorded change of approach.
Damage-transform, exact-joint and segment-angle caches did not recover timing
and were removed. Collision frame reuse and conservative ordered query lists
preserve exact gameplay/contact order. The production proof preserves actual
CPU/RSP/RDP overlap, counts completed frames and retains four real AV windows;
the original serialized diagnostics remain available. Matrix reuse has RSP
fences and a buffered viewport. Cached PCM reads explicitly invalidate and
compare 24 startup buffers, including ring reuse, against actual AI output.

`residency-pipeline-4` passes at 30.1540 fps / 5,634,048 bytes with 26,421 exact
states; fresh baseline and focused regressions pass. Keep the 69.671-ms draw
spike, 12.8043-s sampled backlog and legacy short-walk regression explicit.
These measurements do not establish every-room minimum fps or physical N64
performance. [Evidence](evidence/N4/room-residency/RESULT.md) preserves the failed
attempts and the actual completion/memory/audio methods. N4's final fidelity,
SV05 Pak/reboot, restart and secondary checks remain; N5 still needs go-ahead.


## 21 November 2026 — Room precision and stable save identity

Use a 1,024-unit maximum scale for static room vertices, retaining the existing
32,000-coordinate bound and 512-unit model cap. Keep the pre-conforming room
serialization at its historical 512-unit cap for snapshot identity. The level
format already stores each room's scale; renderer and simulation code need no
change. Temple runtime, save and image gates pass for this source slice;
candidate 13 remains the packaged owner build.

The isolated DRIGHT view exposes one background pixel at a room join whose
shared source point packs differently in the two local grids. A neighbouring
edge split does not close it. Moving every room to a shared grid closes it but
widens TREASURE's existing 29-pixel gap to 93, so reject that approach. Both
1,024 and 2,048 caps close DRIGHT while retaining the 29-pixel TREASURE result;
choose the smaller increase. The actual new Temple conversion changes only
level.bin/manifest, retains collision and logical fields, and preserves asset
ID ddb9f046. Reconsider if the broader image, save or performance checks regress.
See [room-precision evidence](evidence/N5/room-precision/RESULT.md).


## 21 November 2026 — Bounded texture catalogue and evictable commands

For catalogues that fit the existing 256 KiB decoded-texture limit, preload
the complete set before play and retain it for the level lifetime. Query
uncompressed sizes first; an oversized catalogue preserves demand loading.
Stable texture addresses allow recorded room/model commands to follow warm
evictable geometry. Discard those commands after GPU completion and before
their referenced payload is freed. This preserves logical residency, payload
budgets, gameplay and save identity. Temple production/image/save gates pass;
shared T2 production AV/Pak and fresh-process newest/fallback checks also
pass. Candidate 15 packages the clean verified source and passes GUI first-load
rendering and normal shutdown; automated keyboard input still does not
establish physical-control acceptance.

Retain TREASURE's unresolved geometry/projection issue explicitly. Native
ordinary-input replay and a fixed-camera reference provide new floor evidence,
but the inset native projection has not been calibrated to N64 pixel centres.
Do not change source geometry solely to hide the current 29 exposed pixels.
See [native floor and hitch evidence](evidence/N5/temple-floor-and-hitch/RESULT.md).


## 21 November 2026 — Classify native floor coverage before changing geometry

Retain the authored TREASURE source geometry. Traced native intrinsics and a
framebuffer marker before world drawing show retained pixel dependence at the
same floor edge in the original supported 640×480 renderer. The complete
control preserves all 26,110 native states and passes the earned exit/profile
verifier. The smaller native view can hide the subpixel source opening.
This rules out a packed-mesh-only diagnosis; it does not establish identical
background presentation or excuse unrelated rendering faults. Continue Temple
polish from current local frame-pacing measurements. See
[native coverage evidence](evidence/N5/temple-native-coverage/RESULT.md).


## 21 November 2026 — Plain VADPCM effects for ROM streaming

Store PCM effects as the same 22.05 kHz mono four-bit VADPCM frames without
the optional lossless Huffman layer. This lets the pinned SDK stream those
frames with asynchronous PI DMA instead of CPU Huffman decoding. The private
FLEX control preserves all 6,001 states and reaches approximately 31.3 fps
with identical program instructions. Host checks prove identical PCM header
fields, predictor codebooks and complete VADPCM residual bytes for all 683
distinct whole-disc WAV inputs. All 70 Temple PCM streams / 280 actual RSP
playback cases match bit for bit. Full Temple/T2 AV, visual and current/older/
fallback Pak gates pass; see [evidence](evidence/N5/temple-audio-pacing/RESULT.md).
MIDI effects and music retain their codecs.

The measured PCM total becomes 14,145,342 bytes, exceeding the former 14 MB
allocation by 145,342 bytes before special MIDI effects and metadata. Reserve
16 MB for effects and move 2 MB from the optional, deferred movie estimate
(2–7 MB). Other upper estimates 19 + music 20 + effects 16 + optional movies 7
still total 62 MB under the unchanged 64 MB cartridge cap. The approximately
1.85 MB remaining in the effects allocation must cover special MIDI effects
and metadata; the assembled full-game audit remains open. This reallocates
an estimate and does not remove an implemented movie or lower audio quality.


## 22 November 2026 — Prewarm fitting model catalogues

Preload immutable model payloads before gameplay when the complete aligned
catalogue fits the existing 320 KiB model cache. Temple's 300,000 bytes and
T2's 266,992 bytes fit; larger catalogues retain demand loading. Physical
caching remains separate from the protected current-room/direct-neighbour
set, which still controls logical residency. No cache cap, active room, model
content, save format or GPU eviction fence changes.

A controlled 16,641-state Temple prefix reduces the first boss draw from
41.770 to 28.442 ms. The entire prefix's worst draw becomes 29.845 ms, with
8 KiB more observed memory; average draw rises 0.080 ms. Preloading takes
60.811 ms before the gameplay clock. All 107 host tests pass, including
preflight refusal and pending-GPU ownership checks. Full Temple/T2 production,
image and current/older/fallback save validation passes within 8 MiB. Full
Temple worst draw is 30.919 ms with unchanged 775 images; mean draw rises
0.056 ms and the late boss-fight dip remains. See
[scoped evidence](evidence/N5/temple-model-prewarm/RESULT.md). Candidate 16
remains current until the verified new source is packaged.


## 1 December 2026 — Harkinian Pad touch controls on iPhone and iPad

At the owner's request, the iPhone and iPad touch controls now use the owner's
[Harkinian Pad](https://github.com/chrissotraidis/harkinianpad) N64 overlay
(checked at `2a0525a`) in place of the GalaxyPad-style controls. The look
matches its UIKit buttons: translucent near-black circles with a two-point
white rim and white labels, plus a blue A, green B, red Start and amber C
buttons. The stick is a dark well with a blue knob that is 43% of the base
size. The phone and tablet layouts reuse the normalized centers and point
sizes that Harkinian Pad accepted on physical devices: stick 150/116, face
buttons 66/52, D-pad 52/44 and C buttons 46/40 (tablet/phone).

Montezuma's actions follow the N64 build's mapping, so the touch, N64 and
Kishi controls teach one scheme:

| Touch | Key sent | Action |
|---|---|---|
| Stick | Arrow keys | Walk and turn |
| D-pad | Arrow keys | Original menus, and walking or turning |
| A / B / Z | LCtrl / Space / LShift | Jump / kick / punch |
| C-up / C-down | PageUp / PageDown | Level the view or glance up / glance down |
| C-left / C-right | Z / X | Strafe |
| Red ▶ (native) | Pause action | Original Pause menu |

Montezuma's separate look stick is removed. Harkinian Pad has no second stick,
and the N64 build already plays with C-button looking. Controllers and the
mouse keep free look. L and R are left out because the PC game has no
shoulder actions; the N64 build uses them only for pause-screen save and
load. Z does not latch: Harkinian Pad latches Z for Ocarina of Time's
targeting, but here Z is a punch.

Start stays a native UIKit button so it keeps the existing rule for when the
game can be paused. It takes Harkinian Pad's red ▶ circle and its landscape
position. The `•••` button uses the same dark circle and rim in the launcher
and in play. It sits at top center during iPhone landscape play and at 38
points in the upper-right safe area on iPad, and it stays available whatever
the touch settings are. It does not move to the bottom while open: Harkinian
Pad moves it there only to clear Shipwright's tab bar, and this app's menu is
a native UIKit menu anchored to the button. Portrait has no Harkinian Pad
reference, so it keeps the same groups in the reserved area below the game.
The existing Edit Layout, opacity, haptics and Always Show settings are
unchanged.
