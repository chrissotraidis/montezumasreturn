# Montezuma's Return! — Autonomous Native Apple Port Goal Loop

Owner: Chris Sotraidis  
Updated: 9 November 2026 — revised regional baseline  
Status: **EXECUTION SPECIFICATION — implementation not yet started**  
Companion: `MONTEZUMA_APPLE_RESEARCH.md` (optional background, not a stopping condition)

## 0. YOUR JOB — READ THIS FIRST

**Make the original 1997–1998 first-person 3D game _Montezuma's Return!_ run natively on modern Apple Silicon macOS, then iPadOS and iOS.** Reverse-engineer, decompile where useful, translate/recompile executable code, or reimplement the necessary engine systems, whichever route is supported by the evidence. Preserve the original levels, rules, movement, physics, interactions, graphics, sounds, and progression.

**You are an IMPLEMENTATION AGENT, not a feasibility-report agent.** The research phase is merely the beginning. Do not finish the task by generating an architecture overview, listing risks, compiling an unrelated skeleton, extracting textures, or declaring that a port is probably achievable. Keep writing, compiling, executing, testing, debugging, and improving real code until the completion conditions below are met, or an actual blocking dependency prevents further authorized work.

**Deliverables, in order:**

1. A reproducible original-game reference run and a versioned, lawful input set (start with an original demo if the full game is unavailable).
2. An executable/code/data audit that results in **working reverse-engineering or translation tools**, not just a document.
3. A working **native Apple Silicon macOS build** that enters authentic gameplay, then supports all content in the chosen game version.
4. A working **native iPadOS build on a real iPad**, reusing the same game core.
5. A working **native iOS build on a real iPhone**, with appropriate touch and controller interfaces.
6. Reproducible build/import workflows, regression tests, accurate documentation, and a separate distribution/rights review.

The target is the **actual game**, not a lookalike recreation. A faithful reimplementation of original behavior using the player's own game data can be acceptable if original-code recompilation is technically unsuitable. A generic 3D sample or fresh platformer is not an acceptable substitute.

**Do not stop after M3 or after any fixed number of research experiments.** Each gate below is an implementation milestone, not a permission boundary. Re-plan based on evidence and continue execution unless there is a genuine blocker, rights problem, explicit owner restriction, or a scope decision that genuinely requires owner approval. A recommendation to pursue a different technical route is not by itself a reason to stop: test the next bounded route.

## Regional-release decision — selected primary target

**Default primary build: the English-language U.S. Windows retail edition (WizardWorks, 1998).** This is an initial project choice, **not a measured claim that its executable is technically best**. Once both binaries can be legally inspected, prefer the most complete, stable and analyzable original build. Record the decision and hashes in `docs/REGION_MATRIX.md` and `docs/DECISIONS.md` before any change to the primary target.

**Reference/fallback:** the English-language European Windows edition (Take-Two, 1998). The separate German release (Software 2000, 1997, *Max Montezuma: Der Fluch der Azteken*) is a historical reference, not the default. Avoid confusing the 1998 PC first-person game with the 2D Game Boy/Game Boy Color releases or the modern 2D *Montezuma's Revenge*.

**Known public evidence (not binary verification):** MobyGames lists separate U.S. and European Windows releases; My Abandonware labels English U.S. and EU archived disc images approximately 234 MB and 275 MB respectively. These archive sizes are **not evidence** of extra levels, superior code, a later version, or even exactly comparable disc-master contents. PCGamingWiki notes that some editions lack a DOS version and that features vary across game versions (for example, controller support beginning with 1.20 and menu mouse input from 1.26). Old-Games.RU describes a distinct English Windows reissue as version **1.29W**; do not assume without verification that this is the U.S. or EU original retail build, or that its game logic is better.

**Version-selection task, incorporated into M0/M1:**

1. Inventory any lawfully acquired U.S., English European, and optionally DOS/demo/reissue copies. Keep each disc image and installed game tree untouched and separately labeled; compute SHA-256 for the whole image and each executable.
2. For each available release, capture publisher/region, installer and in-game version strings, file manifest, EXE format/architecture, EXE imports, renderers, optional DOS executable, archives, DLLs, audio/video middleware, saved-game format, disc-check behavior, and reference boot result.
3. Generate a *relative* file/asset hash comparison: identify shared core data and game code, changes to executables, additional/omitted language/media/bonus content, and any updated engine version. Avoid declaring a missing release identical or different without comparison.
4. Keep the U.S. build as the **initial single target** to avoid multiplying reverse-engineering work. If the EU build proves newer, materially less protected, more complete, more stable, or better documented, record an evidence-backed decision to switch **before** translation work becomes expensive. If neither full release is present, use the original demo as a clearly labeled temporary target without blocking independent implementation.
5. The finishing goal is full original-game playability using one declared version. Multi-region compatibility is a **later compatibility milestone**, not a prerequisite for macOS first gameplay. Other regions can be supported by added fingerprints/adapters once the primary version runs.

