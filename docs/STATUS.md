# Current status

**M7 passed: the U.S. V1.29W campaign finished on native macOS ARM64.**

The U.S. V1.29W port runs the original engine with no runtime translator.
It checks the supplied ISO, plays the two opening movies, renders the
original menus and Temple gameplay, and supports original input and audio.
A real-time controls run verified turning, movement, jumping, restart to the
Temple spawn, and guest shutdown. All nine main levels and nine bonus levels
render in independent startup probes. All six retail recordings run through
their recorded ticks; all 39 Smacker clips decode. A clean checkout rebuilt
the native app from the pinned disc.

- Launch: `scripts/run_native.py`. Build: `scripts/build_native.sh --regenerate`.
- Controls regression: `scripts/verify_temple.py build/native/temple-check`.
- Evidence: [Temple controls](evidence/M6/native-temple/RESULT.md) and
  [live timing](evidence/M6/live-timing/RESULT.md). The
  [earned campaign chain](evidence/M7/campaign-chain/RESULT.md) includes
  all nine original finishes, exact save handoffs through the original
  map, and all 1,530 frames of the original finale. The nine runs contain
  313,548 original gameplay ticks through their finish triggers.
- The next platform phase can reuse the [ahead-of-time core](PORT_ARCHITECTURE.md).
