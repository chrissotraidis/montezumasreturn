# Earned native retail campaign

On Apple M2 and macOS 27.2, the native ARM64 game ran the original U.S.
V1.29W campaign from a fresh Y profile. The fixtures sent ordinary keyboard
events and read the original engine's state. Replay was off. Each stage
was entered through the original campaign map.

| Stage | Original finish | Points on exit | Saved best score | Lives | Unlock index |
| --- | --- | ---: | ---: | ---: | --- |
| [Temple](../live-temple-route/RESULT.md) | SEEYA, tick 26,110 | 12,700 | 20,700 | 2 | 0 → 1 |
| [Cat Caves](../live-cat-caves/RESULT.md) | ENDIT, tick 33,808 | 37,400 | 48,400 | 3 | 1 → 2 |
| [Lair of the Lavalord](../live-lair-route/RESULT.md) | UNDONE, tick 35,310 | 21,200 | 32,700 | 3 | 2 → 3 |
| [Dragonfly Dungeon](../live-dragonfly-route/RESULT.md) | WATEND, tick 42,496 | 31,000 | 34,000 | 1 | 3 → 4 |
| [Monkey Madness](../live-monkey-cannon/RESULT.md) | GONER, tick 33,325 | 15,600 | 16,100 | 1 | 4 → 5 |
| [Aztec Circus](../live-aztec-circus/RESULT.md) | ENDIT, tick 42,030 | 21,000 | 24,500 | 1 | 5 → 6 |
| [Spikes 'n' Skulls](../live-spikes-route/RESULT.md) | T2DOWN, tick 39,328 | 16,500 | 21,500 | 1 | 6 → 7 |
| [Rat Race](../live-rat-race/RESULT.md) | RATEND, tick 28,810 | 20,300 | 35,800 | 3 | 7 → 8 |

Each original finish row has `state=4` and `exit_flag=1`. The Cat
Caves run started with the exact file written by the Temple run. Its
saved time was 732 seconds. The Cat Caves respawn in Z worked, but
this run did not write the separate Boss Start record for that stage.

A third native process opened the unedited Cat Caves profile and
selected the newly unlocked Lair. It earned the original boss
checkpoint, beat Lavalord, and saved the third unlock with a time of
709 seconds. A fourth process opened that exact save and selected
Dragonfly Dungeon through the original map. It collected both discs
and installed them in their original sockets. Both sockets stayed set
through the original respawn. Max then rode the two lifts and reached
TSQUARE at tick 9,612 with two lives and 88% health. The complete
Dragonfly run collected both octopus keys, rode the six CIRCA spikes,
picked up the original extra life, and returned via VENT and BELLE.
It seated both keys, took the updraft, saved the original Boss Start,
defeated all nine dragonflies, and took the raised exit with 50% health.
The engine saved a time of 1,000 seconds and unlocked Monkey Madness.

The next process opened that exact save. Max earned all three
spearheads and both teeth, opened the original jaw, defeated Taylor,
and collected his gem before dropping into GONER. The stage saved a
716-second time and its original Boss Start, then unlocked Aztec
Circus. Its result has SHA-256
`25beffa9eac51bf4fd36290373837b92034ab05b173539d21baf8b105fda74e6`.

Aztec Circus opened from the unedited Monkey Madness result. The
original three hammer swings defeated King George. The run matched
the normal-layout rehearsal's finish tick and saved 731 seconds
and the original Boss Start. The game unlocked Spikes 'n' Skulls,
with save SHA-256
`f054e2d08f686df7c0630e8e44de32427d4ac5a732b50d4cf78d1f48145e86db`.

Spikes reopened that save from the map. The fixture sent the exact keyboard
transitions of the independently repeated normal route. The original engine
ran all 39,328 ticks, raised the door after all three skull defeats, saved
its Boss Start and 862-second time, and unlocked Rat Race. Save SHA-256:
`1b1c98fe87e4dad8bffa44b521f952cfdf00983964c3156963de23b5f4670d0f`.

Rat Race opened that exact save, crossed both moving flowers, and
defeated Boss Rat before dropping through the raised hatch. It finished at
the same tick as the normal-layout rehearsal, saved its Boss Start and
555-second time, and unlocked Halls of Montezuma. Save SHA-256:
`9bf9c8555d958aa65a627698c42c38c446967418675da3b297affbb6c3e719bb`.

```sh
scripts/audit_campaign_playthrough.py --allow-prefix \
  build/native/temple-campaign-recheck build/native/cat-earned-complete-02 \
  build/lair-upper-e-earned build/native/dragonfly-earned-finish-02 \
  build/native/monkey-earned-02 build/native/aztec-earned-01 \
  build/native/spikes-earned-01 build/native/rat-earned-01
```

The chain remains incomplete until all nine stages and the original
finale pass. Dragonfly's `before.plr` is the original Lair result.
Its saved result has SHA-256
`4658b13f92b0fdabd1ac13e8086e777f2eb97fff042bfcde6ab92ee101277441`.
These private outputs are intentionally excluded from Git.
