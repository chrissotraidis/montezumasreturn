# Temple polish and owner playtest

## Candidate 9 — current handoff

Open `build/n64/playtests/temple-polish-20261120-9/Launch Temple.command`.
The root workspace links to the private isolated-worktree package. Clean source
`385b21d` packages runtime `7460016` and runner `c6c567d`, merged in
[PR #65](https://github.com/chrissotraidis/montezumasreturn/pull/65).
All 574 package source hashes match committed source. The 4,915,200-byte ROM
SHA-256 is `ac078f415aed13a191ce1bb25b104160b7009bfa3f8eaa7bf625af650b0d224d`.

The actual launcher displays FUNNEL at 0:08 and NGCAVE at 0:19 on its first
launch, without reload. Its owned process exits 0 through normal menu quit.
Live five-second windows include 31.35, 28.39, 29.52, 31.33 and 31.15 fps;
these are separate from controlled performance gates. App-directed injected
Return does not demonstrate pause. Physical keyboard/controller behavior,
listening and owner completion remain unverified. The earlier intermittent
black-window report remains a watch item; this launch does not reproduce it.

All 101 host tests and affected baseline/render/live/control/media gates pass.
Full AV: 26,529 exact states, 13,483 completed frames at 30.639048 fps,
5,941,248 bytes and zero audio clips/underruns/cache mismatches. All 502 full
320×240 views are pixel-identical to candidate 8 with zero exposed background.
The older earned Pak continues for 2,529 exact states without changing its bytes.
FLEX improves 24.50→27.05 fps; the 61.375-ms draw hitch remains. Candidate 9
is a playtest candidate; polished-level acceptance and full N5 remain open.
Candidates 8/7/6 retain their ROMs, profiles and saves.

## Candidate 8 — current handoff

Open `build/n64/playtests/temple-polish-20261120-8/Launch Temple.command`.
The original workspace links to the package in the isolated seam worktree.
Source `b7c9f13` was clean at packaging; all 573 manifest source hashes match
the 608-file validated source set. PR #64 carries the source and this handoff.
The 4,915,200-byte ROM SHA-256 is
`cba53505ee339f277b6600b34426b0ac3c003350836c82e3eccbbe0171594609`.
Candidates 7 and 6 retain their separate ROMs and saves.

The actual packaged GUI displays NGCAVE at 0:14 after a normal GUI reload.
The first automated observation was black; startup/focus remains a rough edge,
not a proven clean first-launch experience. The guide suggests clicking the
window and using Tools > Reload Game if it stays black. Default defocus-pause
settings are unchanged. The single owned launch process exits normally.
Its short live windows include 31.35, 28.39, 30.35, 31.15 and 31.35 fps;
they are distinct from the controlled full AV and early/steady measurements.
No physical keyboard/controller feel or listening acceptance is claimed.

Updated 20 November 2026. **Temple is the immediate milestone:** polish the
first level, test it directly, and refine later development loops from the
findings. Full-game N5 remains open. Do not restart the terminated broad T2 queues.

## Current candidate 7

The verified rendering fixes are merged in PR #62 (`98d9e47`). Open
`build/n64/playtests/temple-polish-20261120-7/Launch Temple.command`.
The package's guide records controls and measured limits. All 502 matched
route captures have zero exposed background; full AV is 30.655668 fps with
5,941,248 bytes. FLEX slowdown and transition hitches remain. CANNY/NGCAVE
render in the actual interactive GUI; owner playthrough, physical controls
and listening are still open. Candidate 6 is preserved. Both launch checks
exited normally; no emulator remains active. The isolated worktree carries
the full source evidence and final handoff. Historical candidate 6 notes follow.

## New visual defect and diagnostic fix

Candidate6 contains a stripe lasting two frames near CANNY/FUNNEL: 2,682 / 4,890
untouched pixels. The room's nominal zero-rotation transform loses one fixed-
point scale unit; subsequent matrix composition magnifies origin differences.
A generic camera-anchor compensation prototype removes it across all 228 dense
captures at matching poses and passes 8 near-wall/range cases. Optimized CPU
math averages 116 us; the prototype still uses a global GPU wait and is not
packaged. Production needs fenced matrix buffers, safe command binding and
full frame/RAM/control/AV verification. See [evidence](evidence/N5/temple-temporal/RESULT.md).
The original candidate guide records the existing flaw. Main source and its
ROM remain unchanged; first-level acceptance is still open.

## Merged source fixes

The verified source slice is merged in [PR #61](https://github.com/chrissotraidis/montezumasreturn/pull/61),
following profiler [PR #60](https://github.com/chrissotraidis/montezumasreturn/pull/60).
Merged `main` is `3bdf039`, source commit `f44aab8`. Independent source checks:
84 host tests, all baseline/render/live/control gates, 26,529 exact full states,
31.258235 completed fps and 5,789,696-byte footprint. Early/steady gates measure
31.217288 / 31.264653 fps, worst draw 44.826 ms; 262,144 N64 contact cases have
zero mismatches. See [source evidence](evidence/N5/temple-source/RESULT.md).

Candidate 6 remains the existing integration working-tree build with its own
measurements below; do not substitute the isolated branch's faster result for
that package. Its ROM and all 572 source hashes are preserved. Later-level
radial-force work remains uncommitted on the original working branch, now based
on the merged source. All validation/emulator processes are terminal.

## Ready private candidate

**Candidate 6:** `build/n64/playtests/temple-polish-20261120-6/`.
Double-click `Launch Temple.command`; `Playtest Guide.txt` contains controls
and known limits. The package includes its ROM, isolated ares profile, private
saves/screenshots, session log, source/ROM manifest and `launch-smoke.json`.
Candidate 5 and its saves remain intact.

ROM **4,898,816 bytes**, SHA-256
`659cbe8a1128ff6fde2cf317385edf7ee116ac0e30113becb49cecb567ad7372`.
All **572 build-time source hashes** and the ROM hash were verified at packaging
and after the launcher check. The manifest records the current working-tree
provenance; it is not a claim that all ongoing source changes are merged.

The actual launcher opened the candidate-6 window. Native app screenshots
showed filled FUNNEL at HUD 0:07 and NGCAVE at 0:12. Normal menu quit unloaded
the ROM, the launcher exited 0, and CUA confirmed the process stopped.
This establishes launch/render/shutdown, not physical controls or listening.

Keyboard: arrows move/turn; A/D strafe; W/S look; Space jump/release rope;
X kick; Z punch; Return pause/resume. While paused, X restarts and Q/E save/load.
Space after completion/game over plays again. Physical gamepads need bindings
in ares Settings > Input. Quit ares normally to flush saves.

The ares v148 macOS profile uses Quartz input, SDL audio, video synchronization,
pause on defocus, Expansion Pak and private persistent Pak storage. Physical
owner keyboard/gamepad play and listening remain pending. Earlier app-directed
injected keys did not exercise Quartz's global polling; AI-buffer measurements
alone do not establish speaker output.

## Acceptance for this milestone

Finish Temple as a complete playable level before expanding campaign work.
Use the same private candidate for verification and owner playtesting, recording
its hash with findings. Acceptance requires:

- Normal start through the authored exit, including pickups, puzzles, combat,
  death/recovery and restart, checked against the native behavior reference.
- Captured turning, looking down, jumping/falling and room transitions checked
  for missing surfaces, overlapping textures and intermittent black areas.
  Representative stills alone do not establish temporal correctness.
- Existing 30 completed-fps and 8 MiB gates, including early animated NGCAVE;
  keep local hitches visible alongside averages.
- Physical controls and listening, then earned save, normal quit/relaunch and
  continuation through ordinary user flows.
- Playtest findings triaged by impact, blockers fixed, affected checks repeated,
  and the next-level loop revised around the actual defects found here.

A ready candidate and automated completion do not close owner acceptance.
Secondary-emulator and physical-hardware claims remain separate.

## Current verification

| Requirement | Evidence / limit |
| --- | --- |
| Normal Temple start through exit | PASS: `temple-early-fence-av-20261120-1`, 26,529 exact host/ROM states, zero position error, native event order/recovery; 12,700 points / eight treasures / two hats / one death. Owner completion pending. |
| Disappearing surfaces | Both previously reproduced defects corrected; the new frames-251/252 stripe remains open: [GPU precision](evidence/N5/render-precision/RESULT.md) and [pitch-aware culling](evidence/N5/pitch-cull/RESULT.md). Current three frame-226 control views have zero missing pixels / 59,200 scene pixels. Temporal fidelity remains open. |
| Model/HUD rendering | Synthetic clipping 8/8, six shared-model poses, and 36 cached/uncached HUD cases pass. Stale HUD invalidation negative fails 30 cases. [Early-scene evidence](evidence/N5/temple-early/RESULT.md). |
| Captured visuals | All 28 walking, 19 control and four full AV images preserve previous reference pixels. Actual early/control/HUD and all four final AV images were inspected. Representative captures, not continuous-video proof. |
| Local performance | Ordinary real-neutral-pad early window: **30.510595 fps**; warmed idle: **31.258661 fps**. Actual packaged launch: 31.35 / 31.12 / **29.92** / 31.15 fps windows. Dips remain. |
| Full AV timing | All 13,483 submitted frames complete at **31.258231 fps**. Worst profiled draw **44.130 ms**, entering EXIT at input tick 13,887. HUD average 0.302 ms / worst 1.511 ms. Profile timing includes instrumentation. |
| Memory/audio buffers | Conservative recorder-inclusive footprint **5,789,696 / 8,388,608 bytes**, including reserved 65,536-byte stack. AI: 13,876,736 frames, peak 18,932, RMS 1,710.2135, zero clips/underruns and zero 30,720-sample cache-audit mismatches. Owner listening pending. |
| Earned save/reboot | Older unchanged-codec component `temple-polish-pak-20261120-1`: 13,852-byte generation-1 save, 26,529 writer / 2,529 fresh-reader states, zero error and preserved Pak hash. This predates renderer/cache changes; current menu/media checks pass. |
| Current controls/media | `temple-early-fence-controls-20261120-1` passes pause/resume/restart, save/load, missing/full media, corrupt-generation fallback, incompatible assets and unrelated-note preservation. Physical controls pending. |
| Regression scope | All seven baseline ROMs, N3 accepted routes 5/5; N2/N2b/N2c worst 31.614 / 30.199 / 28.136 ms under unchanged 33.430-ms gate. N4 walk diagnostic 27.803 ms average / 55.996 ms worst; whole-recording N3 remains 63/125. |
| Host arithmetic | 88 host tests pass; 257,040 old/new animation samples match bit-for-bit across all 68 Temple clips. This is separate from native behavior evidence. |

## Completed implementation loop

Exact four-way pose samples and immutable rotation-segment angular parameters
reduce repeated animation work. Cached HUD commands avoid rebuilding unchanged
text. The first implementation passed averages but regressed a cold draw to
69.615 ms because replacing text drained the current scene. The correction
waits for the previous HUD's use syncpoint before freeing the old block. Full
validation returns the worst draw to 44.130 ms; cold transition cost remains.
See the [complete early-scene report](evidence/N5/temple-early/RESULT.md).

Baseline/first full session **98073**, corrected render/live/controls/full AV
**95931**, package build **50883** and actual launcher **6366** are terminal,
exit 0. All 280 measured engine/tool/script/test source hashes stayed fixed
during corrected validation. Final source manifest:
`build/n64/diagnostics/temple-early-fence-source-20261120-1.json`.
The profiler correction and Temple source slice are merged in PRs #60/#61.

## Next loop and known limits

Owner playtesting is pending. Record room, action, failure, repeatability and
available capture. Free turning/falling, unscripted routes, control feel and
sound need direct feedback. Fix findings and add focused regressions before
expanding later campaign loops. Temple is not accepted as fully polished.

The bounded early gate now covers a phase that the old warmed check missed.
It does not prove sustained 30 fps everywhere: the packaged launch still has
29.92 fps locally, the cold draw reaches 44.130 ms, and legacy walk hitches
remain. Keep those visible; do not describe the full-run average as hitch-free.

Preserve candidate 6's ROM/profile/saves while the owner may play. Check actual
process inventory before another emulator and do not compete with an owner
session. Use fresh labels. Do not restart terminal broad queues 63134/16603 or
mark the full N5 goal complete from this first-level package.

Rebuild privately with `bash scripts/n64/temple_playtest.sh <fresh-label>`.
Keep ROMs, source game data, traces and screenshots ignored. Native macOS is the
behavior reference; secondary emulators and real hardware retain their status.
