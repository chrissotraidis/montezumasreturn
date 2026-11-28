# WRITE bubble production on the native route

Run the native WRITE disc route with a fresh private play directory and
`MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE MONTE_ENTITY_FACTORY_STATE=1`.
Use `scripts/verify_native_feedback.py` with
`--route scripts/fixtures/dragonfly_write.py --clock-step 8 --seconds 87
--guest-args="-wwater.wpr water" --entity-ids="PLAYER,FBZOO,FZONE,BUBFACT,BOBBLES"
--close-on-stop`. Measure the CSVs with `n64/tools/check_dragonfly_bubbles.py`.

In `build/dragonfly-bubble-01`, the native player disabled the WRITE current,
collected the second disc and returned to TOWRITE at tick 4,898. Five
factory objects had periods of 4, 5, 6, 8 and 9 seconds. The census found
26 births, all with initial velocity (0, 2, 0), and up to 16 simultaneous
products. Twenty-four products accumulated 14.9–15.1 seconds of active
updates. Hidden products can stay allocated across a longer span of stage
time. The other two accumulated about 10 and 11 active seconds in this
trace. Sixteen observed slots is a lower bound. A single fixture does not
establish a capacity limit.

WATER and WATERB still require the bubble controller and the BMIKES light
factory. The native route provides the active/inactive clock and initial
velocity reference for their cartridge checks.