References: [MobyGames releases](https://www.mobygames.com/game/5878/montezumas-return/releases/), [My Abandonware release listings](https://www.myabandonware.com/game/montezuma-s-return-gfa), [PCGamingWiki version differences](https://www.pcgamingwiki.com/wiki/Montezuma%27s_Return%21), [Old-Games.RU version descriptions](https://www.old-games.ru/game/download/1718.html).

## 1. Operating constraints

- macOS ARM64 first. Share a portable core with iPadOS/iOS; do not make three independent ports.
- The finished gameplay must not rely on Wine, Rosetta, DOSBox, streamed execution, a generic interpreter, JIT, jailbreak, debugger attachment, or a legacy x86 process. These **may** be used privately as reference/debugging tools.
- Preserve an original game reference version by content hashes. Prefer full retail-game coverage eventually, but demo-only milestones must be labeled **demo-only**. Never claim a demo proves full-game support.
- Do not obtain unauthorized full-game copies, bypass access controls, or distribute copyright-protected game code/data without permission. Original binaries, extracted game data, translated game-bearing source, dumps, and game-bearing builds stay in ignored local directories unless cleared for release. Public repository can contain independently authored tools, adaptors, tests, and lawful fixtures. **Asset-free is not automatically code-free.**
- Preserve original inputs and record SHA-256. Never edit the only copy. Synthetic fixtures must never be mistaken for actual gameplay validation.
- Do not contact rights holders, purchase software, push public releases, change signing/account settings, or modify unrelated repositories without authorization. Safe project-local tool installs are permitted where the execution environment allows; log tool versions and dependency licenses.
- Do not silently pivot to an emulator wrapper or completely different game. Source-licensed engine code, if discovered and usable, is preferable to reverse engineering.
- No fraudulent “pass”: compiling is not running; loading is not rendering; rendering is not playable gameplay; a macOS test is not iPadOS compatibility.
- Use one booted Simulator at a time for ordinary checks. Shut down the test Simulator before booting another unless a specific test needs them together. Leave existing user game sessions alone.
- On missing original game inputs or unavailable physical-device signing, complete all independent work, record exact missing dependency, and leave an exact resume command. Do not repeatedly search indefinitely or fabricate results.

## 2. Working repository and mandatory state

At the start of execution create or update:

```text
README.md
AGENTS.md                              # points back to this loop
MONTEZUMA_APPLE_GOAL_LOOP.md
MONTEZUMA_APPLE_RESEARCH.md
docs/
  STATUS.md                            # current milestone, actual pass, blocker, next command
  DECISIONS.md                         # append-only choices and reversal conditions
  INPUTS.md                            # known game releases, hashes, acquisition/provenance
  REGION_MATRIX.md                    # US/EU/DOS/demo version/file/behavior comparisons and baseline decision
  BINARY_AUDIT.md                      # executable sections, imports, calls, memory, tool findings
  GAME_BEHAVIOR.md                     # observed mechanics and reference captures
  FORMATS.md                           # observed archive and resource structure
  PORT_ARCHITECTURE.md                 # source/recomp/rebuild choice and code boundaries
  TEST_MATRIX.md                       # mac, iPad, iPhone: NOT RUN until proved
  LEGAL_AND_RELEASE.md                 # publication constraints; separate from local engineering
  evidence/<milestone>/<run-id>/RESULT.md
src/
  host/                                # native macOS/iOS launch, platform services
  core/                                # portable execution/simulation and resource integration
  render/                              # native renderer or framebuffer presentation
  audio/
  input/
  formats/                             # bounded archive and asset decoding
  mobile/                              # iPad/iPhone UI, imports and lifecycle
  generated/                           # only independently authored source; NOT game-derived output
scripts/                                # deterministic audit, build, import and test commands
tests/                                  # lawful synthetic fixtures and comparison harnesses
third_party/deps.lock.json
local/                                  # gitignored original games, disassembly, translation, extracted files
build/                                  # gitignored products, logs and privately generated game code
ref/                                    # gitignored pinned reference projects
```

Never overwrite existing project code blindly: inspect first. Work in focused commits, using worktrees for parallel investigations. The committed repository must remain buildable for the independently authored components without proprietary inputs; native game builds may require local input preparation.

`docs/STATUS.md` must always answer, in under one screen: **What currently works in the real game? What is the next unproven capability? What code or command is being worked on next? What exact evidence blocks it?**

## 3. The repeatable implementation loop

At **every agent session**, do this in sequence:

1. **READ:** This file, `docs/STATUS.md`, newest test evidence, repo status, and decisions. Reproduce the latest known working native result before changing code if practical.
2. **CHOOSE:** The earliest unpassed gameplay/platform milestone. Pick one missing **functional behavior**, not a topic to research. Write a falsifiable hypothesis, the file(s) to change, and an observable pass criterion.
3. **IMPLEMENT:** Inspect original behavior/code, then create or modify real source, scripts, translation metadata, adapters, or tests. Build and execute. If using a translator, move actual original game code through it; do not substitute toy logic and call the milestone solved.
4. **PROVE:** Compare against the original reference wherever possible. Save exact input hash, command, commit, target/device, logs, captured outputs/screens/video, actual result, and remaining discrepancies. Record failures without concealing them.
5. **FIX OR ADVANCE:** If failed, diagnose the failure, change one bounded variable, rerun. If passed, integrate, commit safe changes, update `STATUS`, then immediately begin the next unmet milestone. Do not stop after writing the report.

**Every completed session must leave more working game capability or a precise falsified technical approach.** Documentation and broad research are subordinate to implementation. Do not spend repeated sessions rearranging planning files, restarting tool comparisons, or producing self-audits with no new runnable evidence.

Escalation: after two experiments without new evidence, change the method; after three distinct implementations fail, compare architecture options and test the best next one. Stop the affected path only when you can state what specifically prevents progress, what was tried, and the exact next unblock. No artificial 12-experiment global stop. Never claim indefinite autonomous execution beyond the available agent session or platform; preserve continuation state for the next run.

## 4. Exact implementation queue: do the first unpassed item

### M0 — Establish an original game that can be tested

**Build:** `scripts/doctor.sh`, `scripts/inventory_inputs.py`, and a verified `.gitignore`. Inventory compiler/Xcode/SDKs, Apple Silicon architecture, signing/devices, available Windows/DOS executables, `.wpr` or other archives, and any source releases. Record each game input hash and provenance. Treat the U.S. WizardWorks English Windows edition as primary when available, and the English EU Take-Two build as a secondary comparison; run the Regional-release decision checklist above. Do not confuse ISO archive size with program version or content completeness.

**Run:** Establish one stable original-game reference (Windows machine, VM, or reference compatibility system). Record the game version and a short capture showing launch → opening area → camera/move/jump → collision/event → reset/death. The original reference is used for comparison, not as the port. Select the first build for investigation, defaulting to the U.S. English Windows retail executable; preserve differences between U.S./EU/DOS/software/3Dfx/demo/reissue variants. If a legitimate demo is the only input, start with it, and keep the retail gate open.

**Pass:** Known binary and content hashes, reproducible reference, captured scenarios, a concrete comparison target, and a written primary-release rationale. If both regional builds are available, `docs/REGION_MATRIX.md` compares them; if only one exists, record that other builds are NOT TESTED. If the game inputs are absent, finish project bootstrap and safe extractor tests, then mark **BLOCKED-INPUT** with the exact needed file(s). Do not invent game-specific inspection.

### M1 — Decompile/analyze the *actual* game's executable

**Build:** `scripts/audit_binary.py` (machine-readable import/section/symbol report), a Ghidra/IDA-compatible analysis workflow, and `docs/BINARY_AUDIT.md` from observed output. Inspect exact PE/NE/MZ/other structure; executable code vs data; 16/32-bit architecture; imports; entry points; base/relocations; indirect branches; stack conventions; x87/FPU; timers; heap; files; audio; input; graphics; and any unusual instructions or protection. Do not assume PE32, Glide-only rendering, or a particular compiler without inspecting it.

**Reverse engineer toward a functioning path:** identify game entry/init/main loop, resource calls, render boundary, input, timing, state transitions, and how levels are loaded. Use decompilation to recover C-like behavior and call relationships **where useful**. Capture function address maps and repeatable exported analysis metadata into ignored local paths. Trace original game behavior where static evidence is ambiguous.

**Pass:** The exact starting/gameplay call chain and a prioritized list of host calls and code that must be translated or reconstructed. A static function catalog without a feasible executable integration route is partial, not pass.

### M2 — Parse authentic game resources without unsafe extraction

**Build:** test-driven WPR parser/unpacker (using `nastys/wpr-unpacker` as an MIT-licensed *reference*, not blindly running its unsafe source). Implement strict size checks, decompression error handling, safe output paths, no overwrite-by-default, and deterministic hashes. Add truncation/fuzz/path-collision tests.

**Then actually decode:** locate and parse the resources needed to display and play the first real area: scene/geometry, textures/palettes, animations, collision/interaction metadata, scripts/triggers, audio, and any other observed dependencies. Add small inspection tools for debugging, not a giant standalone asset-browser detour. Record facts vs guesses in `FORMATS.md`.

**Pass:** load real original first-area resources into testable in-memory structures, with validation and error reporting. Container extraction alone is partial.

### M3 — Execute original game code natively (or prove reconstruction)

**Try in this order, adjusting for observed evidence:**

A. **Usable authorized source**: build and adapt it if actually available and appropriately licensed.

B. **Game-specific ahead-of-time recompilation**: evaluate SR/SRW, Ghidra-assisted lift, Remill/LLVM, or another appropriately supported route against this **exact** executable. Implement address maps, 32-bit guest memory, globals, indirect calls, x87/flags, ABI bridges, and translated functions as needed. Compile for Apple Silicon and test outputs against the original. The generated game-bearing source/build stays private.

C. **Hybrid native replacement**: translate game code but selectively implement resource decoding, graphics, filesystem, input, timing, audio, or an individually verified engine routine natively where that is simpler and faithful.

D. **Independent engine reconstruction**: if translation is fundamentally unsuitable, systematically recover the original game behavior/level formats and implement the required systems. Preserve observed rules and progression. Log why this route was selected and the fidelity verification plan. This is a larger route, but do not discard the overall port goal simply because one translation tool fails.

**Pass:** execution of genuine original-derived game logic (or a verified reconstructed gameplay routine) under a native ARM64 test harness, matching original outputs for captured gameplay-relevant cases. Trivial math examples, ARM64 compilation alone, and a static screen are insufficient.

### M4 — Boot original gameplay systems on macOS

**Build:** native `MontezumaReturn.app`/command-line host and portable `core`, explicit resource paths, supported data-import validation, clock/event loop, memory/allocator model, input mapping, logged errors, and observed platform API adapters. Start original initialization or faithful equivalent, open original archives/scene, and advance a real game tick.

**Pass:** actual first-area state initializes and advances in a repeatable ARM64 macOS run. Keep a deterministic trace (frame/tick, player position, state changes) for comparison. If native logic runs but has no screen, this is a boot milestone, not gameplay completion.

### M5 — Show the *original* level on macOS

**Build:** first use the simplest faithful rendering route established in the audit. If original software-rendered frames are accessible, upload the framebuffer to Metal. If a Glide/DirectDraw path is cleaner, implement the actually observed subset with native rendering. Preserve original transforms, projection and lighting behavior before enhancing them. Add sound init/audio adapter once rendering is stable.

**Pass:** a real game scene, original resources and moving camera displayed from the running native game, not a recreated static scene or an externally streamed window. Capture native screenshot/video and compare against original under equivalent settings.

### M6 — Make the first area *playable* on macOS

**Build and fix:** walking/turning, looking, jumping, gravity, collision, camera, moving objects, a meaningful interaction/trigger, animation, audio where relevant, and death/reset or reload. Prefer execution of original simulation; where reconstructed, match observed timings and unusual mechanics (ropes, platforms, bounce physics, etc.) instead of inventing replacements.

**Pass:** a real player can enter the authentic first area and complete a meaningful gameplay sequence using the native build; video, controls and state traces confirm it. This is the **first real port milestone** and should be prioritized over settings UI, installers, branding, mobile touch art, and release packaging.

### M7 — Full supported macOS game

**Build:** systematically expand content loaders, simulation, AI/enemies, levels, cinematics, menus, soundtrack/sound effects, progression, saves, restarts, boss/event handling, and all other mechanics found in the chosen release. Maintain a discovered content/scenario inventory, not an invented number. Validate each new unique mechanic and later game area against the reference. Add native settings/controller support only where it helps actual play and fidelity.

**Pass:** start-to-finish, real-game native macOS playthrough of the declared supported version with no critical missing content. If only demo data is available, mark **DEMO COMPLETE — RETAIL NOT TESTED** and continue retail support when lawful retail inputs become available; do not call the entire game complete.

### M8 — Early physical iPad architecture check (may run after M3, before M7)

**Build:** a signed iPad test app that runs the exact shared ARM64 core or translated game logic and displays one native scene/frame, using SDK-correct binary targets, memory and lifecycle semantics. This is an early architecture check only; it may be done before desktop full-game completion to avoid a costly wrong turn.

**Pass:** real iPad runs the same native code, with instrumented proof of actual game-state advancement. Simulator success does not replace physical-device evidence.

### M9 — Native iPadOS game

**Build:** proper iPadOS host with authentic gameplay, Files-based game-data import and version validation, native Metal/SDL presentation, virtual sticks or other usable touch UI, gamepad, keyboard/mouse where appropriate, pause/settings, audio, sandbox paths, suspension/resumption, safe atomic saves, crash diagnostics, and memory-pressure recovery. Reuse **the same game core** and the macOS content coverage rather than maintaining a second gameplay implementation.

**Apple controls and menu:** Use the owner's GalaxyPad shell and input layout
as the reference. Keep the left stick for moving and strafing, the right
stick for looking, and A/B/X/+ for the original Jump, Kick, Punch, and Pause
actions. Xbox-style shoulder aliases let a player act while aiming. Keep
the native three-dot menu on the launcher and in play, with Display,
Controls, Audio, Game Data & Saves, and Help & Feedback where applicable.
Opening it should release held controls and pause the game. Support touch
on iPhone and iPad and controller, keyboard, and mouse input on all Apple
builds. Keep gameplay actions independent of Apple device APIs so a future
N64 host can bind them to the N64 stick, C buttons, and action buttons.

**First launch and disc recovery:** Give the iPhone and iPad launcher the game's temple theme. **Choose ISO in Files** must open Files directly and explain which original disc is supported. If exactly one ISO is already in the game's Files folder, show its filename and make **Verify & Import ISO** the first action. Keep **Browse for another ISO** available. When there are several ISOs, let the player choose in Files. Communicate progress and offer **Start Game** only after verification. From a rejected ISO, offer a direct retry; cancelling or rejecting a replacement must leave the previous disc and profile intact. Verify both import routes, the fresh and ready states, selection and cancellation in Files, failed replacement and retry, and repair on a disposable test install.

With touch alone, a new player must be able to continue from **Start Game** into the original map and Temple. Show the touch keypad when the original game asks for a name. Give it readable labels that match the launcher, keep the prompt visible, and dismiss it when the prompt ends. Verify on phone and tablet that the original game accepts the name and creates its normal save files.

In live mobile gameplay, default to **Balanced** framing with a compact
HUD fed by the original game, and retain **Full Width** and **Original Frame**.
Keep **Start** immediately below the ellipsis so the original Pause menu is
easy to reach in both orientations. Keep original menu taps and movie framing.

Keep the original campaign map and level-selection targets visible and tappable. Verify Back and Level Start with touch, and verify that the gameplay controls return when the level starts.
Verify that touch opens the selected item in the original main menu and that the original Pause menu can open Options and resume the same level by touch.

On compact iPhones, verify that **Choose ISO in Files**, **Start Game**, and the three-dot menu remain reachable at the largest system text size in portrait and landscape. When one ISO is found, its filename and both choices should also fit without scrolling.

**Pass:** authentic game running and meaningfully playable **touch-only on a physical iPad**, then with a controller. Compare game state with macOS, measure sustained performance, and validate suspend/relaunch/import scenarios. Complete content coverage is a separate final gate.

### M10 — Native iOS game

**Build:** iPhone host reusing the shared core; adapt safe areas, aspect handling, controls and menus for smaller screens. Verify touch-only play, controller behavior, orientation policy, import, file durability, app lifecycle, memory and performance on a real iPhone. Avoid runtime JIT/downloaded executable code.

**Pass:** authentic gameplay on a physical iPhone, with tests for representative demanding mechanics. Expand to full supported content coverage in M11.

### M11 — Finish mobile fidelity and reproducibility

**Build:** full-content iPad/iPhone coverage for the declared supported game version, a test matrix by level/mechanic/platform, repeatable self-contained local-build scripts, automated legal fixture tests, input-data provenance checks, performance baselines and known-issue records. Ensure a fresh checkout + legally supplied inputs can reproduce private build artifacts.

**Pass:** complete supported-game playthrough on macOS, iPadOS, and iOS, or honestly documented platform-specific known exclusions requiring owner acceptance. Physical device names/OS versions, commands and evidence are mandatory.

### M12 — Separate rights and release preparation

**Build:** code/data provenance audit and verified license/dependency inventory, safe public source structure, player-owned input/build workflow, instructions, and an accurate compatibility statement. Decide with owner whether to publish tools, private builds, or any binaries. Do **not** publicly distribute game-bearing binaries/source without authorization. App Store/AltStore approvals are not presumed from local success.

**Pass:** release-readiness materials and explicit owner approval for any actual publication. **Technical port completion does not wait on public-release permission.**

## 5. Mandatory test criteria

Track independently, per macOS/iPadOS/iOS target, using **NOT RUN / FAIL / PARTIAL / PASS**:

- Real target executable running; actual original or faithful reconstructed gameplay logic.
- Real local game data imported, validated, and loaded.
- Genuine scene rendered; camera and time update.
- Movement, jumping, collisions, interaction, enemies, distinctive mechanics.
- Death/restart, audio, menus, saves, multi-level progression, final completion.
- Keyboard/mouse, controllers, mobile touch; appropriate screen sizing.
- Performance, long sessions, suspend/resume, reinstall/import, corruption handling.
- Build from clean checkout with pinned tools and original inputs supplied by owner.

For each PASS, give machine/device, OS, exact build/commit, original input hash, command, observed behavior, and evidence path. Video/image proof complements programmatic assertions; neither alone proves complete behavior. No counterfeit pass conditions or unexplained skipped tests.

## 6. Research/implementation discipline

- **Research only to answer an implementation question.** Each research task ends with a concrete code/test change or a named blocker. Check existing fixes/upstream before building from scratch.
- **Prefer original behavior.** When decompilation produces readable pseudocode, use it to implement or verify actual gameplay systems; do not spend months trying to recover ideal source names merely for aesthetics.
- **Distinguish temporary reference execution from shipping native execution.** A compatibility wrapper is allowed to observe original behavior; the port cannot depend on it.
- **Keep fidelity reproducible.** Use captured sequences and state comparisons, fixed tolerances, hashes, reference videos, and differential tests where feasible.
- **Scale agents around isolated work.** One integrator owns the core. Parallel investigators can work on formats, render calls, code analysis, reference captures, and test tooling. Merge only tested changes.
- **Never trade real gameplay for progress theater.** No marketing site, screenshot mockups, empty Xcode project, or configurable UI while critical first-area execution remains unproven.

## 7. Session handoff and resumability

At end of each session (or interrupted run), write `docs/STATUS.md` and a short evidence report:

```text
CURRENT MILESTONE: M#
CURRENT VERIFIED GAME CAPABILITY: ...
BUILD/COMMIT/INPUT HASH: ...
LAST COMMAND THAT WORKED: ...
LAST COMMAND THAT FAILED: ...
LATEST EVIDENCE: ...
BLOCKER: none | exact missing file/device/right | proven technical failure
NEXT CONCRETE CODING TASK: change X to implement Y, run Z, pass when W
ARCHITECTURE/RIGHTS RISKS: ...
```

Do not stop at “needs more research.” Give the exact next experiment or coding task and continue if the agent can do it now. If blocked on hardware or proprietary data, continue independent implementation work and give a precise unblock request, without inventing successful runtime tests.

## 8. True completion conditions

**MAC DONE** means the authentic declared game version runs start-to-finish as a native ARM64 macOS game, with tested gameplay, not only a demo showcase.

**IPAD DONE** means the same game core and supported content run natively and are playable on a real iPad, with touch controls and lifecycle checks.

**IPHONE DONE** means the same for a real iPhone, with correctly adapted interface and relevant hardware evidence.

**PORT DONE** requires all three plus reproducible local generation, documented input provenance, and no undeclared emulator/compatibility/JIT dependency. A separate **PUBLIC RELEASE CLEARED** status requires rights, artifact and publication approval. Never confuse these states.

If an objective is technically impossible under the constraints, present evidence of attempts, proposed next architecture, and the smallest decision needed from Chris. Do not mark the game “done” or substitute a feasibility paper for the port.
