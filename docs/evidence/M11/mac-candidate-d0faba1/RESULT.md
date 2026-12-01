# Native macOS candidate `d0faba1`: clean build, live app and campaign replay

Date: December 1, 2026. Candidate: `main` at `d0faba1`, built in a fresh
worktree on Apple Silicon, macOS 27.2, with the pinned toolkit `05392eff`
and the private U.S. V1.29W disc extraction. Game-bearing outputs, traces and
captures stay under the ignored `build/native/` directory.

## Build

`./scripts/build_native.sh` completed in 4 minutes 47 seconds.
`codesign --verify --strict` passed for `MontezumaReturn.app`.

- App executable SHA-256: `ad7890b17af765e796c99cde5fa36f6bf8bf832a1d205d5f1a699555c535fd30`
- Executable UUID: `5B638D35-176C-388D-A31F-F620B71F6FC4`

Rebuilding with the headless audio fix below left this executable byte for
byte unchanged. The fix affects only the headless test host.

## Automated checks

- `./scripts/verify_temple.py build/native/temple-check` passed: 991
  original ticks, 1.089 rad of turning, 2.619 units of planar movement, a
  0.728-unit jump and a restart to the opening spawn. The live clock advanced
  4.480 game seconds in 4.480 wall seconds at 46.7 updates/s, and the guest
  answered close with its retail exit status 2.
- `./scripts/verify_native_profile.py build/native/profile-check` created and
  reopened a new player through the original menus. The 2,434-byte profile
  (SHA-256 `a44c9974…2d48`) matches earlier fresh profiles byte for byte.

## The real app with a fresh play directory

The windowed app ran from `scripts/run_native.py` with a fresh copy of the
disc data as its play directory and an empty profile directory. Input was
ordinary Cocoa clicks and keys from the computer-use tool:

- the title art appeared, and the original name prompt created player ODEX,
  shown with a **Saved** notice;
- the campaign map, the Temple menu and **Level Start** worked with the
  keyboard, and the Temple opening played;
- in Temple the original HUD, frame and lighting drew correctly, the arrow
  keys walked and turned Max, and Escape opened the original Pause menu;
- audio ran at 48 kHz stereo on the device, with 7,750 sink pulls, 0 late and
  0 starved, and two audio streams played;
- Cmd-Q closed the game with retail status 2. A relaunch with the same
  directories went straight to ODEX's campaign map. The 2,434-byte save file
  was intact, and the disc image was unmounted afterward.

The original `errfile.txt` listed the retail game's usual missing optional
files. Synthetic input dropped the first typed letter while the window took
focus, which is why the name is ODEX.

## Continuous campaign replay

Host and input code changed after the [November 9 campaign](../../M7/campaign-chain/RESULT.md),
so the campaign was replayed on this candidate.

**The documented routes.** Temple, Cat Caves and Lair finished with saves
byte-identical to the references and the same finish ticks (26,110, 33,808,
35,310). Dragonfly diverged. The reference used a private controller with
two manual pauses. The reusable route pressed Up five ticks later in VENT, at
tick 28,523 instead of 28,518; the game state was identical up to that
point. That changed the boss approach.

**A test-harness defect.** Replaying the reference's exact Dragonfly key trace
then stopped at tick 33,025. The original game called its own
`graceful_exit`, "increase MAX_SOUNDS", and returned 0. The game state was
identical to the reference throughout. The headless host rendered audio to
match the wall clock, while the game ran on the pinned 8 ms test clock. This
machine's harness ran about 7.7 times faster than in the November 9 runs
(101,024 frames in 69 s, against 166,280 in 880 s). Sounds therefore lasted
about that much longer in game time and filled the original's sound table.
The shipped app runs in real time, as the live clock check above shows, so
this was a harness problem only.

`port/overlays/headless-pinned-audio.patch` makes headless audio follow the pinned
guest clock on pinned runs. While the guest is blocked it may lead by at most
0.25 s, so movie playback cannot deadlock. With the patch, the exact
Dragonfly replay reached WATEND, and the save matched the reference byte for
byte.
The iOS Simulator campaign test already solves the same problem in
`port/ios/campaign-test.patch` (`MONTE_CAMPAIGN_AUDIO_CLOCK`). The new patch
brings that behavior to the desktop headless host, so `build_native.sh`
applies it only to desktop builds.

**Exact-input replay of all nine stages.** `scripts/fixtures/replay_keys.py`
replays a recorded `keys.csv` tick by tick. Each stage resumed the previous
stage's new save and used the reference run's own menu script. For example,
for Cat Caves:

```sh
MONTE_REPLAY_KEYS=REFERENCE/keys.csv MONTE_ENTITY_ANONYMOUS_ROOM=BUNCHALZ,BLOWHALZ,BALLY \
scripts/verify_native_feedback.py build/native/campaign-replay/cat \
  --resume-profile build/native/campaign-replay/temple/profile \
  --menu REFERENCE/menu.keys --route scripts/fixtures/replay_keys.py \
  --clock-step 8 --seconds 860 --entity-ids=PLAYER
```

Halls added `--fmv` to keep the retail movie settings.

| Stage | Ticks | Rows differing from reference | Finish | Save vs reference |
| --- | ---: | ---: | --- | --- |
| Temple | 26,110 | 0 | SEEYA, 12,700 points | identical (`d6871b2d…`) |
| Cat Caves | 33,808 | 0 | ENDIT, 37,400 | identical (`7d3825e4…`) |
| Lair of the Lavalord | 35,310 | 0 | UNDONE, 21,200 | identical (`6858e71a…`) |
| Dragonfly Dungeon | 42,496 | 0 | WATEND, 31,000 | identical (`4658b13f…`) |
| Monkey Madness | 33,325 | 0 | GONER, 15,600 | identical (`25beffa9…`) |
| Aztec Circus | 42,030 | 0 | ENDIT, 21,000 | identical (`f054e2d0…`) |
| Spikes 'n' Skulls | 39,328 | 0 | T2DOWN, 16,500 | identical (`1b1c98fe…`) |
| Rat Race | 28,810 | 0 | RATEND, 20,300 | identical (`9bf9c855…`) |
| Halls of Montezuma | 32,331 | 0 | WSTART, 31,500 | identical (`bff0ab2a…`) |

Each finish row has `state=4` and `exit_flag=1`. The rows were compared on
every column the reference recorded except host time; the candidate adds two
enemy-count columns. Halls opened and closed all 1,530 frames of
`FINAL.SMK`. `scripts/audit_campaign_playthrough.py` returned
`complete: true`: nine main stages, 313,548 gameplay ticks, 279,200 saved
points and 6,403 saved seconds (1:46:43), matching the reference finale.

## Open

- The owner's personal Mac playtest is deferred, as the handoff asks.
- This replay proves the candidate reproduces the verified campaign tick for
  tick. It is not a new route played by a person.
- The reusable Dragonfly route needs its VENT timing re-tuned before it can
  finish unaided again.
