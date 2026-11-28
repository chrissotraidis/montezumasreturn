# Temple standalone cartridge check, 27 November 2026

Source `863d6bd`, Apple Silicon macOS. Run `bash scripts/n64/demo.sh <fresh-label>` with the pinned toolchain and retail inputs. This build produces two 5,259,264-byte cartridge files.

| File | First four bytes | SHA-256 |
| --- | --- | --- |
| Temple-Demo.z64 | 80 37 12 40 | 39f8850ce694bbb8094fab2d75f9a56679f7b4a470c040671fcdb679cd2784d1 |
| Temple-Demo.n64 | 40 12 37 80 | 3a0e46c3f63d7a1b8305de0ff94261c19de3f63096c4606a90c7456c24a1a072 |

The fresh big-endian image matches the November 24 review ROM exactly. Its boot code from offset 64 through byte 6443 matches the pinned libdragon production IPL3. Reversing every four-byte word of the little-endian image restores the complete original file. All 180 host tests passed, including review archive extraction and word-order recovery.

| Configuration | Observed outcome on the delivered little-endian image |
| --- | --- |
| ares v148 | Opened the raw file directly with a fresh profile, Fast Boot off and Homebrew Mode off. The game reported 8 MiB, initialized Temple, and displayed the illustrated title and Press Start prompt. Targeted synthetic keys did not open its menu in this run. |
| Gopher64 v1.2.2, stock macOS arm64 release | Opened the file through macOS Open With. Delivered keyboard input to the game window. Start opened the title menu and started Temple. Gameplay showed FUNNEL, NGCAVE and the HUD. Pause and Save showed “Game saved to Controller Pak.” Closed the gameplay window normally, quit the launcher, then opened the same ROM in a fresh process. Title → Load Game resumed in NGCAVE with the HUD and elapsed clock. |
| RetroArch, Mupen64Plus-Next, cached interpreter / ParaLLEl | Reported 8 MiB. No verified frame before the 35-second timeout. |
| RetroArch, ParaLLEl-N64, Angrylion / Metal | The isolated run returned a black frame at frame 360. No verified boot. |
| Physical N64 / flash cartridge | Pending. A physical run should identify the cartridge and firmware, use 8 MiB and a Controller Pak, and verify cold boot, controller response, sound, Temple play, save and load after a power cycle. |

The first Gopher64 attempt used a custom portable profile and a process quit request. Save feedback appeared but title load on the next process reported no Temple save. The successful run above used the stock app, default storage and a normal game-window close. The two changes were tested together. Use the stock configuration for this result. This covers the opening and a persisted save. The existing full Temple route and frontend probes are documented in the [demo evidence](../RESULT.md) and [frontend evidence](../../N64_FRONTEND/RESULT.md).

Private builds and captured windows are in the release-campaign-loop worktree under `build/n64/demo/temple-cartridge-01` and `build/n64/cartridge-review`. The [official Gopher64 v1.2.2 release](https://github.com/gopher64/gopher64/releases/tag/v1.2.2) macOS ZIP matched its published SHA-256. Direct process invocation could not open the ROM in the app sandbox. Open With succeeded.
