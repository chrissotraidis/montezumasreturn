# Earned native campaign: Temple to the Lair

On Apple M2 and macOS 27.2, the native ARM64 game ran the original U.S.
V1.29W campaign from a fresh Y profile. The fixtures sent ordinary keyboard
events and read the original engine's state. Replay was off. Each stage
was entered through the original campaign map.

| Stage | Original finish | Points on exit | Saved best score | Lives | Unlock index |
| --- | --- | ---: | ---: | ---: | --- |
| [Temple](../live-temple-route/RESULT.md) | SEEYA, tick 26,110 | 12,700 | 20,700 | 2 | 0 → 1 |
| [Cat Caves](../live-cat-caves/RESULT.md) | ENDIT, tick 33,808 | 37,400 | 48,400 | 3 | 1 → 2 |

Both original finish rows have `state=4` and `exit_flag=1`. The Cat
Caves run started with the exact file written by the Temple run. Its
saved time was 732 seconds. The Cat Caves respawn in Z worked, but
this run did not write the separate Boss Start record for that stage.

A third native process opened the unedited Cat Caves profile, pressed
Down from the Temple icon, and selected Level Start for the newly
unlocked Lair. The ordinary input route reached the fuse, crossed the
rotating bridge, and entered RETHALLT at tick 20,323 with three lives
and 9,200 points. The Lair run was stopped there and did not earn a
third unlock.

```sh
scripts/audit_campaign_playthrough.py --allow-prefix \
  build/native/temple-campaign-recheck build/native/cat-earned-complete-02
```

The audit returned two verified stages and `complete: false`. The
Lair prefix is in `build/native/lair-earned-bridge-01/`; its
`before.plr` is the original Cat Caves result. These private
outputs are intentionally excluded from Git.
