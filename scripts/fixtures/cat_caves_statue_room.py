"""Visit the concealed statue room during the normal three-key Cat Caves clear."""

import math

from fixtures.cat_caves_wind_pearls import CatCavesWindPearls, ENTITY_NAMES


class CatCavesStatueRoom(CatCavesWindPearls):
    def cross_weapon_hall(self):
        yield from super().cross_weapon_hall()
        # Push the side of the rotating door, then jump between the three pedestals.
        yield from self.approach_pedestals()
        self.checkpoint("entered the concealed statue room", ("SCHNOZRZ",))
        deadline = self.t + 18
        while self.t < deadline:
            coins = [row for row in self.frame.entities.get("TREASURE", ())
                     if row["home_room"] == "SCHNOZRZ" and int(row["object"]) in range(84, 87)]
            if not coins:
                break
            x, _, z, _ = self.xyzh()
            coin = min(coins, key=lambda row: math.hypot(float(row["x"]) - x, float(row["z"]) - z))
            yield from self.air_point(float(coin["x"]), float(coin["z"]), duration=.98, jump_hold=.65)
            yield from self.hold(.14)
        else:
            raise ValueError("missed a statue-room pedestal coin")
        # Return along the solid ledge beside the sunken floor.
        for x, z in ((126.5, 275.3), (125, 275.3), (120, 275.3), (117.2, 275.3),
                     (117.2, 279.3), (114.1, 281.0), (112.15, 281.0), (110, 281.0), (107.5, 278.1)):
            yield from self.air_point(x, z, duration=1.75, jump_hold=.5 if x == 126.5 else 0)

    def approach_pedestals(self):
        for x, z in ((110.4, 281.02), (111.95, 281.02), (113.4, 281.02), (117.2, 279.3),
                     (117.2, 275.3), (122.68, 275.3), (122.68, 277.67), (126.74, 277.74), (126.67, 280.71)):
            yield from self.air_point(x, z, duration=2.0, jump_hold=.52 if z in (277.67, 277.74, 280.71) else 0)

    def gate(self, threshold):
        yield from super().gate(threshold)
        if threshold < 352:
            yield from self.hold(.8, "up")

    def fight(self, name, *args, **kwargs):
        for keys in super().fight(name, *args, **kwargs):
            if name == "JAG1" and self.f("player_z") < 348.7 and "down" in keys:
                keys.remove("down")
            yield keys

    def take_exit(self):
        yield from self.air_point(247.23, 360.50, duration=4, jump_hold=0)
        yield from self.air_point(247.35, 369.17, duration=3.3, jump_hold=.65)
        yield from self.wait_for(lambda: self.room == "ENDIT" and self.row["state"] == "4", 8)


class StatueRoomReturn(CatCavesStatueRoom):
    def point(self, x, z, *args, **kwargs):
        if (x, z) == (146.05, 305.86) and self.room == "LEDHALLZ" and self.wind_key_earned:
            yield from self.air_point(142.62, 308.75, duration=.62, jump_hold=0)
            yield from self.air_point(x, z, duration=.12, jump_hold=0)
            yield from self.air_point(x, z, duration=1.43, jump_hold=.72)
            return
        yield from super().point(x, z, *args, **kwargs)


control = StatueRoomReturn().control
