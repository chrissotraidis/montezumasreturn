# Temple demo frontend

The earlier demo opened directly into gameplay with a development pause overlay.
The interactive ROM now starts at a retail-art title screen, with controller
navigation, a matching stone HUD, controls pages, safe confirmations and Pak
feedback. The original macOS build and the shared Temple gameplay are preserved.

## Behavior

- Start/A opens the title menu; Start Temple resets the session and starts play.
- Stick/D-pad selection has delayed repeat and requires neutral input after a
  screen change. Menu-confirm buttons are suppressed until released on return
  to gameplay, avoiding an accidental jump or kick.
- Pause offers Resume, Save Game, Load Game, Controls, Restart and Title Screen.
  B backs out and Start resumes. Destructive operations default to Go Back.
- Title and menu time do not advance the game clock. Loading restores the exact
  saved clock and position. Controller and default-keyboard help have separate
  pages. Completion/game-over offer replay and title choices.
- The last gameplay framebuffer is retained separately before menus reuse the
  display buffers, preventing menu artwork or a new black clear from replacing
  uncovered scene pixels on resume. A new session clears its scene history.
- Retail TITLEB.BMP and BACKTILE.BMP are converted locally. Lato (SIL OFL 1.1)
  and Abaddon (CC0) come from the pinned libdragon font gallery. The live HUD
  keeps its cached text layouts; the legacy probe remains unchanged in style.

## Verification

Private evidence: `build/n64/diagnostics/menu-polish-20261123-1/`.

- All 179 host tests pass, including navigation, safe cancellation/confirmation,
  repeat bounds, controls pages and failed/successful load behavior.
- Actual N64 emulator frontend probe passes all ten screens, one real Pak save
  and two exact restores, including loading from the title after a restart.
  Menu clock freezing is asserted. The run completes after 344 rendered frames.
- Audio counters pass with zero underruns, clipping and cache mismatches.
- The legacy HUD comparison passes 72 render cases with zero different pixels.
- Native-resolution title, menu, controls, confirmations, save feedback,
  completion/game-over fixtures and returned gameplay were visually inspected.
  The end-screen images are explicitly synthetic fixtures, not a new campaign
  completion claim. The earlier full Temple gameplay proof remains separate.
- The owner confirmed physical Enter opens Pause on the earlier package.
  Other physical controls and a full manual playthrough are not claimed from
  these synthetic pad tests. Desktop key injection has not reached ares's
  polled keyboard reliably.

The original six-hour deadline was not reset and has passed. The final package's
Verification.md and manifest record the delivered ROM/source and fresh launch.
Remaining limits are the broader native rendering differences, brief gameplay
stalls, additional emulators/hardware, and the uncompleted N64 campaign.
