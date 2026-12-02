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
            yield from self.air_point(126.6, 283.6, duration=1.3, jump_hold=.6)
            yield from self.hold(2.5)
            head = next(iter(self.frame.entities.get("STATHEAD", ())))
            yield from self.point(float(head["x"]) + 1.6, 285.2, tol=.2, seconds=4)
            yield from self.aim(-1.5708)
            self.describe("east of the head")
            for k in range(24):
                yield from self.hold(.25, "up")
                self.describe(f"pushing west +{(k + 1) * .25:.2f}s")
            self.done = True
            return
        yield from super().point(x, z, *args, **kwargs)

    def control(self, frame):
        if self.done:
            return None
        return super().control(frame)


control = CatCavesNativeStatueHead().control

