# Playable N64 demo goal loop

Owner: Chris Sotraidis. Requested 23 November 2026.
Start: **2026-11-23 10:58:50 UTC** (04:58:50 America/Chicago).
Delivery deadline: **2026-11-23 16:58:50 UTC** (10:58:50 America/Chicago).
Keep this deadline across retries, restarts and context compaction.

## Frontend follow-up

The owner rejected the development menu after the first package. Continue with
[the finish plan](N64_DEMO_FINISH_PLAN.md): retail artwork, controller navigation,
controls, safe confirmations, a matching HUD and complete emulator flow checks.
The original fixed deadline has passed; do not reset it or call packaging alone
completion. Physical Enter/Pause is now owner-confirmed.

## Current UI review loop (28 November)

Start each pass from the current playable Temple cartridge in [the handoff](REVIEW_HANDOFF.md). Pick one observed issue from an ordinary gameplay or menu capture. Compare its hierarchy, legibility or controls with a documented N64 game and the Montezuma native reference. Record the expected player-visible change before editing. Check it at 320×240 on the cartridge, including the transition back to play or the expiry of a HUD notice. Keep the before/after images in ignored storage.

For a retained change, rerun the affected input sequence, the frontend captures and Pak restore checks. For an in-play HUD change, rerun the full Temple route with timing, memory and audio checks. Cold-boot the production ROM separately and update the handoff so the owner receives the version just tested. Physical stick, analog display and Pak power-cycle impressions belong in the hardware record when available. Continue independent [campaign work](N64_N5_COVERAGE.md) between hardware reviews.

The November 28 tablet pass exercised title selection, Pause, both results, controller help, and returning from a submenu. For the next review, start with the exact playable ROM linked in the handoff. Check whether a player can identify health after a hit, see the treasure count after consecutive pickups, find the controller help, and return to the same action. Compare moving-scene and paused captures at 320×240. Record which task was difficult and in which room. Use that observation for the next change. The existing N64 and native Temple controller routes provide repeatable events while physical viewing-distance and stick impressions are pending. [Tablet and navigation evidence](evidence/N64_DEMO/temple-interface/RESULT.md)

