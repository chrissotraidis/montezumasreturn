# Montezuma's Return! — N64 ROM Goal Loop

Current N5 execution follows [the Sol 6.1 continuation loop](N64_SOL61_LOOP.md).
Its full-game completion audit supersedes section 7's historical N4 boundary.

Owner: Chris Sotraidis
Updated: 18 November 2026
Status: **N0–N4 pass in ares. The first N5 static viewer passes for `t2`.** See the [N4 completion audit](evidence/N4/completion/RESULT.md) and [resume plan](N64_RESUME.md).
Companions: [N64 plan](N64_PLAN.md), [Apple goal loop](MONTEZUMA_APPLE_GOAL_LOOP.md), [status](STATUS.md)

Chris accepted the run scope, Expansion Pak, emulator, movie and merge decisions on 17 November 2026.

## 0. The job

Build a `.z64` ROM of Montezuma's Return! from the player's own U.S. V1.29W
disc. The ROM plays the original levels with the original rules, movement,
graphics, sound and progression, in N64 emulators, starting with ares.

This is an implementation task. Each session ends with more of the game
running in ares, or with a technical approach clearly ruled out by evidence.
Plans, format notes and tool comparisons support the work; they never count
as finishing a milestone.

The Apple port translated the original Windows code. That code (about 26 MB
native, an 8.4 MB address space before allocation, software rendering) cannot
fit on an N64, so the N64 port is a **new engine** that loads the original
data and reproduces the original behavior. The verified macOS port and the
original game under CrossOver are the references it is measured against.

The original N0–N4 run ended with Temple playable from start to finish in
ares. Chris authorized N5. N6 requires separate authorization.

## 1. Fixed decisions

