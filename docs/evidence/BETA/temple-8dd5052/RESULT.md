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

## An earlier save, on a copy

The previous-save probe (`n4_previous_pak.z64`) was built from this demo's
files, plus the expected payload of a save written by the earlier delivered
Temple ROM, which uses fingerprint `dcf7a515`. It ran in ares against a
fresh copy of that ROM's 32 KiB Controller Pak (seed SHA-256 `91d9184d…`).
The current code loaded the note through the ordinary Pak backend:
`MR64 previous Temple generation=1 bytes=12812 stage=3.824005 room=CANNY lives=3`,
then `MR64 DONE ok previous Temple Pak exact payload`. Reserializing matched
all 12,812 bytes except the fingerprint and its checksum. The Pak copy was
byte-identical afterward. Private outputs are under `build/n64/previous-pak-8dd5052`.

## Interactive session in Gopher64

The same `Temple-Demo.z64` ran in a locally built Gopher64 v1.2.2
(portable profile; keyboard mapped to the N64 pad, with A on N and B on M).
Input was ordinary Cocoa key presses from the computer-use tool, not a
person. The ROM's own input log recorded every action:

| Action | Logged input bits |
| --- | --- |
| Walk / turn | `0001` forward, `0004` left |
| Jump (A) | `0010`, then `sfx reason=jump` |
| Punch (Z) / kick (B) | `0020` / `0040`, then `sfx reason=strike` (WHOOSH) |
| Glance up / down (C-up / C-down) | `0080` / `0100` |
| Strafe left / right (C-left / C-right) | `0200` / `0400` |

Start opened the Pause panel. Save Game wrote
`pak saved slot=A generation=1 bytes=12816 pages=51 crc=d8fa47e3`, and
Gopher64 flushed its 128 KiB Pak file. Closing the window ended the process.
A fresh Gopher64 process showed the title. Start → Load Game →
`pak loaded slot=A generation=1 bytes=12816 crc=d8fa47e3` returned to NGCAVE
at the saved position (x −16.46, z 171.74), and Max walked again. The game
held 31 fps in these rooms. The pause screen and HUD drew correctly.

## Still open for the standalone Temple gate

## Release Temple ROM from `1b59f2f`

`1b59f2f` moved the FZ-only RSP wake-up onto an existing source line. The
standard build's only code change is one assertion line-number constant.
Rebuilt with `demo.sh temple-release-02 rdp-compat`:

- `Temple-Demo.z64` SHA-256 `6888611b91636d44d6c5b79480ebb89adbaed07d283cb50e1f4c5b49c0f9e382`
- `Temple-Demo.n64` SHA-256 `f294c7f4f94d48758471b3d103a74102d88d7f806c76222b1dc45f57447d0fe8`

This ROM repeated the perfect route in ares with identical results: 75,739
inputs, 152 matched states, SEEYA, 84/84, 65,450 total, Play Again, the same
scorecard hash `1068125b…f6`, and 40,290,816 stereo frames with 0 clipped
samples and 0 underruns.

## Still open for the standalone Temple gate (release ROM)

- A session played by a person, which is the owner's playtest.
- The 30 fps target: FLEX and AC still dip below it.
