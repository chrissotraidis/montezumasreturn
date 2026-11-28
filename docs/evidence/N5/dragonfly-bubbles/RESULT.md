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

## Converter checks for all three variants

Fresh scene-lighting conversion of the private water archive reached the following deferred products. The paths use zero-based object and child indices within each room.

| Level | Room paths and remaining factory products |
| --- | --- |
| WATER and WATERB | BMIKES/9/0 is BMlighter. WRITE/2/0 is BUBFACT. WRITE/3, /4, /5 and /6 are four separate FZONE factories. Each WRITE product is an intelligent actor with the bubble controller and abubble body. |
| WATERX | BMIKESX/7/0 is BMlighter. No WRITE bubble factory appears in this variant’s deferred list. |

The inspected BMlighter in WATER and WATERX has a zero production period and produces a noncolliding dummy body with a bmlight point-light child at intensity 1,500. The product declares no lifetime. Its spawn trigger, lifetime and light activation still need a native comparison. Passing this discovery step will expose any subsequent conversion requirements.

Particle admission now matches the exact room/object path. Previously, a supported particle could clear the diagnostic for another factory sharing its textual ID. A synthetic test exercises that collision and checks that the rejected product’s location, ID, controller and body reach the caller. Run the converter with `--level WATER.LEV --scene-lighting --room-lighting flat` and repeat for WATERB.LEV and WATERX.LEV. All three still stop explicitly at unsupported products. No playable Dragonfly cartridge is claimed.
