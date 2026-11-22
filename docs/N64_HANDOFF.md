# N64 agent handoff

## Current continuation (22 November 2026)

Chris authorized N5 on 18 November. Continue with the
[N5 loop](N64_SOL61_LOOP.md), [resume plan](N64_RESUME.md) and [status](STATUS.md).
Candidate 20 is the verified owner build:
`build/n64/playtests/temple-polish-20261122-20/Launch Temple.command`.
Source `e6d2d73` is merged in [PR #85](https://github.com/chrissotraidis/montezumasreturn/pull/85).
All 587 package source hashes match the tested commit and merged code at delivery;
193 assets match candidate 19. Finder first load renders NGCAVE without reload;
the saved screenshot was inspected and normal Quit unloads/exits ares.
Candidate 19 and older saves remain preserved; candidates 16–20 share format.

The isolated worktree is `build/n64/worktrees/temple-seam-20261120-1`, branch
`codex/n64-factory-force-zones`. Candidate 20 remains delivered. The current
private checkpoint is `build/n64/diagnostics/cat-point-force-20261122-1/NEXT.md`;
its force/conveyor component, full Temple/T2 and fresh-reader checks pass; Cat Caves production conversion now
rejects LAVFACT's periodic particle burst profile. The preceding private
`build/n64/diagnostics/temple-grid-source-20261122-1/NEXT.md` records the completed
Temple/T2, targeted transition, synthetic grid, fresh-reader and delivery proofs.
Do not rerun unchanged gates. The early player hitch improves 33.480 → 27.463 ms;
total footprint rises 24,576 bytes and the mean player cost is slightly worse.
Physical controls/listening, GUI save/load, owner acceptance, broader fidelity
and full N5 remain open.

Cat Caves preflight is retained separately in
`build/n64/diagnostics/cat-caves-conversion-20261122-1/NEXT.md`.
That initial conversion rejected three factory-created one-second dummy
products with child point-radial force zones. The current prototype above
supersedes that refusal; full Cat Caves gameplay is still unverified. Continue
with the LAVFACT bounded emitter/child lifecycle requirement and incorporate
owner Temple feedback as it arrives.

## Historical N4 handoff (18 November)

Prepared 18 November 2026 for the next coding agent. **Mac setup and N0–N4
are complete and merged. Temple plays from start to finish in ares. N5 has
not started and requires Chris's explicit new go-ahead.** The latest request
was to write this handoff; it does not itself authorize N5 implementation.
The previous Codex goal is complete. There are no unfinished emulator runs
or engine fixes to resume from that goal.

## Read first

1. Root [AGENTS.md](../AGENTS.md).
2. [N64_RESUME.md](N64_RESUME.md), the authoritative setup and resume guide.
3. [N64_GOAL_LOOP.md](N64_GOAL_LOOP.md), especially scope and proof standards.
4. The N64 section of [STATUS.md](STATUS.md) and [TEST_MATRIX.md](TEST_MATRIX.md).
5. [N4 completion audit](evidence/N4/completion/RESULT.md), including known limits.

This handoff summarizes the completed run. Recheck Git and those documents
before changing anything; later instructions or commits may supersede it.
Historical slice notes retain old measurements and pending-work wording.
The final completion audit supersedes their pending N4 integration notes.

## Repository state

Repository on this Mac: `/Users/chrissotraidis/GitHub/montezumasreturn`.
Completed N4 main commit: `7552bb001a850be8cf45eb935e657da176268ecf`.
The worktree was clean before writing this documentation-only handoff.

| Milestone | Merged PR | Main merge |
| --- | --- | --- |
| Bounded room and neighbour residency | [38](https://github.com/chrissotraidis/montezumasreturn/pull/38) | `01c7ef7` |
| Eagle animation retained without a DEATH definition | [39](https://github.com/chrissotraidis/montezumasreturn/pull/39) | `eb64f4d` |
| Final AV, SV05 Pak, controls, baseline and completion audit | [40](https://github.com/chrissotraidis/montezumasreturn/pull/40) | `7552bb0` |

Final engine implementation is `3e40560`; final verification runner commit
is `f93c081`. Later completion commits add documentation. Work on fresh
`codex/n64-*` branches and follow the existing milestone PR/merge policy.
Inspect local changes before checkout or pull; never discard another task's work.

## Completed proof baseline

- Full Temple replay: **26,421 exact portable host/ROM states**; native order
  of 28 room transitions, 14 score changes, four kills and the PLACE hat loss.
  Finish: SEEYA, **12,700 points, eight treasures, two hats, one death**.
- Final production AV: **13,218 submitted and completed frames**, **30.295970
  fps**, **5,650,432-byte** recorder-inclusive footprint within 8 MiB. Four
  inspected actual framebuffer/AI-audio windows pass. Audio clipping,
  starvation and cached-read mismatches are zero.
- Final actual SV05 Controller Pak: **13,468-byte** earned checkpoint;
  save/reset/load and fresh-process continuation of **2,421 exact states**.
  The read-only reboot leaves the Pak image identical. Menu, missing/full Pak,
  corrupted-generation fallback, incompatible assets and unrelated-note
  preservation pass on fresh private media.
- **44 host/synthetic tests**, fourteen deterministic converted bundles,
  music/effects and **seven baseline ROMs** pass. N3 routes: **5/5**. Whole
  recording host result: **63/125**, median error 0.1574/p90 1.9501. That
  partial whole-recording result is the accepted resumed baseline, not a new
  regression or evidence that all native movement matches.
- Native animation/response checks and actual draw checks are separate:
  69,435 native sampled joints in the animation slice; 390 actual draw
  matrices/twelve death views in the final eagle slice; 76 exact portable
  combat records. Fifteen SV05 host restores include eagle death phases.

Detailed results and provenance are in the completion audit and linked slice
reports. Do not replace actual gameplay evidence with synthetic tests.

## Environment and commands

This Mac is an Apple M2 MacBook Air with 24 GB RAM, macOS 27.2.1, Xcode 26.6,
ares 148 and the locally built N64 SDK. The shell's default Python was 3.8;
use the existing private Python 3.13 environment and Xcode SDK explicitly:

```sh
cd /Users/chrissotraidis/GitHub/montezumasreturn
export PATH="$PWD/local/n64/venv/bin:$PATH"
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
bash scripts/n64/doctor.sh
```

Pinned SDK sources are recorded in `third_party/deps.lock.json`:
libdragon `39d0d6096130836a65710da6730290701d060272`, Tiny3D
`49c2537b879f01ddbf3e0f0e45086d4d69d61b4c`; installed toolchain is
`local/n64/sdk` (GCC 16.2.0). Preserve those pins when reproducing evidence.

Use a unique output label for every run. These are N4 verification commands,
not instructions to repeat every completed proof on an unchanged checkout:

```sh
python3 -m unittest discover -s tests
bash scripts/n64/check.sh <fresh-label>
bash scripts/n64/temple.sh <fresh-label> n4_depth_temple
bash scripts/n64/pak.sh <fresh-label>
bash scripts/n64/controls.sh <fresh-label>
bash scripts/n64/particles.sh <fresh-label>
bash scripts/n64/temple.sh <fresh-label> n4_av_pipeline
```

`n4_av_pipeline` is the production timing proof: actual completion callbacks,
final queue drain, four retained-image waits and unchanged 30 fps/8 MiB gates.
`n4_av` and `n4_profile` remain serialized diagnostics; do not relabel their
failed measurements. `n4_play` is the interactive Temple ROM.

Do not run asset-staging scripts concurrently: they replace shared
`build/n64/assets/t1` and `build/n64/fs/t1`. Avoid editing a shell script while
it is running. Use `bash scripts/...` for the Mac's Bash-compatible scripts.
The isolated CLI ares harness works; a failed UI tool or absent emulator
output alone is not evidence that Chris's desktop is locked.

## Private inputs and proof locations

The supplied ISO and audited extraction are immutable. Use private writable
play directories for native configuration, saves and logs. Keep game data,
ROMs, screenshots, traces, decompiler projects and original-derived output in
ignored `ref/`, `build/` and `local/`; never commit or upload them. Write new
engine code from observed behavior, never copied translated/decompiled code.
Do not publish releases, change PadMint, make purchases or message others.

| Private location | Purpose |
| --- | --- |
| `ref/montezuma-n64-handoff.zip` | Original private transfer archive |
| `ref/Montezuma's Return! (USA).iso` | Source ISO |
| `local/retail-us/DATA` | Audited extracted disc data |
| `build/n64/ref/temple-full-2` | Canonical native full Temple order/reference |
| `build/n64/ref/animation-temple-1` | Native animation observations used by later slices |
| `build/n64/campaign/final-n4-av` | Final timing/memory, AI WAVs, PNGs, hashes and verified ROM |
| `build/n64/campaign/undefined-death-temple` | Final combat/draw matrices and twelve death captures |
| `build/n64/campaign/final-sv05-pak` | Actual earned checkpoint, Pak and reboot evidence |
| `build/n64/campaign/final-sv05-controls` | Menu/restart and synthetic private-media failures |
| `build/n64/campaign/final-death-feathers` | Final particle regression |
| `build/n64/runs/final-n4-baseline` | Seven-ROM baseline and deterministic conversion |
| `build/n64/secondary` | Failed secondary runs and private core/log hash manifest |

ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Final AV ROM SHA-256:
`b479376b1d107b1a47811d3733c7c49216c515f333be2c093a940b9d093127ef`.
The verified ROM copy is `build/n64/campaign/final-n4-av/verified.z64`.

A fresh Mac needs the restore/setup procedure in N64_RESUME. The original
private ZIP may not contain later N4 observations/captures; do not assume
all paths above exist after restoration. Tracked scripts and the evidence
reports explain regeneration. The verified opening recording can regenerate
through `scripts/n64/factory_opening.sh`; the full Temple scripts prepare its
cache automatically. Custom full host feedback must include
`MR64_ENTITY_NAMES=SOUTHBRIDGE,NORTHBRIDGE`, or bridge telemetry is missing
and the route can time out at EXIT.

## Architecture and limits to preserve

The N64 port is a new portable C engine on libdragon/Tiny3D, not a MIPS build
of the translated Windows executable. Logical state and joint metadata stay
resident. Raw room/model/curve/sprite payloads follow the current room and
its direct portal neighbours. Temporary farther queries are bounded and
pruned after GPU completion. Collision frame and ordered candidate caches
preserve contact math/order; renderer matrix reuse has RSP fences and three
buffered viewport matrices. See [N64_RESIDENCY](N64_RESIDENCY.md).

Native AI navigation/orbits/role selection and Max strike contact/recoil
remain approximate. Portable determinism, native event ordering and native
joint/response comparisons are distinct claims; do not promise native-exact
pixels, trajectories, RNG or PCM identity. Keep simulator evidence and
physical-device evidence separate. Physical N64/controllers remain NOT RUN.

The final full-run average passes, but local performance does not uniformly
hold 30 fps: draw spike **69.658 ms**, sampled deadline backlog **14.552059 s**,
legacy object-walk average **37.731 ms**. GPU busy nanoseconds are not
established by ares's unsupported counter. See [profiling](N64_PROFILING.md).
Failed damage-transform, exact-joint and angle-cache optimizations were
removed; their attempts are recorded in the residency evidence.

Secondary compatibility is unresolved: final ParaLLEl has CPU/backend
exceptions, Mupen produces no retained frame, and no runnable official Mac
simple64 build was established. These are recorded checks, not passes.
See [secondary evidence](evidence/N4/secondary-final/RESULT.md) before retrying;
change backend/method rather than repeating the same failed configuration.

Whole-disc music fits 19,352,920/20,000,000 bytes; PCM effects fit
12,854,628/14,000,000. Other content allocations remain estimates, and N5 must
audit special MIDI effects/metadata and the assembled full-game cartridge.
Temple's success is not proof of a built full-game ROM.

## Continue after the next user instruction

If Chris explicitly authorizes N5, read the current state, create a fresh
`codex/n64-*` branch and start with the next level: establish its native
reference, convert `t2`, and add/verify the initial viewer before extending
its gameplay/progression. The first converter command, **only after that
authorization and environment setup**, is:

```sh
bash scripts/n64/assets.sh t2
```

Then follow the goal loop's implement/build/boot/render/play/evidence cycle
and merge coherent verified slices, keeping STATUS and N64_RESUME current.
N5 covers remaining levels/bonus rounds, menus, saves, progression and ending;
movies remain deferred work within that scope. PadMint/release work needs its
separate authorization. If the new request instead targets an N4 regression
or compatibility issue, work within that requested scope and preserve the
completed baseline above.
