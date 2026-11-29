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

## Memory configuration and frontend compatibility, 28 November

The reviewed November 28 .n64 (`9c2beb62…`) entered the ParaLLEl-N64 core in RetroArch 1.22.2 on Apple Silicon. The guest log reported 4 MiB in the first setup and stopped at scene-light binding before showing a frame. With 8 MiB, cached interpreter, Angrylion and the CXD4 RSP, the same image displayed the retail title and opened the Temple menu with Start. A separate 8 MiB run with the ParaLLEl RSP accepted Start Temple, logged the first gameplay ticks, and reached Pause at 0.032 s. Its captured opening had severe horizontal black bands. These results establish menu input on this core; playable rendering and pacing remain open. A Mupen64Plus-Next attempt with cached interpreter and Angrylion reported 8 MiB, then failed to show a verified frame within 120 seconds.

Source `fb03132` checks RAM before initializing Tiny3D or loading the level. The 4 MiB production renderer now shows the retail title with a readable Expansion Pak card giving both console and emulator instructions. The guest logged the 4 MiB detection and the card before any level load. The screenshot and scoped emulator configs are private in the temple-compat worktree under `build/compat/card`. Reproduce with the raw little-endian production ROM, set memory to 4 MiB and cold boot. Then enable 8 MiB, restart, and check that the controller reaches the ordinary title menu.

Ares v148 independently reported `ram=4` and reached the Expansion Pak screen on the little-endian image. With 8 MiB, the frontend probe covered all ten screens and two exact Pak restores in 362 frames. All 48 retained images matched the preceding integrated frontend byte for byte. Physical 4 MiB hardware is still untested.

To repeat the 4 MiB boot check in ares, run `python3 scripts/n64/run_ares.py path/to/Temple-Demo.n64 build/n64/expansion-check --check-expansion-pak` using a fresh output directory. This gate requires the guest to report 4 MiB and the specific early-stop message. The earlier reviewed ROM instead reached a buffer allocation assertion in ares and fails the gate. Running the frontend or full route with the normal 8 MiB setting remains a separate check.

