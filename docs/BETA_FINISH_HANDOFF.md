# Finish the N64 beta and verify the native Mac release

> **Superseded for resuming work by [RESUME_HERE.md](RESUME_HERE.md)
> (December 1, 2026 wrap-up).** This goal ran on December 1; the FZ failure it
> starts with is fixed on virtual Android for both the campaign and the
> standalone Temple. Keep this page for its loop rules and history.

Use the following as the next bot’s goal.

> Deliver a reproducible, privately playable standalone Temple ROM, full N64 campaign ROM and native Apple Silicon Mac app from the owner’s U.S. V1.29W disc. Make the campaign work in the stock Android M64Plus FZ app the owner uses. Keep the working RetroArch and desktop paths healthy. Verify ordinary play, saves, sound, rendering, pacing and the ending. Bring player instructions and release status into agreement with the exact builds tested. Continue through independent work while hardware or owner tests are pending.

## Start with the actual state

Handoff dated December 1, 2026. Fetch origin, inspect the current branches, worktrees, pending changes and live processes. Keep existing worktrees intact. At handoff, player instructions were on `main` at `bfa4dbc` and the latest N64 implementation was on `codex/n64-temple-slide` at `e02248a`. Compare the tips before choosing a base. Use a fresh worktree for changes. Inspect existing evidence before scheduling another long replay.

Read the checkout’s `AGENTS.md`, [project status](STATUS.md), [N64 resume plan](N64_RESUME.md), [N64 milestone gates](N64_GOAL_LOOP.md), [N5 continuation](N64_SOL61_LOOP.md), [native Apple goal](MONTEZUMA_APPLE_GOAL_LOOP.md) and [release boundaries](LEGAL_AND_RELEASE.md). Historical milestones describe several different builds. Record the commit, ROM hash, frontend, core, renderer, input device and entry point beside each result you carry forward.

| Starting evidence | What still needs a decision or a test |
| --- | --- |
| The private interactive campaign ROM from `e02248a` is 62,390,272 bytes. Its SHA-256 is `68b872e301f916182ca6e63060a37ca4b661af66789dd733b1da8b0bf9ca0b94`. This exact file entered Temple, wrote a fresh Pak note, reopened it in a new virtual Android process and resumed stereo audio with the ParaLLEl N64 core. | The owner reports immediate failure in M64Plus FZ on Android. Repeating the RetroArch handoff does not resolve that report. |
| Earlier fixed-input builds finished all nine regular stages, the ending and the return to map on ares and virtual Android. Separate runs cleared all nine bonuses. A full Android comparison passed with zero audio underruns when serial screenshot dumps were disabled. Standalone Temple collected 84 treasures and restarted from its 65,450-point results screen. | Establish which results carry to the final interactive candidate. The playtest-data campaign replay initiated before the goal was paused was stopped. Inspect its log for its last verified stage. |
| The Temple boss-room test improved from 22.84 to 22.98 fps over 512 draws. A separate complete Temple run had a median of 31.125 fps across its timing windows. | The slow boss interval remains below the 30 fps target. Preserve whole-route and slow-room measurements alongside each other. |
| The native Mac retail campaign has an existing start-to-ending reference. The project has Apple PadMint recipes for iOS and macOS. | Verify the clean Mac candidate and current catalog status. At handoff the repo was private, the catalog did not list it, and the recipe had no N64 target. Defer the owner’s Mac playtest. |

On the original Mac, the delivered ROM and matching profile are in `~/Downloads/Montezuma N64 - Android Campaign (e02248a)/`. Private diagnostic logs are under `build/n64/worktrees/native-landings/build/landing/` in the original checkout. On a fresh machine, use the repository setup and the owner’s lawful inputs. Preserve the disc, audited extraction, existing saves and previous handoffs. Use fresh ignored output directories and copies of saves; keep game-bearing binaries, derived data, screenshots and decompiler projects private.

## Run this loop

1. **Choose the next player-visible failure.** Start with stock FZ startup. Write down the exact action, expected screen or state, actual result and candidate hash. Track missing hardware separately. If that environment is unavailable, advance a different gate in this file.
2. **Reproduce through the normal entry point.** For FZ, identify the app/package version, hardware or AVD, CPU and graphics profile, and whether the app exits, hangs or draws black. Use a fresh per-test save directory. Capture the first failing transition and time bound. Keep the delivered ROM as a control. Run one emulator at a time and close only the instance started for the test.
3. **Test one explanation and implement the smallest effective fix.** Compare the same inputs before and after. For visual differences, align room, camera pose and animation phase against the native Mac capture; inspect the pixels as well as the gameplay trace. For audio compare event order, audible output, clipping and underruns. Retain failed examples privately.
4. **Rebuild and play the candidate.** Start with the failing interval. After it passes, exercise the adjacent gameplay and release gates below. If it still fails, record what the result ruled out and change the next experiment. Spend the next iteration on an unresolved player problem.
5. **Publish the verified source and update the player-facing truth.** Run the relevant tests and staged source audit, commit a coherent change and verify the remote revision. Update the README, status, test matrix and review handoff where the result changes them. Keep long traces in the evidence docs. Record the next exact command, candidate and outstanding gate before yielding.

