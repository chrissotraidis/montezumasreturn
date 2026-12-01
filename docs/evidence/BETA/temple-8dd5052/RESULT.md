# Standalone Temple 84/84 on source `8dd5052`

Date: December 1, 2026. Branch `codex/n64-fz-compat` at `8dd5052`. Its game
code is `e02248a` (the FZ changes touch only the separate FZ toolchain build).
Built with the README's playtest settings:

```sh
export MR64_PLAYER_OPENING=1 MR64_TEMPLE_AUTHORED_CONTACTS=1
bash scripts/n64/demo.sh temple-8dd5052-01 rdp-compat
bash scripts/n64/temple_live_finish.sh build/n64/demo/temple-8dd5052-01 perfect-8dd5052-01 perfect
```

- `Temple-Demo.z64` SHA-256 `c84217b5d97ef87bbc43f2d0f3bfc273429661ae5da3e9ce69e3427c30d94cba`
- `Temple-Demo.n64` SHA-256 `116186a82ace768b32c66bfaa5ac0de0922b3122eb63c5136882f43af7a5c06e`

## Result (ares, standard SDK, Expansion Pak, SDL audio)

| Check | Result |
| --- | --- |
| Host route | 75,739 inputs; SEEYA with 61,450 stage points |
| Cartridge vs host | all 152 sampled states matched |
| Finish | SEEYA, **84/84 treasures**, one hat, 4,000 health points, **65,450 total** |
| Results and restart | the results tally matched; Play Again restarted Temple |
| Audio | 40,290,816 stereo frames; 0 clipped, 0 underruns, 0 mismatches in 30,720 audited samples |
| Whole route pacing | 251 one-second samples; mean 30.1 fps, minimum 17.65 fps |
| Slowest rooms (minimum / mean fps) | FLEX 17.65 / 27.8; AC 23.5 / 27.0; PLACE (Gog) 25.0 / 28.5; TOJAMES 26.0 / 29.8; SECROT 27.1 / 30.8 |

The route is the fixed-clock perfect controller, run on the cartridge as
ordinary pad input. The results scorecard image hash is `1068125b…f6`.
Private outputs are under `build/n64/campaign/perfect-8dd5052-01`.

## Still open for the standalone Temple gate

- An earlier save checked on a copy, with this exact ROM.
- A hands-on session with this ROM: strafe, look, punch and kick by a
  person, plus quit and cold-load in a desktop emulator.
- The 30 fps target: FLEX and AC still dip below it.
