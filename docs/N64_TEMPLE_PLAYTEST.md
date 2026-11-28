# Temple polish and owner playtest

**Current owner playtest.** Use the current standalone cartridge and launcher linked in the [review handoff](REVIEW_HANDOFF.md). That page identifies the exact build and its checksum. The numbered candidates below are historical. Record the emulator or flash cartridge, controller, available memory and the first room or menu where the observed behavior differs from the [verified interface](evidence/N64_DEMO/temple-interface/RESULT.md).

**Temple candidate 23 is available for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-23/Launch Temple.command`.
Clean merged source `0ddbbc9` includes [PR #92](https://github.com/chrissotraidis/montezumasreturn/pull/92).
All 619 source hashes match that commit; all 196 core assets match candidate 22.
ROM: **5,177,344 bytes**, SHA-256
`e9bd170779ad2cecc9a9019b1a9e2a48b396d08e80a0fb31313e45cde2a1b61f`.
The first ROM load renders NGCAVE without reload; the retained TIME 2:17 image
was inspected, and normal Quit unloads the ROM and closes ares. The matching
full-route AV benchmark passes at **30.672495 completed fps / 7,260,160 bytes**,
with worst draw **40.365 ms**. However, actual idle GUI play has early five-second
submitted-draw windows as low as **23.74 fps**, later settling around 30 fps.
This is **not sustained live 30-fps acceptance** or hardware evidence. Candidate
22 also has early sub-30 windows. Broader visual fidelity, physical controls,
listening, GUI Pak interaction and owner acceptance remain open. Candidates
21–23 share the lighting profile; switching from 20 or earlier needs a new save.
All earlier folders/saves and the older root Finder shortcut are preserved.
Full N5 remains open. See [object-pose evidence](evidence/N5/object-pose-prewarm/RESULT.md).

**Temple candidate 22 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-22/Launch Temple.command`.
Clean merged source `cbb9d05` comes from [PR #90](https://github.com/chrissotraidis/montezumasreturn/pull/90).
All 619 source hashes match that commit; all 196 core assets match candidate 21.
ROM: **5,177,344 bytes**, SHA-256
`c65823ab957460e9d0bf78d9db9c65b9e958daa982a6b64eee2a0713e09c18b3`.
The direct launcher renders NGCAVE on its first load without reload. Its saved
TIME 0:22 image was inspected; normal Quit unloads and closes ares. It includes
the WATERWAY correction and the verified **72.305 → 44.515-ms** worst-draw
improvement. Candidate 21 and earlier folders/saves remain preserved; 21 and 22
share a profile, while switching from 20 or earlier requires a new save. The
private guide clarifies that compatibility. The older root Finder shortcut is
unchanged. Physical controls/listening, GUI Pak interaction, broader fidelity,
local hitches, owner acceptance and full N5 remain open. See
[prewarm evidence](evidence/N5/room-light-prewarm/RESULT.md).

**Temple candidate 21 is available for owner playtesting.** Its direct launcher is
`build/n64/playtests/temple-polish-20261122-21/Launch Temple.command`.
Clean merged source `ffdd342` comes from [PR #88](https://github.com/chrissotraidis/montezumasreturn/pull/88).
All 619 packaged source hashes match that commit; all 196 core staged assets
match the verified lighting bundle. ROM: 5,177,344 bytes, SHA-256
`8a8f74ae76e444f60e39372d5e01d3fd7f250d96523f275957e0fb63317075cf`.
The direct launcher renders NGCAVE on its first ROM load without reload;
the saved TIME 0:34 image was inspected, and normal Quit unloads then closes ares.
Room lighting includes the WATERWAY darkest-color correction. The matching
AV benchmark completes at 30.292087 fps / 7,256,064 bytes, but its 72.305-ms
worst draw and broader fidelity remain open. Start a new save: earlier candidate
profiles are incompatible; candidate 20 and all earlier folders/saves are preserved.
The older root Finder shortcut is unchanged. Physical controls, listening, GUI
Pak save/load and owner acceptance remain unverified. Full N5 remains open.
Private audit: `cat-lava-20261122-1/owner21-package-audit-1.json`.

**Temple candidate 20 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-20/Launch Temple.command`.
Clean source `e6d2d73`, merged in [PR #85](https://github.com/chrissotraidis/montezumasreturn/pull/85).
All **587** package source hashes match that commit and merged code at delivery;
all **193** staged assets match candidate 19. ROM **5,046,272 bytes**, SHA-256
`12d8da4a7c788d2f97d5ee353a8d2cfaa595ad902bd31573feaf478f26e1eddd`.
The real root Finder shortcut renders NGCAVE at TIME 0:12 on its first load,
without reload. Its saved TIME 0:24 screenshot was inspected; normal Quit
unloads the ROM and exits ares. The early player hitch improves **33.480 →
27.463 ms**; full Temple remains 31.258281 fps. All 81 targeted transition
views match candidate 19. The measured footprint rises by 24,576 bytes and
mean player time is slightly worse. Candidate 19 and earlier saves remain
preserved; candidates 16–20 share the save format. Physical controls,
listening, GUI save/load, owner acceptance, broader fidelity/local hitches
and full N5 remain open. See [collision-grid evidence](evidence/N5/collision-grid-bounds/RESULT.md).

**Temple candidate 19 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-19/Launch Temple.command`.
Clean source `c472b20`, merged in [PR #83](https://github.com/chrissotraidis/montezumasreturn/pull/83).
All **585** package source hashes matched that commit and merged main at
delivery. ROM **5,046,272 bytes**, SHA-256
`9ef4eb07850236129ac9cd7bfc57b028e410e2d0e1636b235fdaed7ee1e2d66b`.
The root Finder shortcut renders NGCAVE at TIME 0:12 on its first ROM load,
without reload. Its saved TIME 0:31 screenshot was inspected; normal Quit
unloads the ROM and closes ares. The known 29-pixel TREASURE edge now retains
scene colors. Full Temple completes at 31.258280 fps; 21 other views have 105
reviewed small edge-pixel changes. Candidate 18 and its saves are preserved;
candidates 16–19 share the same save format. Physical controls, listening,
GUI save/load, owner acceptance, other native fidelity/local hitches and full
N5 remain open. See [history-rendering evidence](evidence/N5/temple-history-rendering/RESULT.md).

**Temple candidate 18 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-18/Launch Temple.command`.
Clean source `bddb7fa`, merged in [PR #80](https://github.com/chrissotraidis/montezumasreturn/pull/80).
All **585** package source hashes matched that commit and merged main at
delivery. ROM **5,046,272 bytes**, SHA-256
`434fe90360879ff09951fb4816722d8c0f46a7b1de7efd02266df02bc397ce6b`.
The root Finder shortcut renders NGCAVE at TIME 0:35 on its first ROM load,
without reload. Its saved TIME 0:51 screenshot was inspected; normal Quit
unloads the ROM and closes ares. The production boss window improves
**28.60 → 31.11 fps**, with all 775 route images unchanged. Candidate 17 and
its saves remain preserved; candidates 16–18 share the same save format.
Physical controls, listening, GUI save/load and owner acceptance remain open,
along with other local hitches, native fidelity and full N5. See
[boss-pacing evidence](evidence/N5/temple-boss-pacing/RESULT.md).

**Temple candidate 17 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261122-17/Launch Temple.command`.
Clean source `951ba0e`, merged in [PR #78](https://github.com/chrissotraidis/montezumasreturn/pull/78).
All **582** package source hashes match that commit, current source and merged
main. ROM **5,046,272 bytes**, SHA-256
`309547d0fadc2d8d40106c0935328363b7e3cad68092e8a168ce623de913279b`.
The Finder shortcut renders NGCAVE at TIME 0:17 on its first ROM load without
reload. The saved screenshot was inspected; normal Quit menus unload the ROM
and close ares. Physical controls, listening, GUI save/load and owner acceptance
remain unverified. Candidate 16 and its saves are preserved; the private guide
clarifies their shared save format. Worst Temple draw falls 42.608 → 30.919 ms,
with all 775 route images unchanged. The late boss-fight window remains about
28.6 fps, and native fidelity/background presentation/full N5 stay open. See
[model-prewarm evidence](evidence/N5/temple-model-prewarm/RESULT.md).

**Temple candidate 16 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261121-16/Launch Temple.command`.
Clean source `c6c934f`, merged in [PR #76](https://github.com/chrissotraidis/montezumasreturn/pull/76).
All **582** package source hashes match that commit, current source and merged
main. ROM **5,046,272 bytes**, SHA-256
`4e05ce5b3acacf51070198717fc5fcbd1d37fa089138232c312fe2cf3dc8d683`.
The Finder shortcut renders NGCAVE at TIME 0:13 on its first actual ROM load
after focusing the viewport, with no reload. Its saved screenshot was inspected;
normal Quit menus unload the ROM and close ares. Physical controls, listening,
GUI save/load and owner acceptance remain unverified. Candidate 15 and its
saves are preserved. FLEX improves 27.88 → 31.36 fps without changing effect
quality; 775 route images remain identical. The 42.608-ms draw hitch, known
TREASURE opening and full N5 completion remain open. See
[audio-pacing evidence](evidence/N5/temple-audio-pacing/RESULT.md).

The later [native floor control](evidence/N5/temple-native-coverage/RESULT.md)
finds the thin TREASURE source-edge opening in retail coverage too. Candidate
15 remains unchanged. Its retained-background presentation still differs;
other texture popping/overlap remains a separate issue to investigate.

**Temple candidate 15 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261121-15/Launch Temple.command`.
Clean source `21386ea`, merged in [PR #73](https://github.com/chrissotraidis/montezumasreturn/pull/73).
All **579** package source hashes match that commit, current source and merged
main. ROM **4,915,200 bytes**, SHA-256
`da3d9f3a8b950a2594b784ca2cf2d906aa02edde76d93a5ea8efc1f05593db68`.
The Finder launcher renders FUNNEL at TIME 0:08 on its first ROM load, then
NGCAVE. Its saved screenshot was inspected; normal Quit menus unload and close
ares. Automated Return/Right holds did not reach ares's polled game input;
physical controls, listening and owner acceptance remain unverified. Candidate
14 and its saves remain preserved. Worst production Temple draw improves
60.938 → 44.850 ms; the hitch and TREASURE's 29 exposed pixels remain. Full N5
stays open. See [evidence](evidence/N5/temple-floor-and-hitch/RESULT.md).

**Temple candidate 14 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261121-14/Launch Temple.command`.
Clean package source `35c9a25`; all **578** source hashes and the ROM match.
ROM **4,915,200 bytes**, SHA-256
`6602cbd16e01b030d923bf6da75841a4d26e2daa6d6ad82a0eaa4303bd03cb14`.
It includes the verified room precision fix. The Finder launcher renders NGCAVE
from its first ROM load, and normal Quit menus unload and close ares. The saved
launch screenshot was inspected. Candidate 13 and its saves remain preserved.
TREASURE, brief hitches, physical input/listening and owner completion remain
open. See [room-precision evidence](evidence/N5/room-precision/RESULT.md).

**Temple candidate 13 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261121-13/Launch Temple.command`.
Clean package source `2edba15`; all **578** source hashes and the ROM match.
ROM **4,915,200 bytes**, SHA-256
`fb9105bf81af1e290445f30bf56e3a942e3b60a88bbb3ecb5910d47aeaae1c27`.
The Finder launcher renders NGCAVE on first launch without reload. Normal ares
Quit menus unload the ROM and close the app. The guide covers held W/S, release,
remaining gaps/hitches and save compatibility. This verifies GUI launch/render/
shutdown; physical input/listening and owner completion remain open. Candidate
12 and older saves stay preserved. Full N5 stays open.

**Temple camera source passes its verification gates.** The opening fall,
glance release and drum bounce views preserve the observed automatic target.
All 102 tests, baseline/control/media/save gates, 26,529-state main and
21,922-state secret-loop ROM checks pass. Main AV: 31.258224 fps / 6,281,216 bytes,
with clean audio. All 529 main, 76 focused opening and 246 side images were
reviewed. Prior small gaps and a 61.177-ms draw hitch remain. See
[camera evidence](evidence/N5/temple-camera/RESULT.md).

### Earlier Temple evidence (preserved)

**Temple candidate 12 is ready for owner playtesting.** Open
`build/n64/playtests/temple-polish-20261121-12/Launch Temple.command`.
Clean package source `988ffa1`; all **578** source hashes and the ROM match.
ROM **4,915,200 bytes**, SHA-256
`031f452769c3e89f415de0627849c9754bd29c4e6e55637f94bdab5fcf5247a8`.
The Finder launcher renders NGCAVE on first launch without reload; ares' normal
Quit menus unload the ROM and close the app. The private guide explains held
W/S (C-Up/C-Down), release, controls and remaining issues. This proves GUI
launch/render/shutdown, not physical input/listening or owner completion.
Candidate 11 and older saves remain preserved. Full N5 stays open.

**Temple's final look/sky source passes the core runtime gates.** C-Up/C-Down
now change the view; hidden cloud faces and ENTER's dropped sky link are fixed.
Source `0727258` passes all 102 host tests, seven baselines, render/memory checks,
and early/steady gates at 30.543079 / 31.255313 fps. Full Temple matches 26,529
states, completes all 13,483 frames at 31.258290 fps / 6,277,120 bytes, and has
clean audio counters. Controls/media and 2,529 older earned-save states pass;
the Pak bytes stay unchanged. Four AV and two glance images were inspected.
All 514 main images were reviewed; only ENTER's 1,650 former clear pixels
change. Moving-bar/full side-loop match 17,688 / 21,922 states; all 233 / 246
images were reviewed with zero exposed background. Source snapshots match.
Candidate 12 is packaged and GUI-checked; candidate 11 and older saves remain
preserved. Initial automatic pitch, small gaps, a 61.158-ms draw hitch, physical
controls/listening and owner acceptance stay open. See
[look/sky evidence](evidence/N5/look-and-backfaces/RESULT.md).


**Consecutive Temple visual check passes:** 1,150 actual frames across five
bounded fall/rope/transition windows are pixel-identical under black and magenta
backgrounds, with zero exposed background pixels. Both runs match 21,922 states.
All normal frames were inspected in consecutive sheets. This adds bounded
coverage; unscripted views, native appearance, physical input/listening, hitches
and owner acceptance remain open. See [capture evidence](evidence/N5/temple-temporal/RESULT.md).


**Current side-loop state:** ordinary host and original-game inputs now complete
SECROT → SECTOUP → UPWEGO → AC → TOJAMES → JAMES → SECROT. The wrapping-path
ROM matches 21,922 states and captures the full return. That investigation also
finds static child pearls missing their parent's BODY_ROTATION. The correction
matches eleven native pearl positions within 0.00002 units, passes 101 host tests,
and removes an erroneous 750-point JAMES pickup. The corrected ROM matches all
21,922 states, has 246 normal-background captures and clean audio. The earlier
zero-magenta count cannot establish side-loop surface coverage because that
run cleared to black. Main
Temple's 26,529 host states remain identical. Interaction/visual acceptance is
incomplete. Grouping the pose/animation code reduces measured instruction-cache
misses; production early/steady now pass at **31.244054 / 31.259683 fps**, with
101 host tests passing. Full main ROM also passes: 26,529 exact states, all
13,483 frames complete at 31.258239 fps / 6,277,120 bytes, with clean audio.
Baseline/render/memory/control/Pak checks and all 502 pixel-identical views now
pass. The paced side loop also passes: 21,922 exact states, 11,179 completed
frames at 31.258962 fps / 4,343,808 bytes and clean audio. Reproducible input
fixtures are in scripts/fixtures/temple_side_loop{,_n64}.py. Candidate 11 is
packaged from clean c63cbcb: all 577 source hashes and the ROM hash match. Its
Finder launcher renders CANNY/NGCAVE on first launch without reload and quits
normally. Physical controls/listening and continuous camera acceptance stay open. See [evidence](evidence/N5/temple-side-loop/RESULT.md).


## Earlier candidate 11 — preserved

Open `build/n64/playtests/temple-polish-20261121-11/Launch Temple.command`.
The root workspace links to the private isolated-worktree package. Clean source
`c63cbcb513a1688c35ebe35f5475fcbb50bb361f`; all **577** package source hashes
match committed source. The **4,915,200-byte** ROM SHA-256 is
`00f72d0dfc0f7f71cd93a983e126eaade2e38caa79c29feadda129efb8877f02`.

The Finder launcher displays CANNY at HUD 0:04 and NGCAVE at 0:13 on its first
launch, without reload. The log records no live-input event during the automated
Up attempt; normal descent does not establish key response. Injected Return,
including a 200-ms hold, does not demonstrate pause. This remains separate
from the passing scripted-pad control checks and physical owner input.
Normal menu quit logs the ROM unload; CUA inventory confirms ares stopped.
No numeric process exit status or listening acceptance is claimed.

All source gates pass as summarized above. Short live windows range
30.51–31.35 fps, separate from completed-frame gates. Worst main draw remains
57.884 ms, so the averages do not establish hitch-free play. The guide includes
the newly traversed side loop. Candidate 10 and all older profiles/saves remain
intact. Temple owner acceptance and full N5 remain open.

## Candidate 10 — preserved handoff

Open `build/n64/playtests/temple-polish-20261120-10/Launch Temple.command`.
The root workspace links to the private isolated-worktree package. Clean source
`85efb4051d74875c3d4581b340f86b8d042e11bb`; all 574 package source hashes match
committed source. The 4,915,200-byte ROM SHA-256 is
`0262b97d8bf350447f15147cc094b47fa7fd2ce2a6ca3fd534452307862d4bda`.

The actual launcher was opened through Finder. CUA screenshots show filled
FUNNEL at HUD 0:06 and NGCAVE at 0:22 on its first launch, without reload.
Normal ares menu quit logs `Unloaded Montezumas-Return-Temple`; CUA inventory
and process inspection confirm ares stopped. This GUI launch does not supply
a numeric process exit status. Short live windows include 30.55 / 31.33 /
31.17 fps; these differ from controlled completed-frame measurements below.
Physical keyboard/controller behavior, listening and owner completion remain open.

All 101 host tests, seven baseline ROMs, rendering/memory/live/control/media
checks and the older earned-Pak continuation pass. Full AV preserves 26,529
exact states, completes all 13,483 frames at 31.258242 fps / 6,281,216 bytes,
and reports zero audio errors. All 502 full 320×240 views match candidate 9,
with zero exposed background. Early/steady gates pass at 30.496423 / 31.260353
fps. The older Pak reader preserves 2,529 exact states and unchanged media.
Worst cold draw remains 61.649 ms and FLEX's progress interval stays about
26.94 fps; smoothness in every room is unproven. See
[warm-cache evidence](evidence/N5/warm-payloads/RESULT.md).

Candidate 10 is a playtest candidate. Candidate 9 and all older profiles/saves
remain intact. Temple acceptance and full N5 remain open. Test the side-loop
and continuous camera/transition gaps listed below before campaign expansion.

## Candidate 9 — preserved handoff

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

## Candidate 8 — preserved handoff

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

The particle traversal slice passes final verification: 97 host tests, all
baseline/render/live/control gates, 26,529 exact states, an older earned Pak,
and 502 pixel-identical views. The final FLEX window improves 21.56 to 24.50
fps; full route 30.661359 fps, footprint 5,937,152 bytes. A 61.213-ms draw hitch
and owner acceptance remain open. Candidate 8 is built and GUI-checked; candidate 7
is preserved. See [evidence](evidence/N5/particle-span/RESULT.md).

Updated 20 November 2026. **Temple is the immediate milestone:** polish the
first level, test it directly, and refine later development loops from the
findings. Full-game N5 remains open. Do not restart the terminated broad T2 queues.

## Rendering slice verified; owner package next

The final normal replay has 26,529 matching states and 502 identical captured
poses with zero exposed background across the whole frame. All 94 host tests,
seven baseline ROMs, rendering/control/media checks and the older earned-Pak
fresh-process continuation pass. Final completed rate: **30.655668 fps**; RAM:
**5,941,248 / 8,388,608 bytes**. Local slowdowns remain: draw worst58.531ms and
a FLEX progress interval around21.56fps (submitted-frame snapshots).
Session55628 is terminal0. Candidate6 is preserved; candidate7 packaging is next.
See [evidence](evidence/N5/room-topology/RESULT.md). Owner playtesting remains open.

## Source-branch scope

Candidate 6 and the results below come from the original integration worktree.
This isolated branch starts at profiler commit `a2a7f53`, carries the same Temple
rendering/cache changes, and excludes the uncommitted later-level radial-force
conversion/physics slice. It does not claim to reproduce candidate 6's binary
hash. Passing independent branch checks are recorded in
[source-isolation evidence](evidence/N5/temple-source/RESULT.md). The owner
package remains in the original workspace and is preserved while checks run.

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
| Disappearing surfaces | Both reproduced defects corrected: [GPU precision](evidence/N5/render-precision/RESULT.md) and [pitch-aware culling](evidence/N5/pitch-cull/RESULT.md). Current three frame-226 control views have zero missing pixels / 59,200 scene pixels. Temporal fidelity remains open. |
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
The profiler correction remains separately isolated in draft PR #60.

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


## Candidate 7 handoff — 20 November 2026

Source `da570b0` is merged in PR #62 as `98d9e47`. The ignored package is
`build/n64/playtests/temple-polish-20261120-7/Launch Temple.command`, also
linked at that path in the original workspace. Its 4,915,200-byte ROM has
SHA-256 `c15225113fbe979bfb83c85b11c7af4b24ba1c491e87ad5eab4d5d9dcd74d101`.
The source manifest matches the verified code; the packaging worktree was clean.
Candidate 6 and its saves remain separate.

The actual ares GUI shows CANNY at 0:02 and NGCAVE at 0:11. Both private
launch processes exited normally; no emulator remains running. The second
launch logged 31.35, 28.50 and 30.33 fps live windows. These short interactive
windows are distinct from the controlled full AV measurement. The initial
black window cleared after shader initialization and focus; a separate empty
front-end window was closed. No interactive rendering failure was reproduced.
Physical controls and listening are not established by these UI observations.

The next loop is Temple-focused: owner playthrough and broader ordinary-input
exploration, local FLEX/transition performance, fixes, then the same temporal
capture, gameplay, save and AV regressions. Full-game acceptance remains open.

## Additional route coverage to close

The candidate-9 completion recording visits 24 of 34 room records. A separate
historical secret-gem proof (`residency-gem-final`, 15,873 states) also enters
SECROT; it does not cover the rest of that side loop. This historical run is
component evidence, not verification of the current candidate.

The current ordinary-controller side-loop fixtures now traverse **TOJAMES,
JAMES, AC, UPWEGO and SECTOUP**, independently in the original game and portable
engine. Candidate 11 carries the resulting wrapping-path and child-frame fixes.
The original-game run uses different timing/inputs; full native trajectory and
reward parity are not claimed. See [side-loop evidence](evidence/N5/temple-side-loop/RESULT.md).

BETTY/BOB/SUE have four-triangle giant textured planes and no room-object scripts;
DUSK1/SKYTILE3 and their positions suggest sky backdrops. PRELOAD is a disconnected
elevated box with 35 overlapping origin objects (two bodies and 33 point sounds),
suggesting resource staging. These are classified inferences, not ordinary
playable rooms established by missing main-route CSV rows.

Continuous short sequences around camera turns, rope movement and transitions
remain open; representative stills do not close black-popping acceptance.

### Changes to the next-level test loop from these findings

- Record the actual clear color before interpreting image color counts. A
  zero-magenta count in a black-background capture cannot establish coverage.
  Pair normal and diagnostic-clear captures at identical gameplay/camera states,
  and inspect consecutive frames around transitions alongside isolated poses.
- Inventory distinct mechanics in side rooms as well as the normal completion
  route. Connected room records alone do not prove traversability or acceptance.
- Observe moving paths across their authored endpoints in the original game.
  UPWEGO's unvisited bars exposed a clamping error that the completion route
  and prior host tests did not exercise. Check wrapping/reset motion and
  attached children, alongside ordinary stop-at-end paths.
- Compare the meaning of telemetry fields before asserting their values.
  Native horizontal ropes use locomotion mode 5; the portable trace currently
  reports 4 for any attached rope. Waiting for native mode 4 incorrectly failed
  a valid moving-bar grab. That was a reference-fixture error, not a physics fix.
- Preserve the distinction between controller traversal, copied-camera inspection,
  pixel preservation, native fidelity and continuous visual evidence. Use each
  result only for the requirement it actually exercises.

## Performance lesson from the side-loop slice

A small shared-body change can move other functions into conflicting N64
instruction-cache locations. Host state parity and fewer arithmetic calls do
not establish a speedup. Compare controlled executable variants, inspect cache
traffic with the pinned SDK's EMUX API, and verify the resulting source through
uninstrumented production gates. Instrumentation itself changes code placement;
keep its results separate. Pose-code grouping passes the local gates here; the
full source audit and paced side-loop component both pass. See [evidence](evidence/N5/temple-side-loop/RESULT.md).
