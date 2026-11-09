# Earned native campaign: Temple to Dragonfly Dungeon

On Apple M2 and macOS 27.2, the native ARM64 game ran the original U.S.
V1.29W campaign from a fresh Y profile. The fixtures sent ordinary keyboard
events and read the original engine's state. Replay was off. Each stage
was entered through the original campaign map.

| Stage | Original finish | Points on exit | Saved best score | Lives | Unlock index |
| --- | --- | ---: | ---: | ---: | --- |
| [Temple](../live-temple-route/RESULT.md) | SEEYA, tick 26,110 | 12,700 | 20,700 | 2 | 0 → 1 |
| [Cat Caves](../live-cat-caves/RESULT.md) | ENDIT, tick 33,808 | 37,400 | 48,400 | 3 | 1 → 2 |
| [Lair of the Lavalord](../live-lair-route/RESULT.md) | UNDONE, tick 35,310 | 21,200 | 32,700 | 3 | 2 → 3 |

All three original finish rows have `state=4` and `exit_flag=1`. The Cat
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
TSQUARE at tick 9,612 with two lives and 88% health.

```sh
scripts/audit_campaign_playthrough.py --allow-prefix \
  build/native/temple-campaign-recheck build/native/cat-earned-complete-02 \
  build/lair-upper-e-earned
```

The audit returned three verified stages and `complete: false`. The
Dragonfly prefix is in `build/native/dragonfly-earned-west-key-06/`;
its `before.plr` is the original Lair result. These private outputs
are intentionally excluded from Git.
