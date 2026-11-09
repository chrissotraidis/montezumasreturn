# Dragonfly Dungeon: original dive and air shaft

A native ARM64 macOS run on Apple M2, macOS 27.2 (26B123), used the
[pinned U.S. V1.29W disc](../../../INPUTS.md) and the original
`-wwater.wpr water` direct start. The feedback fixture sent only keys
at eight milliseconds per present; it did not use replay mode or
write game state. This tests the underwater opening separately from
the earned campaign.

The original fall passed from WENTER to HICHAIR, collected the five
opening pearls, and entered locomotion mode 2. In this mode Up and
Down change pitch; Ctrl propels the player. The input route took the
submerged opening into DRAIN, swam deeper to reach ARCH, braked and
turned upward below the air shaft, then entered BREATH and DOME.
The player's air returned to full at the DOME surface at tick 1,825.
All three lives remained, with 2,500 points and about 61% health.

```sh
scripts/verify_native_feedback.py build/native/dragonfly-drain-recheck \
  --route scripts/fixtures/dragonfly_drain.py --clock-step 8 --seconds 50 \
  --guest-args="-wwater.wpr water" --entity-ids="PLAYER" --close-on-stop
```

Private output: `build/native/dragonfly-drain-check/`. A separate
probe continued over the east bank to ZING and confirmed the original
launcher wall drives Max west at about 25 world units per second.
The disc pickup and level completion still need a played run.
