# Rat Race: normal route to the original lift

Native ARM64 macOS ran the original U.S. retail `CHRIST` map from its
normal `WELCOME` start. The controller supplied ordinary movement and
jump keys. It jumped past the opening guards onto the east ramp, crossed
the two low entrances, and used the three ramps in `F` to enter `FLEFT`.

In `DROPS`, the controller read the positions of the four panels on each
original leaf and jumped to the next leaf before the panels folded. The
last jump reached the high east walkway. The player crossed `TOVAT` and
entered `VATOR` at tick 2,748 with 70% health and all three lives. The
native host reported no undeliverable calls.

```sh
scripts/verify_native_feedback.py build/rat-opening-recheck \
  --route scripts/fixtures/rat_opening.py --guest-args='-wchrist.wpr christ' \
  --clock-step 8 --entity-ids='PLAYER,LEAF*' --seconds 40 --close-on-stop
```

Private evidence: `build/rat-opening-recheck/`. This direct normal-map run
ends at the lift room and does not record a campaign result or unlock.
