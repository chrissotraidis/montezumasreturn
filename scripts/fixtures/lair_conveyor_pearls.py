"""Collect the lower conveyor rings and the HOPHALLT column on the return."""
from fixtures.lair_bumper_rings import ENTITY_FRAMES, ENTITY_NAMES, LairBumperRings


class LairConveyorPearls(LairBumperRings):
    conveyor_bodies = {f"body:{index}" for index in range(222, 228)}

    def lower_plates(self):
        for body in self.frame.entities.get("", ()):
            if body["object"] in self.conveyor_bodies and float(body["y"]) < 34:
                yield body["object"], float(body["x"])

    def plate_x(self, name):
        return next(float(body["x"]) for body in self.frame.entities[""] if body["object"] == name)

    def cross_conveyors(self):
        for keys in super().cross_conveyors():
            if self.phase == "moving west to the current platform edge":
                break
            yield keys
        yield from self.settle(-44.94, 111.56, .08)
        initial = int(self.row["treasure"])
        for _ in range(450):
            if self.f("player_y") < 34.23:
                break
            yield self.steer(-44.94, 111.56)
        player_x = self.f("player_x")
        plate, _ = min(self.lower_plates(), key=lambda item: abs(item[1] - player_x))
        for ring, center in enumerate((-44.94, -50.94, -55.94), 1):
            for _ in range(1000):
                if int(self.row["treasure"]) >= initial + 8 * ring:
                    break
                x = self.plate_x(plate)
                if self.f("player_x") - x > 3.25 and center > x + 2.8:
                    trailing = (p for p in self.lower_plates() if p[1] > x + 5)
                    plate, _ = min(trailing, key=lambda item: item[1])
                    for tick in range(75):
                        x = self.plate_x(plate)
                        keys = self.steer(max(x - 2.85, min(x + 2.85, center)), 111.56)
                        if tick < 23:
                            keys.append("ctrl")
                        yield keys
                else:
                    yield self.steer(max(center, x - 2.85), 111.56)
            else:
                raise ValueError(f"missed the lower conveyor pearls at {center}")
        # Ride the west turnaround and jump onto the rising upper face.
        for _ in range(650):
            if self.f("player_y") > 36.1:
                break
            yield self.steer(self.plate_x(plate) - .65, 111.56)
        for tick in range(160):
            keys = self.steer(self.plate_x(plate) + 1, 111.56)
            if tick < 50:
                keys.append("ctrl")
            yield keys
        yield from self.settle(-59.06, 111.51, 1.1)

    def exact(self, x, z, seconds):
        if self.room == "HOPHALLT" and (x, z) == (-38.46, 135.78):
            yield from self.settle(-38.52, 139.38, 2.5)
            yield from self.settle(-38.5, 136.2, 1.08)
            yield from self.aim(1.57)
            for _ in range(250):
                if self.player_velocity("y") > 8:
                    break
                yield self.steer(-38.46, 133.48)
            for _ in range(85):
                if self.f("player_y") > 37.1:
                    break
                yield self.steer(-38.46, 133.48)
            yield from super().exact(-38.46, 135.60, 1.5)
        yield from super().exact(x, z, seconds)


control = LairConveyorPearls().control