### First investigation: M64Plus FZ

The stock loader failed to enter a tiny control program during cold memory detection on the FZ cached interpreter. A private fallback loader reached the control entry point. Further private SDK and core experiments got the game into graphics initialization. Integer and floating-point vertical interrupt controls each reached 120 callbacks and drew four colored bars. The private mapped campaign still produced a black frame. These observations come from different combinations of ROM and core.

Start with [the FZ diagnostic record](https://github.com/chrissotraidis/montezumasreturn/blob/e02248a/docs/evidence/N64_DEMO/android-mupen/RESULT.md) and, on the original Mac, `android/diagonal/fz/vi-serial-history/history-log.txt` under the private logs root above. The December 1 single-worker run retained 64 display commands around a fill operation with depth comparison and depth writes enabled. Inspect the command addresses, lengths and source memory against what the game submitted. Determine whether command generation, command delivery or interpretation first diverges. Validate a proposed cartridge-side fix in **unmodified FZ**. A pass in a patched core is diagnostic evidence only. If stock FZ cannot run this renderer, document the demonstrated dependency and keep the compatibility gate open.


### Status after the first FZ iteration (December 1, 2026)

Stock M64Plus FZ 3.0.335 passed title → Start Temple → touch control → save → exit → fresh launch → load on virtual Android 15 with the emulator-only FZ cartridge from `codex/n64-fz-compat` (`8d42fbb`, candidate SHA-256 `32329496…afb0`). It needs a copy of FZ's Software-Renderer profile with the cached interpreter and threading off. Still open for FZ: the default dynarec (it crashes in the modified loader), byte-identical rebuilds (SDK paths are embedded), a signed loader if one ROM should serve both FZ and consoles, Mac-reference image and audio comparison, physical phone pacing, and Kishi. [Evidence](https://github.com/chrissotraidis/montezumasreturn/blob/8d42fbb/docs/evidence/N64_DEMO/android-mupen/RESULT.md#stock-m64plus-fz-new-game-temple-control-save-exit-and-reload)

### Touch controls and the three-dot menu: adopt Harkinian Pad

The owner's [Harkinian Pad](https://github.com/chrissotraidis/harkinianpad) N64 touch overlay replaces the GalaxyPad-style controls. Use its design and accepted behavior rather than inventing a new layout:

- grip-first landscape layout: stick low left with a separate compact D-pad; A/B/Z triangle and a smaller C diamond on the right; L, R and Start on the lower rails; nothing over the center of the picture;
- separate accepted phone and tablet layouts, not a scaled copy of one;
- the permanent `•••` menu button: upper-right on iPad, top-center during iPhone gameplay, moved out of the way while the menu is open, and still available when gameplay controls are off;
- opening the menu removes the gameplay overlay and releases held input; closing it restores the overlay only when touch controls remain enabled;
- dark translucent controls with thin light outlines, short labels, blue A, green B, red Start and amber C buttons, and a brighter pressed state;
- customizable layout editor (move, 70–150% size, hide, reset, done), per-device storage, the Z latch, and the 25–100% opacity setting; and
- empty-screen taps never trigger A.

Apply this to the native iPhone/iPad app (`port/ios`) and its three-dot menu, and give the Android N64 builds a matching overlay for RetroArch (and for FZ if a skin can be packaged). Record Simulator, virtual-device and physical results separately, as Harkinian Pad does.

**Android RetroArch overlay (December 1, 2026):** `codex/harkinian-retroarch` (`f027ae9`) generates a Harkinian Pad-style RetroArch overlay from code and adds it to the Android ZIP as `Touch Overlay/`. It keeps L/R for Pause save/load. In stock RetroArch 1.22.2 on virtual Android 15 it auto-rotated between portrait and landscape and passed stick, C-right, A, Start, L save and R Load Game. Open: the file-browser selection path, an FZ skin, a physical phone and a Kishi. [Evidence](https://github.com/chrissotraidis/montezumasreturn/blob/f027ae9/docs/evidence/N64_DEMO/android-mupen/RESULT.md#harkinian-pad-style-touch-overlay-in-stock-retroarch)

**Native Mac (December 1, 2026):** candidate `d0faba1` meets the Native macOS gate except for the deferred owner playtest. The clean build, `verify_temple.py` and the profile check passed. The live app was tested from a fresh play folder (player, Temple, display, audio, pause, quit, relaunch and restore). An exact-input replay of the nine-stage campaign matched the M7 reference tick for tick, with every save identical (`complete: true`, 279,200 points, 1:46:43). The reusable Dragonfly route needs re-tuning at VENT. [Evidence](evidence/M11/mac-candidate-d0faba1/RESULT.md)

**N64 release state (December 1, 2026):** see [the release record](BETA_RELEASE_RECORD.md). The tested source is `371ec24` on `codex/n64-temple-slide`. It covers the standalone Temple (84/84 on the release ROM, controls, cold-load, an earlier save), the full campaign through the ending on the delivered game data, and FZ candidate 15 in stock FZ. The campaign ROM rebuilds byte for byte, and the Android ZIP is packaged. The same New Game then opened all nine earned Boss Start (X) layouts from the final map, and Bonus 1 and Bonus 4 were earned, saved and cold-reopened on this source. Still open: earned entries for the other seven bonuses, whose stages have no perfect routes yet; FLEX and AC pacing; CXD4 and Android runs of the full replay; and all physical-device and console tests.

**Apple app status (December 1, 2026):** the art, layouts, `•••`/Start placement, and hiding the overlay while the menu is open are done (`codex/harkinian-touch`). They passed on the iPhone 17 Pro and iPad Pro 13-inch (M5) Simulators. Not adopted, with reasons in [DECISIONS.md](DECISIONS.md): L/R, the Z latch, and moving `•••` to the bottom while open. The look stick is replaced by C-button looking, as in the N64 build. Physical iPhone/iPad, the Android RetroArch overlay and an FZ skin remain. [Evidence](evidence/BETA/harkinian-touch/RESULT.md)

## Release gates

| Deliverable | Evidence required |
| --- | --- |
| Standalone Temple | Boot the delivered interactive ROM from its title. Walk, turn, strafe, look, jump, punch, kick, pause, save, quit, cold-load and resume. Verify HUD, music, effects, boss, results and Play Again. Replay 84/84 from New Game. Check an earlier save using a copy, and record whole-route and worst-room pacing. |
| Full N64 campaign | Verify normal-entry progression through Temple, Cat Caves, Lair and all remaining stages. Reach each bonus from its earned entrance in the relevant runs. Check alternate starts, score/map progression, ending pictures, soundtrack drain and return to map. Label any seeded or diagnostic runs. Compare the final replay’s game data with the interactive ROM and smoke-test the interactive file itself. |
| Emulator and console beta | On the final candidate, verify desktop ares and secondary emulator coverage, Android RetroArch with the shipped per-game options, and stock FZ. For the owner’s FZ issue, the acceptance test is title → New Game → controllable Temple → save → fresh launch → load. Record touch and actual Kishi results separately. On physical N64, record console, flash cartridge, memory configuration, controller/Pak, startup, controls, display, audio and cold save/load. Until hardware evidence exists, label the deliverable **emulator-tested beta, console playtest pending**. |
| Native macOS | Build the native arm64 app from a clean checkout and private disc using the README. Launch the actual app in a fresh writable play directory, enter Temple with normal input, check display, audio, pause, save, relaunch and restore. Run the Temple verifier and compare the candidate with the [verified native campaign](evidence/M7/campaign-chain/RESULT.md). Replay the continuous campaign if relevant code or inputs changed or prior evidence cannot be tied to the candidate. Keep the owner’s personal playtest deferred. |
| Handoff and release | Rebuild Temple and campaign from documented inputs. Verify ROM byte orders, linked assets, ending streams, size and hashes; open the packaged files on the designated emulator. Include matching profiles, notices and readable setup instructions. Check main and the development branch agree on how to obtain the tested revision. Review and integrate release-source changes without overwriting unrelated work. Keep PadMint’s tested Apple targets, N64 target status and catalog status accurate. Public listing or an N64 PadMint recipe requires the owner’s separate go-ahead. |

Use the [README build commands](../README.md#builds-and-playtest-results) with the candidate revision under test; the pinned Android walkthrough intentionally reproduces an older handoff. For Mac, start with `scripts/build_native.sh` and `scripts/verify_temple.py`; the native campaign evidence gives the playthrough audit invocation. Run the [N64 build guide](N64_DEMO.md), [Temple playtest](N64_TEMPLE_PLAYTEST.md), and applicable repository tests against the same checkout. Use the matching Python environment and pinned SDK.

## When to call it done

Keep one short release record with a row per deliverable: build/hash, environment, action, result, evidence, remaining issue. Declare each platform ready only to the extent demonstrated. A playable beta can be handed off while a named hardware test is pending. Keep the overall objective open while stock FZ fails, an agreed milestone is unmet, or release instructions cannot reproduce the deliverable. If only external tests remain, report the exact build and shortest outstanding test to the owner. Stop the loop immediately on an owner pause or stop request, including its queued jobs.
