# Current status

**M6 passed: the original Temple is playable in a native macOS ARM64 app.
M7 in progress: full campaign validation.**

The U.S. V1.29W port runs the original engine with no runtime translator.
It checks the supplied ISO, plays the two opening movies, renders the
original menus and Temple gameplay, and supports original input and audio.
A scripted run verified turning, movement, jumping, restart to the Temple
spawn, and guest shutdown. All nine main levels and nine bonus levels
render in independent startup probes.

- Launch: `scripts/run_native.py`. Build: `scripts/build_native.sh --regenerate`.
- Controls regression: `scripts/verify_temple.py build/native/temple-check`.
- Latest controls evidence: `build/native/temple-control-verification-v3/`.
- Next: run all shipped recordings on the latest callback map, exercise
  completion and saved campaign unlocks, and verify a start-to-finish run.
  Full campaign completion remains unproved. No external blocker.
