# Temple route after Waterway

This route is derived from the U.S. V1.29W `T1.LEV`, the rooms' RAT
placement files, and the OAT behavior files in the player's `t1.wpr`.
It describes the original scene and triggers. The exact live traversal
and jump timing still need a complete capture. Coordinates below are
world X, Y, Z, computed by adding the LEV room translation to each local
placement. Use them as landmarks, not fixed player targets.

1. **Waterway:** Follow the plank and floating blocks toward decreasing
   Z along X ≈ -55.57. The plank is near Z -45.75, and the two blocks near
   Z -49.55 and -54.61. Fight George near (-56.15, -52.23, -62.66). The
   `WATGEO` death action starts the four `WATOUT` bar paths at the side
   exits. Until this happens, the side gates are obstructed.
2. **Side ramps and plates:** From Waterway, the branches are DLEFT at
   lower X and DRIGHT at higher X, followed by UPLEFT and UPRIGHT.
   The lower branch ramps are near (-65.85, -50.49, -70.30) and
   (-45.35, -50.49, -70.27). The upper pressure plates are centered near
   (-59.47, -51.75, -82.31) and (-51.88, -51.75, -82.31). They activate
   their named obstacles and bars across the branches; the plate actions
   reverse the named paths after 17 seconds. Aim for the central opening
   between the side rooms and the visible torch at X -55.72, Z -80.78.
3. **Bridge:** Follow its central strip at X ≈ -55.72 toward decreasing
   Z. The hammer swings near Z -108.66, close to the exit. The bananas
   next to it are optional pickups. Continue into the room named EXIT
   past Z ≈ -111.52.
4. **Exit rope and pillars:** The entrance shuts behind you. The climbable
   rope is at X -55.71, Z -123.08, from Y -46.29 to -31.71. Its capture
   radius is 0.5 world units. The tops of the two trigger pillars are
   near (-48.89, -34.8, -133.22) and (-62.55, -34.8, -128.10). Touching
   their top zones sinks the pillars and raises the separate bridge links.
   The west doorway leads into DRUM. Bounce across all three drums,
   land on the west rim, then follow the high walkway back to EXIT.
   Jump east onto the west pillar. On the east side, JEFFER has a lift
   platter and a rotating platform leading back to the other pillar.
   At the rope, jump inward to grab it, climb, orbit to face increasing
   Z, and press Ctrl to dismount onto the high starting pad.
   The links are centered on X -55.56 near Z -132.98 and -127.15.
   Crossing toward decreasing Z reaches TOJAG past Z ≈ -146.42, then
   turning toward decreasing X enters PLACE.
5. **Gog:** Cross the center of PLACE, near X -80.95, Z -165.29, to
   activate the real boss checkpoint. Touch the shiny button near
   (-82.99, -35.39, -165.42) from its exposed +X face. It closes the
   entrance, lowers the bars, and wakes Gog after about three seconds.
   Gog starts around (-90.00, -33.11, -165.43). The retail boss config
   specifies ten health, disables his jump and kick evasion, and gives
   him several melee attacks. Try a close jump-kick (Left Control and
   Space), back away with Down, and repeat. That combat tactic is from
   a [first-hand PC boss guide](https://gamefaqs.gamespot.com/pc/197982-montezumas-return/faqs/58822)
   for an older release; the retail health and gate behavior come from
   `BIGGLEN.OAT`, `BGLEN.OAT` and `PLGO.OAT`.
6. **Complete the level:** Gog's death awards 5,000 points, opens the
   west door, lights the exit, and clears the ENDMASK. The original asset
   has no required key pickup here. Continue toward decreasing X through
   TREASURE to SEEYA. Drop into the end zone between X -123.97 and
   -115.13, Y -78.94 and -57.35, and Z -167.29 and -164.58. Collecting
   every treasure is for bonus round entry, not for the end-zone trigger.

The [Temple PC speedrun video](https://www.speedrun.com/monte/runs/8yv23o8m)
is a separate navigation reference. The shipped `t1.rec` run ends earlier
in Waterway and cannot by itself verify these later gates.
