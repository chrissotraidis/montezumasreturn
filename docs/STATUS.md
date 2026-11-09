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
  [live timing](evidence/M6/live-timing/RESULT.md). The
  [earned campaign chain](evidence/M7/campaign-chain/RESULT.md) has three
  verified finishes: Temple, Cat Caves, and the Lair. Fresh processes
  reopened each unedited save through the original map. The Lair's
  save unlocked Dragonfly Dungeon. The earned Dragonfly run installed
  both discs, earned both keys, and defeated all four branch guards.
  It reached CIRCA on the east return. The original fan route and
  descent into the arena also work in an isolated room test.
- Standalone runs from the normal retail starts finished
  [Aztec Circus](evidence/M7/live-aztec-circus/RESULT.md) and
  [Spikes 'n' Skulls](evidence/M7/live-spikes-route/RESULT.md).
  Other runs collected the first tooth and all three spearheads in
  [Monkey Madness](evidence/M7/live-monkey-route/RESULT.md), opened the
  flower route in [Rat Race](evidence/M7/live-rat-race/RESULT.md), and
  collected both cubes in [Halls of Montezuma](evidence/M7/live-halls/RESULT.md).
  The original final boss was defeated twice in the alternate arena;
  the normal Halls route is under test.
- Next: complete Dragonfly Dungeon from the earned profile, then continue through
  the rest of the retail campaign. Direct level starts, recordings, and
  isolated completion-handler tests do not establish a complete campaign.
  No external blocker.