- **Engine:** new C on [libdragon](https://libdragon.dev/) (preview branch)
  with [Tiny3D](https://github.com/HailToDodongo/tiny3d). No libultra or
  other leaked or Nintendo SDK code.
- **Build model:** like Portal 64. The repository holds only the new engine
  and converter. PadMint or a local script turns the player's disc into a ROM
  on their machine. No ROM, converted asset or game-derived file is ever
  committed or distributed.
- **Clean engine source:** engine behavior comes from observation, traces,
  the documented formats and the original data. The translated original code
  in `build/` and the Ghidra projects in `local/` may be studied to understand
  behavior, but none of their code or generated output is copied into
  `n64/`. Constants and tables taken from the original data are loaded by the
  converter at build time, never written into source.
- **Memory:** require the Expansion Pak, 8 MB. Load the current
  room and its portal neighbours only.
- **Frame rate:** 30 fps target in ares. Game logic runs at the original
  tick rate so traces line up with the reference.
- **Cartridge:** 64 MB maximum. The converter prints a size report on every
  build and fails when a budget in N64_PLAN.md is exceeded without a recorded
  decision.
- **Emulators:** ares must pass every milestone. simple64 and
  RetroArch with ParaLLEl-N64 are checked at the end of N2 and N4 and their
  results recorded. Delta, Project64 and real hardware come later.
- **Movies:** skipped until N5.

## 2. Operating rules

- Use the existing checkout and `codex/n64-*` branches. Open a PR per
  milestone or coherent slice. **Merge policy:** merge to `main`
  when the repository's checks and the milestone's own checks pass.
- Tools may be installed without asking: the libdragon toolchain (native
  build or its Docker image), Tiny3D, ares, simple64, RetroArch and the
  ParaLLEl core. Record versions and licences in `third_party/deps.lock.json`.
- Leave the supplied ISO, the audited extraction and the existing Apple
  builds untouched. Converted assets go in `build/n64/`, ROMs in
  `build/n64/rom/`, and scratch play data in `local/n64/`.
- No publishing, releases, PadMint catalog changes, purchases, account or
  signing changes, or messages to anyone. Adding Montezuma's N64 build to
  PadMint needs Chris's explicit go-ahead.
- Don't break the Apple port. Shared decoders that move or change must
  still pass the existing Apple checks.
- Don't interfere with a running game or the user's emulator sessions. Use
  an isolated ares configuration for automated runs.

## 3. Proof standards

Each step needs its own evidence. No step is passed because an earlier one
did:

1. **Builds:** the ROM compiles from a clean converter run, and the size
   report is saved.
2. **Boots:** ares runs the ROM unattended without a crash, and the log is saved.
   ares has no headless mode or input scripting: `scripts/n64/run_ares.py`
   opens it with an isolated settings file, reads ISViewer output through a
   pseudo-terminal, and stops it at `MR64 DONE`. Frames come from the ROM's
   own framebuffer dumps, and scripted input is replayed inside the ROM
   through the same input path as the controller.
3. **Renders:** screenshots or a capture from ares, compared with the same
   room in the Mac port.
4. **Plays:** scripted controller input in ares produces the expected
   movement, events and outcome. Performance and memory are measured
   in-game: frame time, RDP and RSP time, and heap high-water mark.

Behavior is compared with the references. `scripts/reference_trace.sh`
samples the original game under CrossOver. The N64 engine writes the same
fields (position, velocity, facing, room, events per tick) to an ISViewer or
debug log, and `n64/tools` compares the two with stated tolerances. Synthetic
test data is labeled as synthetic and never counts as gameplay evidence.

Results go in `docs/evidence/N<n>/<run-id>/RESULT.md`, with the input hashes,
commit, command, emulator and version, outputs and remaining differences.
Failures are recorded as plainly as passes. `docs/TEST_MATRIX.md` gets an N64
column, with every cell marked NOT RUN until it has evidence.

The production timing proof is now `n4_av_pipeline`: it counts actual RDP
completions, waits only for four retained framebuffers, and drains every
submission before reporting. The checker requires matching submitted/completed
counts and the same 30 fps/8 MiB bounds. `n4_av` remains a serialized diagnostic;
failed serialized or production runs are not relabelled as passes. See
[N64_PROFILING](N64_PROFILING.md) and the
[residency evidence](evidence/N4/room-residency/RESULT.md) for local timing limits.

## 4. The session loop

Every session:

1. **Read** this file, [the resume plan](N64_RESUME.md), the N64 section of `docs/STATUS.md`, the newest
   evidence and `git status`. Rebuild and boot the latest working ROM before
   changing anything.
2. **Choose** the earliest milestone that hasn't passed and one missing
   behavior inside it. Write down a testable hypothesis, the files to change
   and the pass check.
3. **Implement** it in `n64/engine` or `n64/tools`, build it and run it in ares.
4. **Prove** it under section 3.
5. **Fix or advance.** If it failed, change one thing and rerun. If it
   passed, commit, update STATUS and start the next behavior.

Escalation: after two experiments with no new evidence, change method.
After three failed implementations of the same behavior, write down the
options, test the most promising one, and record the decision in
`docs/DECISIONS.md`. Stop only on a real blocker, and write down what
blocks it, what was tried and the exact command to resume.

## 5. Milestones

### N0 — Toolchain and harness

Build: `scripts/n64/doctor.sh` checks the toolchain, ares and the disc.
`n64/engine` holds a minimal libdragon and Tiny3D ROM, and
`scripts/n64/run_ares.py` boots a ROM unattended with a timeout, frame
capture and the debug log.

Pass: a test ROM built from a clean checkout draws a Tiny3D triangle in ares,
and the harness captures it and its log automatically. Delta's or another
iPad emulator's ability to run a Tiny3D ROM is noted if it can be checked
cheaply, because Tiny3D needs accurate RSP emulation.

### N1 — Converter for one room

Build: `n64/tools` reuses the existing WPR, LEV, POR, VRX, TXL, palette and
WAVE decoders to convert one Temple room: geometry, collision, portals and
textures cut down to the N64's 4 KB texture cache. It writes a compressed
asset bundle and assembles it into a ROM with libdragon's DragonFS.

Pass: the same disc gives the same output every time (the hash is recorded),
the size report is saved, and a viewer ROM shows the room's geometry and
textures in ares next to a Mac port screenshot of the same spot.

### N2 — Walk a room

Build: original camera, free movement and collision against the converted
collision data, and room and portal loading for the first Temple rooms.

Pass: scripted input walks through several connected Temple rooms in ares
without falling through floors or walls, at a measured 30 fps or better and
within 8 MB. Frame-time and memory reports are saved. The secondary
emulators are checked here.

### N3 — Max moves like the original

Build: the original movement rules, including walking, running, turning,
jumping, falling, climbing, ducking, slopes and the original tick rate,
plus N64 controls: analog stick to move and turn, C buttons to look and
strafe, A to jump, B to act (exact mapping recorded in INPUTS.md).

Pass: the same input recorded on the reference and replayed on the N64 build
keeps Max's position, velocity and facing within the agreed tolerances in at
least three Temple routes, including a jump sequence and a fall.

### N4 — Temple complete

Build: decode KIP animation and the RAT and OAT object and trigger scripts.
Add Temple's objects, pickups, doors, switches, enemies, damage, death and
restart; the HUD; sound effects; music pre-rendered from XMIDI; and saving
and loading Temple progress on the Controller Pak.

Pass: a scripted or recorded run in ares finishes Temple from its start to
its exit with the original events in the original order, checked against
the reference. Sound, music and HUD are confirmed in a capture. The
secondary emulators are checked again, and the size and memory reports
still fit the full-game budget.

### N5 — Full game

Every remaining level, bonus round, menu, name entry, saves, the ending, and
optionally low-resolution movies within the size budget.

### N6 — PadMint (needs Chris's explicit go-ahead)

A PadMint recipe that builds the ROM from the player's disc, checked with
PadMint's `scripts/player-check.sh` before any announcement.

## 6. Known risks

- KIP, core RAT/OAT behavior and per-part death rendering run; native AI
  role selection and strike contacts remain approximate. Directional damage and
  authored HIT/recovery timing now pass native/ROM audits.
- A software renderer's look (palette, lighting, sorting) may not map well
  onto the RDP. Differences are recorded rather than hidden.
- The texture cache may force lower texture detail than the Mac port has.
- Tiny3D's custom microcode rules out HLE-only emulators, which may include
  popular mobile ones.

## 7. Done for this run

N0–N4 pass under section 3, the evidence and STATUS are current, the work is
merged or sits in an open PR (depending on the merge policy), and STATUS
names the first N5 task and the command to resume.
