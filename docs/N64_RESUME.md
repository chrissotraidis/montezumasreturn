# N64 resume plan

Paused on 2026-11-17 at Chris's request, partway through N4 of
[the N64 goal loop](N64_GOAL_LOOP.md). N0–N3 pass and are merged. The goal
(N0–N4, Temple playable start to finish in ares) is unchanged, and so are the
accepted decisions: Expansion Pak required, ares primary, simple64 and
RetroArch ParaLLEl checked at N2 and N4, movies deferred, milestone PRs merged
to `main` when checks pass.

## Where it stopped

Branch `codex/n64-n4-route` (pushed, not yet merged) carries the rest of the
Temple route in the host simulator. `fixtures.temple_n64` now finishes
Temple and falls into SEEYA after 26,384 ticks with 10,200 points. The
native reference run (`build/n64/ref/temple-full-2`) reaches SEEYA at tick
26,097 with 12,700 points.

The branch adds:

- per-instance room masks from `objects.bin` (ADDITIONAL_ACTIVE_ROOMS), so
  bodies run whenever any room in their mask is seen;
- walkers that run only in seen rooms, lurk after `NUM_BITES_HI` bites and
  close in at `min(walk, run)`;
- `actors.bin` format `MR64AC02` (80-byte actors, plus pickups and ropes);
- ropes: capture, climb at 3.33 units/s, inverted turn keys, jump release
  with a 3.8 units/s push, and a `locomotion` campaign column;
- drum skins (`NEWDRUM*` textures, `TRI_DRUM`) bouncing Max at 15 units/s,
  as measured natively;
- `GAME BOSS_SAVE` checkpoints, controller `WAKE_UP` messages (wakes Gog),
  skipping disabled force zones, and wall touch plates;
- the `temple_n64` route methods for the cavern skulls, Waterway floats, the
  high bridge hammer and the finish after Gog.

## Resume steps, in order

1. Run `bash scripts/n64/doctor.sh` and `bash scripts/n64/check.sh`
   (about 3.5 minutes). Then open the PR for `codex/n64-n4-route` and merge
   it when checks pass. The pause log is `build/n64/check-pause.log`.
2. Close the score gap: compile pickups inside sub-objects (SNKPEARL and
   others; `mr64events.py` only compiles `parent < 0`), and handle the
   SEEYA game ender (a bare `TYPE GAME` action) as a level-complete event.
   Compare the event order (rooms, score changes, kills, exit) with
   `temple-full-2` until the score is 12,700.
3. Move actors, portals, pickups, ropes and checkpoints into the ROM's
   `n4_walk` path: load `actors.bin` and `portals.bin`, draw enemies and
   pickups.
4. Decide how to prove the run in ares. First try replaying the simulator's
   inputs (`fb-temple_n64.bin`, MR64RP01) open loop, which needs identical
   math on host and ROM (`fm_sinf` equivalents, `-ffp-contract=off`). If
   the runs drift, use in-ROM closed-loop control or segment checks.
5. The rest of N4: KIP animation; impact and surface damage (MONTE.SAT),
   death, hats and respawn; the HUD; sound (wav64) and music (XMIDI);
   Controller Pak saves; the ares completion capture; the secondary
   emulators (ParaLLEl-N64 showed banded images, Mupen64Plus-Next showed
   nothing, simple64 has no Mac build).
6. Write `docs/evidence/N4`, update TEST_MATRIX and STATUS, document ropes,
   drums, room masks, wake and boss save in N64_PHYSICS and N64_ACTORS, then
   run the completion audit.

## Useful commands

Simulator run of the N64 route (from `scripts/`):

```sh
MR64_ENTITY_NAMES=SOUTHBRIDGE,NORTHBRIDGE python3 ../n64/tools/sim_feedback.py \
  fixtures.temple_n64 ../build/n64/fb-temple_n64.bin \
  --trace ../build/n64/fb-temple_n64.csv --entities /tmp/ents.csv \
  --dt-from ../build/n64/ref/temple-complete-1/campaign.csv
```

Re-converting Temple: move the old output first, because the converter refuses
a stale folder: `mv build/n64/assets/t1 build/n64/trash/t1-$(date +%s)`, then
`bash scripts/n64/assets.sh t1`.

Native reference runs need `--entity-ids` to include every ID the fixture
fights or watches. `temple-full-2` used
`MONTE_ENTITY_ANONYMOUS_ROOM=JEFFER,EXIT,PLACE,TOJAG`,
`--entity-ids 'PLAYER,EAGLEX*,WATGEO,GOG,JEFFRAT,SOUTHBRIDGE,NORTHBRIDGE,DRUMRAT'`,
`--clock-step 8`, `--seconds 400` and `scripts/fixtures/temple_complete.py`.

Run the `scripts/n64` scripts with `bash`; `env.sh` is bash-only.

The rules hold: game data, ROMs, traces and decompiler output stay in
`build/` and `local/`; engine code is written from observed behavior.
