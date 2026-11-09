# Monkey Madness: entry and first climb

On Apple M2 with macOS 27.2 (26B123), a native diagnostic used the
[pinned U.S. retail disc](../../../INPUTS.md) and its original
`-wplatter.wpr platter` start. It sent ordinary keys at eight
milliseconds per present, with replay off and no gameplay state
injection. No campaign unlock was earned.

The player fell into APE and jumped through the openings into TOAPE
and APEFACE. The lower floor is slightly below the first portal's
threshold; walking straight into it stops at the lip. From APEFACE
the player took the east entrance to FIRSTUP and jumped between five
alternating ledges. The player entered PLATRO at tick 1,718, at
height −2.376, with three lives and 1,500 points from three pearls.

The [original PC walkthrough](https://www.youtube.com/watch?v=EM6wKqZdHww&t=52s)
shows the alternating ledges. The landed positions above came from
the native retail run.

```sh
scripts/verify_native_feedback.py build/native/monkey-opening-recheck \
  --route scripts/fixtures/monkey_opening.py --clock-step 8 --seconds 45 \
  --guest-args="-wplatter.wpr platter" --entity-ids=PLAYER --close-on-stop
```

Private output: `build/native/monkey-opening-check/`.

The longer run boarded the original right float at its west
turnaround. Each of the four narrow crossbeams blocks the player
at deck height. The route jumped onto a beam, waited for the
eastbound float below, and stepped back onto it. The final jump
reached HUBEAST at tick 6,996 with three lives, seven pearls and
3,500 points. The normal route beyond that doorway is in progress.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO \
scripts/verify_native_feedback.py build/native/monkey-platro-recheck \
  --route scripts/fixtures/monkey_platro.py --clock-step 8 --seconds 70 \
  --guest-args="-wplatter.wpr platter" --entity-ids=PLAYER --close-on-stop
```

Private output: `build/native/monkey-platro-check/`.
