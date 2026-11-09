"""Cross the original butterfly bridge in reverse with the west key.

Use aztec_circus_spiral_return.py's settings and trace BFLIES.
"""

from fixtures.aztec_circus_spiral_return import AztecCircusSpiralReturn


class AztecCircusButterflyReturn(AztecCircusSpiralReturn):
    def press_return_butterfly(self):
        yield from self.aim(0)
        yield from super().press_return_butterfly()

    def advance_to(self, z, seconds, *, jump=False):
        start = self.t
        while self.t < start + seconds:
            if self.f("player_z") <= z:
                return
            if self.f("player_y") < -2.55:
                raise ValueError("dropped during the reverse butterfly crossing")
            yield self.steering(27.34, z - 1, jump=jump and self.t - start < .28, maximum=4.22)
        raise ValueError(f"did not reach z={z} on the reverse butterfly bridge")

    def near_wing_z(self):
        positions = [float(row["z"]) for row in self.frame.entities.get("BFLIES", ())
                     if row["active"] == "1" and row["z"] and 71.6 < float(row["z"]) < 76.05]
        if not positions:
            raise ValueError("include BFLIES in the live entity trace")
        return min(positions)

    def cross_butterfly_on_return(self):
        self.phase = "crossing the original butterfly bridge in reverse"
        pressed = self.t
        yield from self.drive(27.35, 85.07, 1.60)
        yield from self.wait_for(lambda: self.t >= pressed + 2.48, 2)

        # Only the middle strip of either wing is a complete deck.
        yield from self.advance_to(82.23, 1.62, jump=True)
        yield from self.advance_to(80.59, .95)
        yield from self.drive(27.34, 77.16, .30, jump=True, maximum=4.22)
        yield from self.drive(27.34, 77.16, .72, maximum=4.22)
        if self.f("player_y") < -1.65:
            raise ValueError("missed the central butterfly ledge")
        self.checkpoint("landed on the central butterfly ledge")

        yield from self.advance_to(76.47, .52)
        start = self.t
        while self.t < start + 1.12:
            target = self.near_wing_z() + .10
            yield self.steering(27.34, target, jump=self.t - start < .29, maximum=4.22)
        if self.f("player_y") < -2.05:
            raise ValueError("missed the second butterfly wing")
        deadline = self.t + 1
        while self.t < deadline:
            if self.f("player_z") < self.near_wing_z() - 1.03:
                break
            if self.f("player_y") < -2.2:
                raise ValueError("fell through the second butterfly wing")
            yield self.steering(27.34, self.near_wing_z() - 1.53, maximum=4.22)
        else:
            raise ValueError("did not reach the second wing's supporting edge")
        yield from self.advance_to(68.11, 1.54, jump=True)
        self.checkpoint("crossed the original butterfly bridge in reverse")

        for x, z, seconds in ((27.52, 66.66, .66), (26.64, 65.00, .88),
                              (26.63, 61.77, 1.22), (31.89, 61.74, 1.71),
                              (33.56, 61.60, .72), (33.55, 59.10, 1.0)):
            yield from self.drive(x, z, seconds)
        self.checkpoint("returned to the original arm swings", ("BIGSWING",))

    def play(self):
        yield from super().play()
        yield from self.cross_butterfly_on_return()


control = AztecCircusButterflyReturn().control