The pause-confirmation pass retained the frozen cave on Load, Restart and Return to Title. Review the six changed frames alongside the unchanged Pause and resumed scene. The next ordinary-input pass should check how players recognize a successful or failed Controller Pak operation from Pause, including how long the response remains visible. [Pause confirmation evidence](evidence/N64_DEMO/temple-interface/RESULT.md#in-game-pause-confirmations)

The Pak feedback pass restored the button prompts after both failed and successful operations. The next results pass asks whether a player can explain the final score and start another game. Use the native saved score as the scoring reference. Drive Start, the full fixed-clock Temple route, and Play Again through the production input loop. Inspect the framebuffer captured at the earned exit. Use the same 320×240 frontend fixtures to check that the menu and save flows still work. [Earned-score evidence](evidence/N64_DEMO/temple-interface/RESULT.md#earned-temple-score)

After the earned-score pass, inspect the edge of the 320×240 finish capture.
The title-screen logo and publisher credits reappear behind the results
tablet the instant Max exits the level. Test keeping the final game frame
behind completion and game over, as Pause already does. Verify both
end screens, return to title, Play Again, and the original gameplay
frame after a regular pause. Compare the panels and their surroundings
separately before promoting a new cartridge.

For local playtest work, run one emulator at a time across worktrees. The
ares command-line runner takes a nonblocking per-user lock until cleanup.
Avoid repeated macOS Open New Instance launches. Gopher64 has both a GUI
launcher and a game process. Quit the owned launcher and check both processes
have exited at the end of the session. The gameplay HUD is the current design
priority. Evaluate lives and score during movement, recent health loss,
pickup totals, breathing and checkpoint feedback at cartridge resolution.

## Original demo objective

Deliver a simple, usable Temple N64 demo Chris can play in a compatible N64
emulator within six hours. Keep the working original-game macOS port and the
N64 port/build option together in this repository. Document the distinction
between the existing native macOS path and the portable N64 implementation.

This user-requested demo milestone supersedes full-game N5 completion as the
current goal. The remaining campaign, alternate levels, bonuses and assembled
full-game requirements stay in the N5 backlog; they do not block this demo.

## Deliverables and acceptance

1. A clearly named **interactive** Temple `.z64` in an ignored demo directory,
   with ROM SHA-256 and source provenance. It must accept ordinary controller
   input, rather than automatically replaying a test recording.
2. A launcher/profile for the verified emulator and a short controls guide.
   Fresh launch must work. Verify movement, view, jump, combat, pause, restart,
   death/recovery and the Temple exit. Exercise normal save/load if exposed;
   document its actual status without expanding into full Pak fault testing.
3. Direct visual QA of the actual demo: opening/NGCAVE, doorways and corners,
   combat, WATERWAY, DRUM, PLACE and TREASURE. Capture real screenshots and
   compare reported corruption with native references where needed. Record
   reproduced defects and fixes. Severe corruption that prevents navigation
   is a blocker; minor remaining differences must be plainly listed.
4. A reproducible source build command and documentation for users with the
   supported retail inputs. Test a fresh isolated output through that command;
   it must not depend on the developer's previously staged test files.
5. Repository entry points for both the working macOS port and N64 demo, with
   accurate scope and prerequisites. Preserve the existing macOS build path.
6. Final delivery: exact local ROM/launcher/build-guide links, tested emulator,
   source/ROM hashes, tests actually run, known limitations and hard remaining
   work. Completion requires inspecting these artifacts, not merely creating
   a folder or passing a synthetic test.

## Work order and time limits

- **First 30 minutes:** establish the demo source, stage an isolated interactive
  build and verify first launch. Finish the already-running regression without
  restarting it unnecessarily. If an optional optimization fails, preserve its
  evidence and use the established working base for the demo.
- **By two hours:** walk/capture the actual first level, reproduce the reported
  texture popping/overlap where present, and fix the highest-impact defects.
  Test the real controls and the route, rather than collecting more averages.
- **By four hours:** freeze demo behavior and finish remaining demo blockers.
  Defer optional optimizations, new levels, new backends and visual redesign.
- **By five hours:** verify completion and relaunch on the final build; finish
  the reproducible build script and the native/N64 repository overview.
- **Final hour:** perform the fresh-output build, inspect the packaged result,
  update docs and deliver. Finish earlier if all acceptance checks pass.

Use bounded experiments. An ordinary fix gets one targeted reproduction and
verification before broader tests. Two attempts without useful evidence require
changing the diagnostic method. Do not spend the deadline on generic lighting
microbenchmarks, full-game feature work or repeated unchanged regressions.

## Scope and constraints

A usable demo on the verified compatible emulator is required. Locked 30 fps
everywhere, perfect native pixels, physical N64 hardware, universal emulator
support, full campaign/ending, all bonuses, mobile changes and public binary
releases are outside this deadline. Record observed frame stalls honestly.

Use the isolated worktree while preserving the original root's unrelated dirty
files. Keep the supplied disc and audited extraction immutable. Use private
writable play/profile directories. Keep screenshots, disc data, ROMs and
generated original-derived output ignored; repository code/build tooling must
support rebuilding from the user's inputs. Avoid exposing machine-specific
paths in the public build instructions.

The current prepared-point-light candidate has 178 passing host tests and
verified full Temple/Cat behavior and captures. Spikes regression has also completed successfully.
Keep that candidate frozen while its run finishes; do not turn it into another
open-ended performance project. Candidate 23 remains the existing interactive
fallback until a new demo has been built and booted.

## Repeat this loop until delivered

1. Read this file, current status and the latest private checkpoint. Check the
   clock against the fixed deadline and inspect actual build/process state.
2. Select the next missing demo acceptance item. Prefer a visible defect or
   missing user deliverable over an optional measurement.
3. Make the smallest complete change, build the relevant interactive artifact,
   inspect its real output and exercise its controls. Preserve failed evidence.
4. Update the defect list, build provenance and exact next action. Use actual
   process handles when waiting; a polling timeout does not mean termination.
5. Once acceptance is satisfied, stop adding features and deliver immediately.
   Audit the actual artifact before marking the goal complete. If a blocker
   survives the deadline, deliver the latest usable build and name the exact
   blocker; never reset the clock or claim an unverified completion.
