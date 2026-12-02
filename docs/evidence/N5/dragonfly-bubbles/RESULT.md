# WRITE bubble production on the native route

The subsequent [full WATER cartridge](../dragonfly-water/RESULT.md) reached the WRITE bridge, with five periodic bubble emitters and detached boss lights. The converter blockers below describe the earlier native-evidence checkpoint.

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

## Native boss light after BIGMIKE’s defeat

The original WATERX boss-entry layout was run from DROPITX with ordinary movement and combat. BIGMIKE’s health first fell below zero on tick 875 at 16.968 seconds. A single named BMLIGHT child first appeared on tick 917 at 17.976 seconds, 1.008 seconds later. Its update-active flag was zero on its birth tick and one on tick 918. The producing factory and BIGMIKE were last present on tick 945. The light child remained in the original object list on all 9,966 ticks from 917 through the WATENDX exit at tick 10,882. It retained one address and one world position, (−21.2330, 8.2033, −56.7308), for at least 182.226 seconds of stage time. The update-active flag fell while Max was away and rose again on his return. Max defeated the swarm and exited at 200.202 seconds with two lives and 2,500 points.

In WATER, WATERB and WATERX, BIGMIKE’s authored death actions request production after one second and request a light intensity fraction of zero after 1.25 seconds with a one-second transition. The trace proves the light child's creation, position and survival after its producer disappears. It does not sample intensity or identify the anonymous carrier by parent pointer. A cartridge implementation must distinguish fading from deletion. The next native comparison should record the child’s intensity fraction across the fade, and repeat in the earned WATER boss room before attributing this result to the default campaign.

Repeat with a fresh ignored output directory:

```sh
MONTE_ENTITY_FACTORY_STATE=1 MONTE_ENTITY_WORLD_FRAME=1 MONTE_ENTITY_ANONYMOUS_ROOM=BMIKESX \
  python3 scripts/verify_native_feedback.py build/native/dragonfly-bmlighter-recheck \
    --route scripts/fixtures/dragonfly_boss.py --clock-step 8 --seconds 150 \
    --guest-args='-wwater.wpr waterx' --frame-every 10000 \
    --entity-ids='PLAYER,BIGMIKE,MMIKE*,LMIKE*,WEXIT,OPENWATER,BMLIGHT*'
```

Private evidence is in `build/native/dragonfly-bmlighter` in the campaign-links worktree. Join the campaign and entity CSVs on level and tick. Later levels restart tick numbering. The recorded run also passed the boss fixture’s exit and nine-enemy verifier directly on those CSVs. An extra `--accept-level-exit waterx` on that first invocation returned failure after the native process advanced to the bonus stage. That option checks the last row across levels. The command above uses the fixture’s own WATERX exit check.

### Camera-facing particle draws

The renderer used to construct a scaled yaw/pitch transform for every drawn
particle, then overwrite it for camera-facing sprites inside a debug assertion.
That also made the camera-facing calculation depend on assertion settings.
The draw now uses the camera-facing transform directly for valid sprites.
Ordinary 3D particles retain their physical yaw, pitch and per-axis scale.

The normal Cat Caves assets contain two sprite emitters and Dragonfly contains
five. A host comparison of the old and new draw calculations exercised both
sprite and physical frames at 480 camera directions. All 960 transforms
matched byte for byte, including in the new assertion-disabled path. Each
valid sprite skipped four trigonometric evaluations. The continuous-particle
host test passed and the assembled campaign built. Two cartridge builds
replay the same earned 133-input WRITE interval with identical 161-file
filesystems. Android image and timing comparisons are pending.

On virtual Android, both versions reproduced all 134 host states surrounding
the 133 recorded inputs in WRITE. All four captured gameplay images matched
each other pixel for pixel. Across the 67 draws, measured draw time fell from
506,771 to 494,725 microseconds. Total elapsed time fell from 5.092 to
5.080 seconds in this pair.
