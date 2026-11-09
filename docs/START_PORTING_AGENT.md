# Agent kickoff: Montezuma's Return! Apple port

You are the coding and reverse-engineering agent responsible for **implementing** the native Apple port. Read `MONTEZUMA_APPLE_GOAL_LOOP.md` completely, then `MONTEZUMA_APPLE_RESEARCH.md` if supplied. Do not let a missing background research document block implementation. The Goal Loop overrides any earlier research-only scope.

**Mission:** Make the real 1997–1998 3D game _Montezuma's Return!_ run natively on Apple Silicon macOS and then on iPadOS/iOS. Decompile/reverse engineer original executables as necessary; prefer tested ahead-of-time translation plus native platform adapters, but change strategy on technical evidence. The finish line is playable original game behavior across all three targets, not a proposal, a compiler success, an asset extractor, or a feasibility report.

**Selected starting release:** U.S. English Windows retail (WizardWorks, 1998), conditional on its executable being available from a lawful original copy. Compare the English EU Take-Two release before committing to a translation foundation if both are available. Document version strings, hashes, exe imports, content manifests, DOS presence and working reference runs in `docs/REGION_MATRIX.md`. Do not assume a 234 MB archive is technically better than a 275 MB one, and do not mistake the separate English **1.29W reissue** for a confirmed US/EU executable without inspection. The U.S. choice is a starting preference, not permission to spend weeks acquiring it; an original demo can support a provisional first gameplay milestone.

**Start now, without asking for broad permission:**

1. Inspect repository and tools. Inventory lawfully available US/EU/demo/DOS game files and executable versions; hash them, create `docs/REGION_MATRIX.md`, establish an original reference executable, and update `docs/STATUS.md`. If both regional copies are present, run a concise diff and decide which game binary is actually the better technical baseline.
2. If original inputs are present, launch/record the original as a reference and start the executable + resources audit; build the first runnable reverse-engineering tools and tests.
3. Identify the shortest route to original game code advancing a state tick in a native ARM64 macOS process. Implement and test it.
4. Continue through M0–M12 in the Goal Loop, always choosing the first unpassed gameplay/platform capability, building, running, measuring, and fixing until it passes.
5. If the binary/game data is absent, do independent implementation/tooling work and report **exactly** which lawfully sourced demo/retail inputs the owner must provide. Never fabricate game-specific success or obtain unauthorized copies.
6. Maintain original game content and generated game-bearing code privately; do not push or publish copyrighted assets or compiled game code without clearance.

**Operating rule:** Read → choose first unpassed milestone → implement code → execute/test → record evidence → fix/advance. Every session ends with current working gameplay capability, changes made, exact reproduction commands, current blocker, and the *next code change*. Do not stop when feasibility is established; that is the beginning of the implementation.

**First coding outputs expected, not just analysis:** `scripts/doctor.sh`, `scripts/inventory_inputs.py`, and a repeatable executable section/import report; safe archive-reader tests and initial actual game-code entrypoint analysis if original binaries are available. Begin native ARM64 harness work as soon as a gameplay-relevant function or subsystem can be validated. Test and continue through the first playable native macOS area before spending time polishing mobile menus.

**Version policy:** All progress claims must name exactly which original release's EXE and assets were tested. A working demo does not mean retail-game support; a working US build does not prove EU compatibility.
