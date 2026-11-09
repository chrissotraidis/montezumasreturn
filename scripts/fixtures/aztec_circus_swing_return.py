"""Carry the Aztec Circus key back to the spinner in the original swing room.

Use aztec_circus_butterfly_return.py's feedback settings.
"""

from fixtures.aztec_circus_butterfly_return import AztecCircusButterflyReturn


class AztecCircusSwingReturn(AztecCircusButterflyReturn):
    def swing(self, kind):
        lo, hi = {"far": (49.60, 55.41), "roller": (40.23, 46.0),
                  "spinner": (33.37, 39.15), "near": (24.87, 30.65)}[kind]
        models = []
        for row in self.frame.entities.get("", ()):
            if row["home_room"] != "BIGSWING" or not row["x"]:
                continue
            x, y, z = (float(row[axis]) for axis in ("x", "y", "z"))
            if abs(x - 33.564) < .04 and lo < z < hi:
                models.append((y, z))
        if not models:
            raise ValueError(f"missing live {kind} platform; include BIGSWING in the anonymous rooms")
        return max(models)

    def follow_swing(self, kind, offset, seconds, *, jump=0, maximum=4.15):
        start = self.t
        previous_z = self.swing(kind)[1]
        while self.t < start + seconds:
            _, z = self.swing(kind)
            vz = (z - previous_z) / self.f("sim_dt")
            previous_z = z
            yield self.steering(33.56, z + offset, maximum=maximum,
                                feed=(0, vz), jump=self.t < start + jump)

    def transfer(self, source, target, gap, height):
        deadline = self.t + 12
        previous_z = self.swing(source)[1]
        while self.t < deadline:
            y, z = self.swing(source)
            target_y, target_z = self.swing(target)
            vz = (z - previous_z) / self.f("sim_dt")
            previous_z = z
            if self.f("player_y") < y - .2:
                raise ValueError(f"fell from the original {source} platform")
            if z - target_z < gap and target_y - y < height and abs(self.f("player_z") - z + .62) < .55:
                break
            yield self.steering(33.56, z - .62, maximum=2.8, feed=(0, vz))
        else:
            raise ValueError(f"no jump window from {source} to {target}")
        yield from self.follow_swing(target, .30, 1.16, jump=.31)
        if self.f("player_y") < self.swing(target)[0] + .20:
            raise ValueError(f"did not land on the original {target} platform")
        self.checkpoint(f"landed on the original {target} platform", ("BIGSWING",))

    def reach_spinner(self):
        self.phase = "returning on the original moving platforms"
        yield from self.drive(33.55, 58.92, .56)
        deadline = self.t + 11
        while self.t < deadline:
            if self.swing("far")[1] > 55.19:
                break
            yield self.steering(33.55, 58.92, maximum=1.35)
        else:
            raise ValueError("the original far platform did not reach the ledge")
        yield from self.follow_swing("far", .40, 1.11, jump=.33)
        self.checkpoint("boarded the first reverse swing")
        yield from self.transfer("far", "roller", 4.13, .40)
        yield from self.transfer("roller", "spinner", 3.36, .59)

    def play(self):
        yield from super().play()
        yield from self.reach_spinner()


control = AztecCircusSwingReturn().control
