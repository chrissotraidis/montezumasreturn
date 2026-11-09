# Dragonfly Dungeon: GUN route and the east key

The normal US V1.29W `water` stage ran through the original underwater
`PLUNGE → PLDOWN → PL2DOWN → PL2UP → PLUP → GUN` route on ARM64 macOS.
In `GUN`, Max faced north before using the surface jump controls, then
stepped off the dry bank onto the lower ramp.

The original guard started pursuing Max before he surfaced. It hit the
movable block, which rolled downhill until the west wall stopped it.
Max pushed the block north into the bevel in that wall. The bevel
turned the block east and opened a gap behind it. Max pushed it uphill
to x 34.47, jumped on top, then jumped through the original hexagonal
opening and crossed into `JOINT`. The run reached `JOINT` with 26%
health and two lives. It then followed the dogleg into `NJ`, jumped its
entrance lip, and crossed all eleven original bumpers to reach the
high shelf at (41.46, 25.35, −67.81).

Private evidence: `build/native/dragonfly-gun-stock-04/{campaign.csv,entities.csv,keys.csv}`.
This used previously captured keyboard events through the normal
stock opening, then live directional and jump input from read-only
telemetry. The original stage did not use a replay or altered assets.

The reusable route in `scripts/fixtures/dragonfly_gun.py` exposes
`DragonflyGunRoute.gun_from_tsquare()` for an earned campaign run that
has returned with the west key. It stops at the high `NJ` shelf so a
caller can continue past the original guard.

A separate room diagnostic used the stock room geometry and actions
with an alternate GUN entry camera. Max crossed `JOINT → NJ → TOKEY1 →
STATUES` and collected the east `OCTKEY` at (102.24, 25.77, −83.90),
receiving the original 1,000-point award. The key closed the original
west door and woke both guards. This isolated pickup does not
establish a normal campaign return with the east key.

Private diagnostic: `build/native/dragonfly-gun-key-02/`.

The stock continuation stayed north from the last `NJ` bounce and
followed the far wall to avoid the shelf guard. It crossed `TOKEY1`,
collected the original east `OCTKEY`, and earned its 1,000 points.
The guards actively fought Max in the stock room. Both original
deaths reopened the west door; Max lost one life during the fight.
He jumped through the raised portal with the key and one life left.
In `NJ` he dropped into the pool, swam beneath the southern edge
of the return bumper, surfaced, and jumped onto it. Its original
launch put him above the south ledge. A final jump through the raised
portal returned to `JOINT` with 60% health and 19,500 points.

Private evidence: `build/native/dragonfly-gun-stock-05/` (east key and
guards) and `build/native/dragonfly-gun-stock-06/` (east key back to
`JOINT`). The stock game retained the original key through the guard
respawn. This run had two lives entering the fight and does not
establish that the same approach works with one life.

`DragonflyEastRoute` in `scripts/fixtures/dragonfly_east.py` continues
the GUN route around the shelf guard and through the original east
key pickup. It also provides the raised west portal jump once both
guards have reopened the door.

From `JOINT`, Max followed the dogleg into `CIRCA`, jumped sideways
out of the pool, and took the sloped bumper to the middle slab. He
rode the original `SPIKE3 → SPIKE2 → SPIKE1 → SPIKE0 → SPIKE5 →
SPIKE4` platforms and jumped to the high shelf. A stop near the west
end of the shelf let `MIKE1` catch Max and knock him into the pool.
He climbed again, ran continuously along the north edge to x 51.9,
then turned toward the raised door and jumped into `SNICK` without
taking damage on that crossing.

Both `SNICK` bananas restored a total of 50 percentage points of
health. In `VENT`, Max sidestepped the guard, jumped onto `VENTOR`,
and touched the south button to raise the platform. He went back
around its east side, swam under it into `BELLE`, surfaced in
`DELUXE`, then jumped into `TSQUARE`. The original stock run reached
`TSQUARE` at tick 27723 with one life, 59% health, 19,500 points, and
the original replay flag off. This was a stock stage launch using
captured and live directional, swim, and jump input; it did not
load an earned campaign profile or finish the stage.

Private evidence: `build/native/dragonfly-gun-stock-08/` (initial
platform ascent), `build/native/dragonfly-gun-stock-09/{campaign.csv,entities.csv,keys.csv}`
(full east return), and
`local/resources/dragonfly-east/live-stock-09/controller.log`
(input checkpoints). `DragonflyEastReturnRoute.return_east_to_tsquare()`
in `scripts/fixtures/dragonfly_east_return.py` combines these moves
from `TOKEY1` after the guard door.
