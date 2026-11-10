# Original Temple bonus timeout and restart on iPhone and iPad Simulator

The normal ARM64 app opened the original **Bonus Round** from the campaign
map on an iPhone 17 Pro Simulator running iOS 26.5. The original U.S. V1.29W
ISO was imported through Files. The launch used no guest arguments and
replay was off.

This test used a disposable copy of the audited Temple completion save.
The original save was unchanged. Only byte `0x4c`, Temple's bonus state,
was changed from 0 to 1 in the test copy. This tests the unlocked round;
it does not test collecting all the treasures needed to earn access.

The app before the fix showed the original results when the 60-second timer
ran out, then restarted when the test tapped **No**. The retail confirmation
dialog polls its own cursor outside the ordinary menu's hover loop. The iOS
host now waits for that particular poll before forwarding the tap, so the
original dialog evaluates the touch position before confirming the choice.

On the fixed Simulator executable (`ef2234fc-60cd-3131-bb3a-5648352ed5e8`),
the original `BOUNCE` room began with 20 treasures and a timer of 59.967
seconds. After 3,237 consecutive campaign ticks and 59.812 wall seconds,
the timer reached zero and the original game entered its timeout state
with one life remaining. **No** returned to the original map. The full
trace had no additional round, and a screenshot shows the map after the tap.
The same session entered another round from the map. Its 3,393 ticks
ended in the same timeout. The screenshot shows that the gameplay pads are
hidden at the Restart prompt; tapping **Yes** started a new `BOUNCE` run
at tick 1 with a fresh 60-second timer and restored the gameplay pads.

The same executable ran the test in landscape on an 11-inch iPad Air (M4)
Simulator. The room timed out after 3,264 original ticks and 59.794 wall
seconds, with one life remaining. The Restart prompt stayed clear of the
gameplay pads, and tapping **No** returned to the original map without
starting another round.

The matching unsigned device SDK package passed package inspection
(`9729c179-14e2-3175-93b6-36c5a3d03919`). This does not validate a physical
device. The original test profile was restored after the run.

See the iPhone and iPad `temple-bonus` plans and `verify_bonus_round.py`
in `scripts/ios_ui`.
Private traces, app identities, screenshots, and the fixture audit are under
`build/mobile/current-clean-repro/current-bonus/`.
