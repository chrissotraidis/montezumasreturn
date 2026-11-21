# Consecutive Temple transition captures

Updated 21 November 2026. Source `cb35015` (merged PR #68), with no production
engine/tool changes. Candidate 11 remains the owner playtest build. Full N5 and
Temple acceptance remain open.

## Scope and method

The earlier side-loop report counted zero magenta pixels in ordinary black-clear
images. That count does not prove coverage. Its state parity, normal screenshots
and visual inspection remain valid. The independent 502-view main-route test
actually uses magenta and is unaffected by this correction.

Private `build/n64/diagnostics/temple-temporal-20261121-1` replays the same
ordinary-input 21,921 steps as the passing side-loop component. It captures every
actual gameplay draw in five bounded windows, with the simulated player's real
camera. No copied inspection camera or state/outcome injection is used.

| Input indexes | Coverage | Consecutive captured frames |
| --- | --- | ---: |
| 1–800 | CANNY fall, FUNNEL, NGCAVE entry and looking down | 401 |
| 17,920–18,480 | Moving-bar dismount, ledge jump and UPWEGO → AC | 281 |
| 19,380–19,740 | AC rail travel/release and platform landing | 181 |
| 20,450–20,750 | TOJAMES → JAMES, turn and downward view | 151 |
| 21,650–21,921 | JAMES exit-lip jump and SECROT return | 136 |

Only the private capture driver and test-harness capture/terminal assertions
differ from production. Paired suffix `...-2` changes only the clear color from
black to magenta. Frozen manifests and `private-source-verification.json` retain
those comparisons. Both actual ROMs terminate successfully; their SHA-256
hashes differ, and both private engine snapshots remain unchanged.

## Normal-background result

The first run terminates successfully at SECROT with 8,200 points, three lives
and no deaths. All **21,922 host/ROM states match exactly**; all 577 production
source hashes match. All **1,150 captures** have consecutive render-frame indexes
inside their respective windows.

All frames were inspected in seven opening contact sheets and fifteen side-loop
sheets. Selected full-size frames include 9,276/9,277, 9,960/9,961, 10,469/10,470
and 11,118. No new large black patch or missing room surface was identified in
these windows. Close walls, pillars and the foreground rope occlude the view
continuously. Small black-pixel-count changes select inspection candidates;
they do not establish surface coverage or native texture fidelity.

Five private `clip-N/sequence.mp4` files preserve gameplay stage-time deltas,
excluding export stalls. ffprobe verifies that every captured frame survives
encoding, plus the intentional final held frame. The contact sheets were
inspected; watched video playback is not claimed.

The serial framebuffer exports interrupt real-time presentation/audio. These
runs do not replace production timing or listening evidence. The separate full
Temple and side-loop completed-frame/memory/audio gates remain passing.

## Paired-background result

**Pass:** all **1,150 frame pairs** have identical frame/tick/stage/room/yaw/pitch
metadata and **zero changed RGB pixels**. The magenta-background images contain
**zero exposed magenta pixels**. This establishes coverage in these selected
consecutive windows, including the side-room transitions, rather than inferring
coverage from a color absent from a normal-black image.

The second run independently matches all **21,922 host/ROM states**, returns
alive with three lives and 8,200 points, and completes all 11,179 diagnostic
draws. Both execution sessions terminate with status 0; their owned emulator
processes are stopped. The final comparison and source/ROM verification are
retained in suffix 2's `comparison.json` and `final-verification.json`.

The remaining AC score difference is four native versus five portable rotating
pearl pickups, at different arrival times and positions. `ac-reward-observations.json`
retains the source CSV rows; that observation does not establish its cause or
classify it as a defect.

## Reproduce and inspect

The private folders retain `run.sh`, frozen `engine/`, `fs/`, ROM, source
manifest, host trace, ares log/PNGs, decoded ROM trace and parity report.
Suffix 1's `review.py` verifies source hashes, frame continuity and video frame
preservation; its `review.json` records inspected sheets/full-size frames.
Suffix 2's `compare.py` checks identical capture metadata and both host/ROM
traces, then compares every RGB pixel under the two clear colors. Use fresh
labels for reruns and serialize emulators. Game data and captures stay ignored.

Unscripted camera/transition cases, full native appearance and interaction
fidelity, physical input/listening, local hitches and owner acceptance remain
open. These bounded windows do not establish a universally polished level.
