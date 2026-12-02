"""Also collect the four treasures along the statue room's east wall.

The wall (ID BHSTAT) rises with the headless statue when the statue head
(STATHEAD), knocked off by the pillar zone, reaches the zone on the headless
statue's top (SCHNOZRZ.RAT, SHTAZONE.OAT).
"""

import math

from fixtures.cat_caves_lower_cave import CatCavesLowerCave, ENTITY_NAMES as BASE_NAMES
from fixtures.cat_caves_wind_pearls import CatCavesWindPearls

ENTITY_NAMES = BASE_NAMES + ("STATHEAD", "BHSTAT", "BEHEAD", "SZONE", "STAZONE", "GEMS", "DSINK")


class CatCavesStatueWall(CatCavesLowerCave):
    def describe(self, label):
        parts = []
        for name in ("STATHEAD", "BHSTAT", "BEHEAD"):
            for e in self.frame.entities.get(name, ()):
                parts.append(f"{name}({float(e['x']):.2f},{float(e['y']):.2f},{float(e['z']):.2f} a={e['active']})")
        self.checkpoint(label + " " + " ".join(parts))

    def statue_coins(self, objects, label, seconds):
        deadline = self.t + seconds
        while self.t < deadline:
            coins = [row for row in self.frame.entities.get("TREASURE", ())
                     if row["home_room"] == "SCHNOZRZ" and int(row["object"]) in objects]
            if not coins:
                return
            x, _, z, _ = self.xyzh()
            coin = min(coins, key=lambda row: math.hypot(float(row["x"]) - x, float(row["z"]) - z))
            yield from self.air_point(float(coin["x"]), float(coin["z"]), duration=.98, jump_hold=.65)
            yield from self.hold(.14)
        raise ValueError(f"missed a {label}")

    def cross_weapon_hall(self):
        yield from CatCavesWindPearls.cross_weapon_hall(self)
        yield from self.approach_pedestals()
        self.checkpoint("entered the concealed statue room", ("SCHNOZRZ",))
        self.describe("statue room at entry")
        yield from self.statue_coins(range(84, 87), "statue-room pedestal coin", 18)
        yield from self.hold(1.5)
        yield from self.push_head((126.98, 272.86), 90)
        raise ValueError("probe stop")

    def head(self):
        e = next(iter(self.frame.entities.get("STATHEAD", ())), None)
        return (float(e["x"]), float(e["y"]), float(e["z"])) if e else None

    def push_head(self, target, seconds):
        tx, tz = target
        deadline = self.t + seconds
        last_log = -10
        while self.t < deadline:
            hx, hy, hz = self.head()
            dx, dz = tx - hx, tz - hz
            dist = math.hypot(dx, dz)
            if self.t - last_log > 2:
                last_log = self.t
                x, y, z, _ = self.xyzh()
                self.describe(f"push dist={dist:.2f} player=({x:.2f},{y:.2f},{z:.2f})")
            if dist < .25:
                return
            ux, uz = dx / dist, dz / dist
            x, _, z, _ = self.xyzh()
            bx, bz = hx - ux * 1.05, hz - uz * 1.05
            ahead = (x - hx) * ux + (z - hz) * uz
            if math.hypot(x - bx, z - bz) > .35:
                if ahead > -.6:
                    # Walk around the head to the far side before pushing.
                    px, pz = -uz, ux
                    side = 1 if (x - hx) * px + (z - hz) * pz >= 0 else -1
                    yield from self.air_point(hx + side * px * 1.4 - ux * .3, hz + side * pz * 1.4 - uz * .3,
                                              duration=.5, jump_hold=0)
                yield from self.air_point(bx, bz, duration=.5, jump_hold=0)
            else:
                yield from self.air_point(hx + ux * 1.2, hz + uz * 1.2, duration=.35, gain=2.5, jump_hold=0)
        raise ValueError("did not bring the statue head to the headless statue")


control = CatCavesStatueWall().control

