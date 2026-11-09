# Cat Caves: first key, blade door, and main door socket

Native ARM64 macOS ran the normal, unmodified Cat Caves map from the pinned
[retail disc](../../../INPUTS.md). The game was started directly with its
original `-wrec.wpr rec` command line. A private driver fed ordinary keyboard
events based on the game's read-only telemetry. There was no replay mode or
game state injection. This was a level diagnostic; it did not earn a campaign
unlock or complete Cat Caves.

The route landed in `DWAYZ`, defeated `LTTONY` for 4,000 points, crossed the
two moving platforms in `BLOWHALZ`, triggered and climbed all five falling
stalactites in `STALFALZ`, followed the narrow `CURVCAVZ` ramp, and used the
`CKWHALLZ` bumper to enter `RPPUSHZ`. It then defeated `RPKING`, collected
the key it dropped, and crossed back through the blade door into `CKWHALLZ`.

The original enemy kill raised the score from 4,000 to 6,500. The active
key became inactive on the tick that raised the score to 6,600 and disabled
`CRUNCH`. Both blade objects moved two world units apart from their closed
positions. The short route reached `CKWHALLZ` at tick 7,005 with all three lives.

```sh
scripts/verify_native_feedback.py build/native/cat-first-key \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 55 \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*' \
  --route scripts/fixtures/cat_caves.py
```

Private evidence from the command above:
`build/native/cat-first-key/{report.json,keys.csv,campaign.csv,entities.csv}`.

The longer route brings the key back across both wind platforms to the
original `DWAYZ` socket near x 153.40. At tick 10,027 `ZONE0` stopped accepting
the key and the installed `KEY0` appeared; at tick 10,088 the matching
`DOOR0` stopped blocking. The other two locks stayed active. The controller
finished in `DWAYZ` at tick 10,341 with all three lives and 6,600 points.
The remaining two keys, the open main doorway, and the Jaguars still need
an input run.

```sh
MONTE_ENTITY_ANONYMOUS_ROOM=BLOWHALZ \
scripts/verify_native_feedback.py build/native/cat-main-socket \
  --guest-args='-wrec.wpr rec' --clock-step 8 --seconds 80 \
  --entity-ids='PLAYER,LTTONY,RPKING,CRUNCH,BLADES,KEY*,DOOR*,ZONE*' \
  --route scripts/fixtures/cat_caves_socket.py
```

The environment flag adds anonymous moving platforms to the read-only
trace. The route sends only keyboard events. Private evidence is in
`build/native/cat-main-socket/{report.json,keys.csv,campaign.csv,entities.csv}`.
