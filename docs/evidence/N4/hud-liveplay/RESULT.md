# N4 subset: HUD, controller loop and restart

Implementation: `faf2bb7ac6f93212fc8b053e6a1fc105fa14508a`.
Environment: MacBook Air M2, macOS 27.2.1, ares 148; pinned libdragon
`39d0d6096` and Tiny3D `49c2537`. Source disc and hash are in
[INPUTS](../../../INPUTS.md). No game-bearing captures or builds are committed.

## What changed

`n4_play` runs the Temple engine from controller port 1. The same pad mapping
feeds movement, turning, jumping, combat and C-button actions. A 16 ms
emulated-clock deadline runs logic; every other tick draws a frame. A long
debug capture stall does not cause a burst of catch-up physics.

The HUD shows actual score, hats, stage time, health, treasure, room and boss
checkpoint state. Pause, completion and game-over cards explain the relevant
controller choices. The layout and libdragon CC0 font are N64 adaptations,
not the original PC HUD artwork. See [the controls](../../../INPUTS.md#n64-temple-controls).

`session_restart` restores the original spawn and hats; health, score,
treasure, actors, triggers and pending actions, moving-body paths, animation
clocks and stage time reset using existing allocations. This differs from
regeneration after hat loss, which preserves score, inventory and enemies'
damage.

## Evidence already collected

`build/n64/campaign/hud-first/` is the initial HUD integration run:
25,785 host/ROM state rows match exactly, with native room, score, life and
kill order and a 12,700-point finish. Heap use is 3,120,360 bytes; logic
averages 6,137 µs (worst 17,988), drawing averages 9,827 µs (worst 28,181).
The full completion HUD is visible in `ares/frame-12900.png`, with two hats,
eight treasures and the boss checkpoint indicator. Frame 2,067 shows the
700-point, partially depleted health state in FLEX. Both were visually
inspected. This run preceded the final input/restart refinements.

On the final implementation:

```sh
python3 scripts/n64/run_ares.py build/n64/rom/n4_controls.z64 \
  build/n64/campaign/hud-controls-final --timeout 150
```

This **synthetic controller-sample probe** passes analog turning/movement,
pause, resume and restart through the live loop. Paused position and stage
time remain exactly unchanged for 150 ticks. After the B restart, score and
treasure are zero, hats are three, checkpoint is clear and stage time is
zero; normal logic resumes on the next tick. The run ends at tick 800,
12,800,015 µs on the emulated clock. Five-second windows report 31.55 fps
(including extra pause/restart draws). The audio-disabled emulator takes
8.68 wall seconds; this is emulated timing, not a wall-clock synchronization
claim. The first, pause, resume and restarted HUD frames are in that private
directory; pause and restart frames were visually inspected.

The unmodified live ROM also boots, falls through CANNY into FUNNEL and
reports sustained windows around 31.1–31.4 fps on the emulated clock in
`build/n64/campaign/hud-live-experiment/`. Two UI key-assignment attempts
did not reach ares's polled keyboard state. The [ares 148 driver](https://github.com/ares-emulator/ares/blob/v148/ruby/input/keyboard/quartz.cpp)
polls `CGEventSourceKeyState`. This is an automation limitation, not a
physical-controller pass. The automated sample probe supplies pad states
before the normal mapping and does not claim physical input evidence.

## Restart and regression proof

```sh
bash scripts/n64/temple.sh hud-restart-final n4_restart
bash scripts/n64/check.sh hud-liveplay
python3 -m unittest discover -s tests
```

All pass. The restart probe first replays 24,000 gameplay ticks to PLACE:
6,700 points, seven treasures and the boss checkpoint. It resets using the
same function as the live B menu action, checks fresh inventory, hats,
checkpoint, clock and every actor's full health, then replays the complete
Temple controller recording from the beginning. All 25,785 state rows after
reset match the host exactly (maximum position error zero at six decimals).
All 28 native room transitions, 14 score changes, four kills, one hat loss
and completion match in order. The native regeneration checks pass again,
including Gog's preserved damage. It finishes in SEEYA with 12,700 points,
two hats and one death. ares exits after 377.84 wall seconds.

Private outputs are in `build/n64/campaign/hud-restart-final/`:
`parity.json`, `rom-order.json`, `regeneration.json`, full logs and captures.
Frames 11,999 (earned state before reset), 12,000 (fresh CANNY start) and
24,900 (completion) were visually inspected. The completion card, health,
clock, score, treasure and hat counts are visible. Heap use is 3,120,368
bytes; logic averages 6,199 µs (worst 18,428); drawing averages 9,827 µs
(worst 29,803). These are CPU-side measurements; RSP/RDP timing and heap
high-water profiling remain separate work.

The baseline verifies all seven ROMs and repeatable conversion of seven
binary bundles. N3 remains 5/5 routes and 63/125 host segments. The shorter
`n4_walk` diagnostic reports a 35.506 ms worst frame, above 33.3 ms; it is
an informational diagnostic, not the complete campaign's frame report.
Record and review this outlier in the final performance audit. All eleven
Python/host fixture tests pass.

SHA-256 (all binaries remain private):

| Input/output | SHA-256 |
| --- | --- |
| Final controller recording | `463c6ff88f22acfe65ac4cb47e385c6e75d21f8de40302ad6302e021c8907947` |
| `n4_restart.z64` | `eb0aa5393885c06ffd0ea9b9c2e86e3c77dd5d89c4da3b683ac9db0ab8f1643a` |
| `n4_play.z64` | `b765416e37202a100ae6dfd1db7e961ed30a8399b2526c273a3cb56959961a51` |
| `n4_controls.z64` | `00e61ec7ba42bd105d5975d09e351bd6232d853972f96dcdc1fa98b6ee4d5267` |

The full converted-bundle hash list is `hashes.txt` in the private run.

## Remaining differences and N4 work

The converter finds 83 `IS_TREASURE` objects; the native trace reports 84
total. Both completion routes collect eight. The HUD currently reports the
converted total; resolve or explain the native total in the final audit.
Exact AI clip/rate selection, sound/music and capture, Controller Pak saves,
RSP/RDP and heap high-water profiling, secondary-emulator checks and the
completion audit remain. N4 is partial.