A second ParaLLEl-N64 test on Apple Silicon opened the exact little-endian
Pak-feedback ROM (`f364ac9a…`) with 8 MiB, cached interpreter and Angrylion.
Setting the Angrylion thread option to `off` selects synchronous rendering.
Start opened the menu, Temple started and Pause responded. The captured 3D
scene still showed severe horizontal bands. The working title and Pause
screens did not establish playable 3D compatibility on this core. Private
captures and the exact configuration are in the temple-live-finish worktree
under `build/live/retro-sync`.
[Upstream core option definitions](https://github.com/libretro/parallel-n64/blob/master/libretro/libretro_core_options.h)

## Four-slot lighting candidate on Gopher64

The exact 5,292,032-byte Temple demo with little-endian SHA-256 `e3c9e20d129807835c5a4f9e164552e6c79bb17f203013ad8bf6bf2c6187dee9` booted on a locally compiled macOS arm64 Gopher64 v1.2.2. Start opened the title menu and started the game. Two upward stick presses moved Max. Pause and the L shortcut wrote generation 1 to Controller Pak slot A. A screen capture showed the saved confirmation.

After closing the gameplay window normally, a fresh process selected Load Game on the title menu. The cartridge read the same 12,812-byte note, CRC `fbd3993b`, restored the 4.336001-second clock, and resumed gameplay with the HUD and three hats. The emulator stored the Pak in a new adjacent portable_data directory. Both processes used the identical production ROM, normal CPU speed and 8 MiB.

This test used the unmodified upstream v1.2.2 sources and locked dependencies, with release LTO disabled, LLVM 20 libc++ and the Mac release's MoltenVK library. The separately tested signed distribution appears above. Logs, window captures, the isolated emulator and its Pak are under `build/compat/temple-gopher-source` in the monkey-map worktree. Physical-controller feel, analog video, speaker output and physical Pak persistence still need hardware.

### Mupen64Plus-Next startup on Apple Silicon

The standalone ParaLLEl-compatible Temple production ROM stopped before its first frame on the Mupen64Plus-Next libretro core with 8 MiB, the cached interpreter and Angrylion. Eight consecutive guest PC samples at one-second intervals found the cartridge in the SDK exit loop. Its saved exception frame identified the first failing operation as a 64-bit uncached cartridge read during filesystem startup.

Private diagnostic builds used the regular 32-bit uncached mapping for the same PI window, the SDK’s software CPU fill, and interrupt-protected 64-bit PRNG operations. These exposed two additional unimplemented operations in this core (the LLD opcode and MI repeat fills). With all three substitutions the guest reported 8 MiB and reached graphics startup. Both the CXD4 and ParaLLEl RSP configurations then timed out in the SDK’s first queue syncpoint. No playable Mupen64Plus-Next configuration was verified. Logs and isolated diagnostics are under `build/integrated/mupen-compat` in the temple-room-slots worktree. The independently verified stock RetroArch configuration uses the [ParaLLEl-N64 core and Vulkan display](../parallel-temple/RESULT.md).

## Indexed Temple on ParaLLEl-N64

Two fresh `scripts/n64/demo.sh LABEL rdp-compat` builds produced identical 5,292,032-byte ROMs in both byte orders. The review ZIP is private under `build/n64/review/temple-indexed-parallel-20261129/`. The .n64 SHA-256 is `8699f53fc45d925623f9160eed35bdb55e57eb62ffc1f5228deca8c5bad54bfc`.

On ParaLLEl-N64 with Angrylion and CXD4, the full profile averaged 30.918 fps. The slowest 1,000-input boss interval rose from 19.142 to 22.679 fps. All 26,526 states matched the independent host with zero position error. The native campaign, regeneration, musical cue order, effects and residency checks passed. Peak footprint was 7,653,376 bytes. Each of the four retained framebuffers matched the previous compatibility build pixel for pixel. All four retained stereo windows passed; the full mixer delivered 13,447,168 stereo frames without clipping or underruns.

The ordinary-controller diagnostic matched all 55 sampled states over 27,246 inputs, reached the Temple exit with 12,700 points, eight treasures and two hats, and presented the 20,200-point result and Play Again. Its mixer delivered 14,189,056 stereo frames without clipping or underruns. In stock RetroArch the packaged launcher reached the cave, paused and saved a 12,816-byte generation-one note to an isolated port-one Pak. A cold launch restored the same CRC, `90c56e50`. The private guide includes the keyboard mappings and separate hardware test scope.

## Moving a Temple Pak between Gopher64 and RetroArch

The indexed standalone Temple ROMs can share a port-one Controller Pak between Gopher64 v1.2.2 and the tested RetroArch ParaLLEl-N64 core. Each production ROM cold-loaded the other's earned slot A through the title menu.

| Source | Receiving frontend | Restored bytes | CRC | Restored clock | Action after load |
| --- | --- | ---: | --- | ---: | --- |
| Gopher64 | Stock RetroArch | 12,812 | `177ae6c9` | 2.160002 s | Paused and resumed at 2.864003 s |
| Stock RetroArch | Gopher64 | 12,816 | `90c56e50` | 10.671920 s | Forward movement at 11.071915 s |

To take a Pak to another emulator, start from a compatible Temple review directory for each emulator and a private copy of the receiving save profile. Each review must contain its own `Temple-Demo.z64` and `manifest.json`. Use the receiving emulator's existing save container as the template. With both emulators closed, run the following with your local paths:

```sh
python3 scripts/n64/copy_temple_port_one.py \
  "$source_review" "$source_save" "$target_review" "$target_template" "$fresh_save_directory"
```

The helper checks both cartridge hashes and their save identity, then copies the complete 32 KiB port-one Pak into the receiving format. The source and template stay intact. The output keeps the target template's other three Paks and all other save memory. It uses the expected save filename and refuses to overwrite an existing file. Use the new file in a separate receiving profile. This procedure was tested with the Gopher64 four-port .mpk and the 296,960-byte ParaLLEl-N64 Temple-Demo.srm. Private window captures, both cold logs and the source-preservation checks are in the temple-cross-emulator-pak worktree under `build/transfer`.
