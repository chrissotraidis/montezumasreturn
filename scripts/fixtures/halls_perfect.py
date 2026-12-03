"""Use the lower ski runway twice for the ARENA jewels and sweep the east shaft."""

from fixtures.halls_lower_decks import (
    ENTITY_NAMES,
    ENTITY_FRAMES,
    NATIVE_MATRIX_ORDER,
    HallsLowerDecks,
)


class HallsPerfect(HallsLowerDecks):
    def ride_ski_jump(self):
        yield from super().ride_ski_jump()
        for x, z, seconds in (
            (7.02, -184.28, 2.0),
            (9.02, -184.28, 1.2),
            (8.02, -170, 5.2),
            (8.02, -165.5, 3),
        ):
            yield from self.steer((x, z), seconds)
            self.checkpoint("returned to lower ski chute")
        yield from self.steer((8.02, -131.83), 3.35)
        self.checkpoint("landed on south shelf")
        for x in (12.45, 3.52):
            yield from self.steer((x, -131.85), 3.6)
            yield from self.steer((x, -131.85), 0.48, jump=True)
            yield from self.steer((x, -131.85), 0.8)
            self.checkpoint("jumped for south gem")
        yield from self.steer((8.02, -131.84), 2.0)
        yield from self.steer((8.02, -130.0), 1.45)
        self.checkpoint("on the lower ski ramp")
        for tick in range(1050):
            yield from self.steer((8.02, -167), 0.008)
            if (
                self.room == "SKIING"
                and float(self.frame.entities["PLAYER"][0]["vz"]) > 8
            ):
                break
        self.checkpoint("inside the lower runway")
        z = -125.15
        yield from self.steer((8.02, z), 10.5)
        self.checkpoint("landed on second launch")
        for x in (3.51, 5.51, 7.51, 9.51, 11.51):
            yield from self.steer((x, z), 2)
            south = z < -123.53
            yield from self.aim(2.3562 if south else 0.7854)
            dest = -121.68 if south else -125.13
            for tick in range(100):
                current = self.f("player_z")
                if (
                    abs(dest - current) > 0.62
                    and (dest - current) * (1 if south else -1) > 0
                ):
                    keys = ["up", "x" if south else "z"]
                else:
                    keys = list(next(self.steer((x, dest), 0.008)))
                if tick < 32:
                    keys.append("ctrl")
                yield keys
            z = dest
            self.checkpoint("crossed the central shelves")
        yield from self.aim(-1.5708)
        yield from self.hold(0.25)
        while self.f("player_x") > 4.5:
            yield ["up"]
        for i in range(250):
            keys = list(next(self.steer((0.62, -123.46), 0.008, maximum=6)))
            if i % 18 < 7:
                keys.append("shift")
            yield keys
            if self.room == "UPJUMP":
                break
        self.checkpoint("at the lower lift door")
        for tick in range(1550):
            yield from self.steer((0.62, -122.31), 0.008)
            if self.room == "UPJUMP" and self.f("player_y") > 45.9:
                break
        self.checkpoint("back at top")
        for x, z, seconds in (
            (0.7, -120.3, 1),
            (0.7, -117.48, 1.4),
            (8.04, -117.52, 2.6),
        ):
            yield from self.steer((x, z), seconds)
        self.checkpoint("back in TSQ")
        yield from self.aim(1.5707963268)
        yield from self.enter_ski_slope()
        yield from super().ride_ski_jump()

    def descend_east_shaft(self):
        yield from self.steer((8.03, -199.73), 0.35, jump=True, maximum=6)
        yield from self.steer((8.03, -199.73), 2.6, maximum=6)
        z = -195.73
        yield from self.steer((8.03, z), 2.5)
        for i in range(26):
            yield from self.steer((9.67, z), 1.4, jump=True)
            yield from self.steer((9.67, z), 0.40)
            if self.room != "FALLING":
                break
            remaining = [
                float(e["z"])
                for e in self.frame.entities.get("TREASURE", ())
                if e["home_room"] == "FALLING" and float(e["x"]) > 9
            ]
            if not remaining:
                break
            z = min(remaining, key=lambda zz: abs(zz - self.f("player_z")))
            self.checkpoint("east shaft pickups")
            yield from self.steer((9.67, z), 1.1)
        self.checkpoint("east shaft sweep ended")
        for tick in range(1200):
            if self.f("player_x") < 6.7:
                break
            yield from self.steer((6.24, -203.07), 0.008, jump=tick % 59 < 29)
        self.checkpoint("crossed the shaft partition")
        yield from self.steer((6.24, -203.09), 2.4)
        yield from self.steer((6.30, -203.09), 2.12)
        yield from self.steer((5.12, -203.09), 0.91)


control = HallsPerfect().control
