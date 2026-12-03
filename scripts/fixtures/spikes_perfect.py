"""Finish Spikes with the four pearls beside each pair of swinging hammers."""
from fixtures.spikes_side_passages import ENTITY_FRAMES, ENTITY_NAMES, SpikesSidePassages


class SpikesPerfect(SpikesSidePassages):
    west_done = False
    east_done = False

    def collect_slots(self, west):
        lane = 75.69 if west else 22.28
        room = "MCWEST" if west else "MCEAST"
        duration = 2.0 if west else 1.4

        def point(axis, side):
            return (side, axis) if west else (axis, side)

        def remaining():
            return [e for e in self.frame.entities.get("TREASURE", ()) if e["home_room"] == room]

        for turn in range(12):
            pearls = remaining()
            if not pearls:
                return
            x, _, z, _ = self.xyzh()
            pearls.sort(key=lambda e: (float(e["x"]) - x)**2 + (float(e["z"]) - z)**2)
            gem = pearls[turn % len(pearls)]
            axis = float(gem["z" if west else "x"])
            side = float(gem["x" if west else "z"])
            direction = 1 if side > lane else -1
            # Enter the narrow slot off center. When the hammer pushes Max
            # through the pearl, move across its face to return to the aisle.
            yield from self.steer(point(axis - .3 * direction, lane), .84)
            for keys in self.steer(point(axis - .3 * direction, side), duration):
                if len(remaining()) < len(pearls):
                    break
                yield keys
            yield from self.steer(point(axis - .40 * direction, lane), .86)
            if self.f("player_y") < 11:
                raise ValueError(f"fell from the {room} hammer gallery")
        if remaining():
            raise ValueError(f"missed a {room} hammer pearl")

    def west_hammers(self, *, reverse):
        if not reverse:
            yield from super().west_hammers(reverse=False)
            return
        yield from self.collect_slots(True)
        yield from self.steer((75.83, 27.64), 2)
        self.west_done = True

    def steer(self, target, seconds, **options):
        yield from super().steer(target, seconds, **options)
        if self.west_done and not self.east_done and target == (83.62, 22.30):
            self.east_done = True
            yield from super().steer((85.60, 22.28), 1)
            yield from self.collect_slots(False)
            yield from super().steer((85.6, 22.28), 2)
            yield from super().steer((83.62, 22.30), 1.2)


control = SpikesPerfect().control
