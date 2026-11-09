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
  beat Gog, reached the original exit, and saved the earned checkpoint
  and first unlock. A fresh native process reopened that save, started
  Cat Caves from the original map, and opened all three locks. One of
  nine stages has a verified earned finish so far.
- Input-only runs through the normal level layouts have
  [reached the Cat Caves balloon](evidence/M7/live-cat-caves/RESULT.md),
  [passed Francis and reached the Lair balance weight](evidence/M7/live-lair-route/RESULT.md),
  [reached the Dragonfly Dungeon town square](evidence/M7/live-dragonfly-route/RESULT.md),
  [collected the Monkey Madness double-arrow](evidence/M7/live-monkey-route/RESULT.md),
  and [opened all three Aztec Circus gong gates and defeated Glen](evidence/M7/live-aztec-circus/RESULT.md).
  The stock alternate boss layouts separately verified the Jaguar,
  Lavalord, and King George fights through their original exits.
- Next: complete Cat Caves from the earned profile, then continue through
  the rest of the retail campaign. Direct level starts, recordings, and
  isolated completion-handler tests do not establish a complete campaign.
  No external blocker.
