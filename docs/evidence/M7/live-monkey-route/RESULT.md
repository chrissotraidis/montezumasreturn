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
