# Native Lair of the Lavalord opening

The native headless host started the normal U.S. retail `UN.LEV` directly.
The fixture supplies only original keyboard input and reads the resulting
player and bouncer telemetry. It does not change the level, inventory,
physics, or actor state. This direct start exercises the original gameplay
from `ASTARTT` with campaign mode off.

```sh
scripts/verify_native_feedback.py build/lair-opening-recheck \
  --route scripts/fixtures/lair.py --guest-args='-wun.wpr un' \
  --clock-step 8 --entity-ids='PLAYER,BOUNCEA,BOUNCEB' --seconds 27
```

The player crossed the first bouncer, rode both lifts in `STBASK2T`,
jumped back to the upper hallway, and touched the switch. The original
engine disabled `BOUNCEA` and enabled `BOUNCEB`. The powered plate then
launched the player onto the upper ledge at y `29.62`, where the player
collected two pearls. The route continued through `STBHAL2T`, dropped
from the upper bridge approach in `BEGINT`, and climbed the west slope.
The final jump collected the original fuse and awarded 100 points. At
tick 3,666 the game reported 1,100 points, 58.0% health and all three
lives. An additional trace with `MONTE_ENTITY_ANONYMOUS_ROOM=BEGINT`
showed the fuse placement disappear at the pickup. The native host
reported no undeliverable calls.

Private evidence: `build/lair-verified-b/{report.json,campaign.csv,entities.csv,keys.csv,run.log}`
and the anonymous entity trace in `build/lair-fuse-b/entities.csv`.
This run stops before returning the fuse to its socket, opening the bridge,
or finishing the stage.
