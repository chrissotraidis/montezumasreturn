"""Original Mac probe: what happens to the SCHNOZRZ statue head?

Follows the ordinary Cat route to the weapon hall, enters the concealed
statue room, jumps onto the three pedestals (the third enters szone), then
logs STATHEAD, BEHEAD and BHSTAT while standing still.
"""

from fixtures.cat_caves_lower_cave import CatCavesLowerCave
from fixtures.cat_caves_turtle import CatCavesTurtle


class CatCavesNativeStatueHead(CatCavesTurtle):
    done = False
    approach_pedestals = CatCavesLowerCave.approach_pedestals

    def describe(self, label):
        parts = []
        for name in ("STATHEAD", "BEHEAD", "BHSTAT", "GEMS"):
            for e in self.frame.entities.get(name, ()):
                parts.append(f"{name}({float(e['x']):.2f},{float(e['y']):.2f},{float(e['z']):.2f} a={e['active']})")
        self.checkpoint(label + " " + " ".join(parts))

    def point(self, x, z, *args, **kwargs):
        if (x, z) == (107.45, 280.7) and not self.done:
            yield from super().point(107.45, 280.7)
            yield from super().point(107.5, 278.1)
            self.describe("weapon hall")
            yield from self.approach_pedestals()
            self.describe("on the third pedestal")
            # Leave the sinking pillar for the north walkway before it drops.
            yield from self.air_point(126.6, 283.6, duration=1.3, jump_hold=.6)
            yield from self.hold(2.5)
            self.describe("north walkway, head settled")
            head = next(iter(self.frame.entities.get("STATHEAD", ())))
            hx, hz = float(head["x"]), float(head["z"])
            yield from self.point(hx + 1.25, hz - .05, tol=.15, seconds=4)
            yield from self.aim(-1.5708)
            for strike in ("shift", "space", "shift"):
                self.describe(f"before {strike}")
                yield from self.hold(.12, strike)
                for k in range(6):
                    yield from self.hold(.25)
                    self.describe(f"after {strike} +{(k + 1) * .25:.2f}s")
                head = next(iter(self.frame.entities.get("STATHEAD", ())))
                yield from self.point(float(head["x"]) + 1.25, float(head["z"]), tol=.15, seconds=3)
                yield from self.aim(-1.5708)
            self.done = True
            return
        yield from super().point(x, z, *args, **kwargs)

    def control(self, frame):
        if self.done:
            return None
        return super().control(frame)


control = CatCavesNativeStatueHead().control

