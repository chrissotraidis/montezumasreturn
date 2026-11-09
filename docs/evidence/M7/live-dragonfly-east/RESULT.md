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
