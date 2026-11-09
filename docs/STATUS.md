# Current status

**M6 passed: the original Temple is playable in a native macOS ARM64 app.
M7 in progress: full campaign validation.**

The U.S. V1.29W port runs the original engine with no runtime translator.
It checks the supplied ISO, plays the two opening movies, renders the
original menus and Temple gameplay, and supports original input and audio.
A scripted run verified turning, movement, jumping, restart to the Temple
spawn, guest shutdown, and live game time tracking wall time. All nine main
levels and nine bonus levels render in independent startup probes. All six
retail recordings run through their recorded ticks; all 39 Smacker clips
decode. A clean checkout rebuilt the native app from the pinned disc.

- Launch: `scripts/run_native.py`. Build: `scripts/build_native.sh --regenerate`.
- Controls regression: `scripts/verify_temple.py build/native/temple-check`.
- Evidence: [Temple controls](evidence/M6/native-temple/RESULT.md) and
  [live timing](evidence/M6/live-timing/RESULT.md). A
  [normal Temple campaign run](evidence/M7/live-temple-route/RESULT.md)
  cleared the entrance puzzle, bird fight and moving bridge, then
  verified death and respawn in the lower cavern. A repeatable native
  input test continued through Waterway, the timed gates, and the high
  bridge. In the Exit chamber it climbed and dismounted from the
  original rope, and raised the west switch's bridge segment via
  the three drums. The stock alternate boss start separately reached
  its exit.
- Next: play the normal campaign through its level objectives and earned
  unlocks. Direct level starts, recordings, and isolated completion-handler
  tests do not establish a complete campaign. No external blocker.
