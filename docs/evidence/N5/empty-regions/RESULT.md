# Temple particle queries and framebuffer capture integrity

20 November 2026. Runtime source `7460016`, capture runner `c6c567d`, branch
`codex/n64-temple-empty-regions`. All affected checks pass. Candidate 9 is
the private owner handoff; candidates 8/7/6 and their saves remain preserved. Temple polish/owner acceptance
and full-game N5 remain open; campaign expansion stays deferred.

## Result

The ordinary Temple replay preserves all **26,529 states**, byte-identical to
candidate 8. All **13,483 submitted frames complete at 30.639048 fps**; measured
footprint **5,941,248 / 8,388,608 bytes**, including recorder and reserved stack.
The four actual AV images and **502 ordinary-input views across 24 rooms** are
pixel-identical to candidate 8. Full 320×240 inspection finds zero exposed
magenta pixels, including borders. The FUNNEL→NGCAVE and DROP→FLEX consecutive
frames and overview sheets 4/8/11 were visually inspected; earlier candidate-8
inspection remains applicable to the identical reference images.

Particle CPU total falls 4,920,817 → 3,340,142 us (about 32%). The FLEX submitted
progress 4,000–5,000 interval improves **24.5025 → 27.0484 fps** (501 frames /
18,522,344 us). This interval is separate from the drained full-route gate.
Full-route rate is effectively unchanged (candidate 8: 30.661359 fps), and
local performance remains below 30 fps. Worst draw **61.375 ms**, scene worst
46.855 ms and particle peak 20.370 ms remain. No locked-30-fps claim is made.

Audio: 14,155,776 frames, peak 20,936, RMS 1,698.1676, zero clips/underruns and
zero mismatches among 30,720 audited samples. Physical listening is unverified.

## Implementation and experiments

The particle pool owns an optional cache for its first 32 slots. A proof skips
static geometry only when an expanded point box and maximum radius contain no
triangle AABB candidates in the room or its direct neighbors. All potentially
contacting queries and all moving bodies retain the original path and order.
Later slots and allocation failures use the complete query. Capacity (1,024),
all ten substeps, births, expiry, RNG and save encoding remain unchanged.
Collision-grid replacement/eviction invalidates proofs; particle reset and
snapshot load clear them. Room bounds/links remain immutable for the level.

Profiling identified collision candidate retrieval/filtering as roughly 51% of
passive-particle CPU work. A shared four-entry cache regressed and was rejected.
Ordered per-slot lists cost 94–98 KiB for about 4% local improvement and were
also rejected. The simpler empty-region proof yielded identical-code private
A/B improvements of 5.11% and 5.04%, with 6,001 identical states in each pair.
The smaller diagnostic used 1,792 bytes for 32 slots, 47,238 proof hits and
34,452 static skips among 48,750 queries. The production layout is caller-owned;
its actual overall footprint is measured above, not inferred from prototypes.

## Capture failure and correction

Initial remaining-validation session 30710 exits 1 because a host GPU stderr
diagnostic splits a framebuffer hex row on the shared stdout/stderr PTY. The
runner also formerly filled missing rows with black. New regression tests
reproduce both defects. Host stderr is now retained separately. Frames require
complete, correctly sized hex rows and valid framing; malformed, duplicate,
orphaned or unfinished frames fail and retain `capture-error.json` plus a
terminal result. No missing pixels are fabricated.

All four rendering probes pass with the corrected runner, including 24 room-seam
cases. The recovered room-seam ROM is byte-identical to the failed probe.
The prior 502 reference images contain no entirely black rows. Capture integrity
is corrected; the earlier interactive black-window observation remains open.

## Verification

- **101 host tests pass**, including 600,000 independent conservative geometry
  queries, 150,004 ordered scene comparisons under ASan/UBSan, moving spheres,
  uncached slots, payload/radius invalidation, reset/load clearing and three
  capture-transport tests.
- Seven baseline ROMs finish; N2/N2b/N2c worst 31.176 / 30.813 / 30.083 ms,
  no geometry falls. N3 routes 5/5; whole-recording host diagnostic 63/125.
  Legacy N4 walk: no falls, 28.433-ms average / 56.720-ms worst (diagnostic).
  Only ares wall allowance changes 240→600 seconds; N2 timing limits stay fixed.
- Rendering clipping/model/HUD/room-seam and allocation-footprint gates pass.
  Early animated/steady NGCAVE: **30.662655 / 31.260687 completed fps**.
- Pause/resume/restart, save/load and missing/full/corrupt/incompatible media
  checks pass, including preservation of unrelated notes.
- Older earned Pak fresh-process continuation: **2,529 exact states**, unchanged
  Pak bytes, zero audio clips/underruns/cache mismatches.
- Full 502-view replay completes with exact state parity. All 315 frozen source
  hashes match committed blobs at `c6c567d`. The original 314-file AV manifest
  is preserved; its only later engine-file change is a comment, with a recorded
  diff. The other additions are the capture runner and its tests.

Private artifacts remain ignored under `build/n64/diagnostics/temple-empty-regions-source-20261120-1/`
(`av-verification.json`, `capture-recovery.json`, `final-verification.json`,
`committed-source.json`, source manifests and images). Full AV is under
`build/n64/campaign/temple-empty-regions-av-20261120-1/`. Logs:
`temple-empty-regions-host-final.log`, `temple-empty-regions-av.log`,
`temple-empty-regions-remaining.log` (retained failure), and
`temple-empty-regions-resume.log` (terminal exit 0). No game data or ROM is committed.

## Private candidate 9 handoff

Clean source `385b21d` packages the verified runtime. ROM 4,915,200 bytes, SHA-256
`ac078f415aed13a191ce1bb25b104160b7009bfa3f8eaa7bf625af650b0d224d`; all 574
package source hashes match committed blobs. The root launcher link points to
`build/n64/playtests/temple-polish-20261120-9/` in the isolated worktree.

Actual first launch shows FUNNEL 0:08 and NGCAVE 0:19 with no reload. Normal
menu quit ends the owned process (session 6906 exit 0); no ares remains.
Injected Return does not visibly pause, so physical controls remain unverified.
No listening acceptance is claimed. Candidate 9 guide and private handoff.json
record scope/limits. Source fixes merge as `2808559` in PR #65. The original
checkout's separate 18 source changes and earlier candidate hashes are preserved.
