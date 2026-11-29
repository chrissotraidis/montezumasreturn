"""Collect all 84 Temple treasures from New Game with ordinary controller input."""
from fixtures.temple_lift_gems import LiftGems
from fixtures.temple_side_loop_n64 import TempleSideLoop


class PerfectTemple(LiftGems):
    def approach_entrance_stairs(self):
        yield from self.go(-55.7, 49.6, 10, .28)
        for point in ((-60.1, 49.8), (-60.1, 44), (-60.1, 37), (-55.5, 37),
                      (-51, 37), (-50.6, 49.85), (-50.6, 40), (-54.8, 37)):
            yield from self.steer(point, 4)
        yield from super().approach_entrance_stairs()

    def cross_central_passage(self):
        yield from self.steer((-55.9, 32.3), 1)
        yield from self.steer((-55.9, 29.1), 1.2, jump=True)
        for x in (-56.4, -55.8, -55.25, -54.7, -54.2, -53.7):
            yield from self.steer((x, 29.1), .6)
        yield from super().cross_central_passage()

    def climb_high_bridge(self):
        # Both crossbeams extend below the central rail. Jump back onto it.
        for z in (-91.437, -107.458):
            yield from self.go(-55.72, z, 8, .25)
            yield from self.steer((-55.72, z), .65)
            for x, jump in ((-57.72, False), (-55.72, True), (-53.72, False), (-55.72, True)):
                yield from self.steer((x, z), 1.25, jump=jump)
        yield from super().climb_high_bridge()

    def collect_side_loop(self):
        self.rail_pearls = 0
        for self.lap in range(8):
            yield from TempleSideLoop.traverse_side_loop(self)
            if self.rail_pearls == 15:
                return
        raise ValueError("missing rotating AC pearls after eight circuits")

    def cross_baffle(self):
        if self.lap == 0:
            yield from self.steer((-17.55, -122.94), .7)
            yield from self.steer((-18.435, -121.84), 1.3, jump=True)
            yield from self.hold(.4)
        yield from super().cross_baffle()

    def ride_lift(self):
        if self.lap == 0:
            yield from super().ride_lift()
        else:
            yield from TempleSideLoop.ride_lift(self)

    def cross_ac_rail(self):
        if self.lap >= 2:
            # Jump when the three moving bars have cleared the takeoff.
            for _ in range(900):
                bars = [b for b in self.frame.entities[""] if b["home_room"] == "AC"
                        and abs(float(b["y"]) + 5.0208) < .001 and abs(float(b["x"]) + 12.1543) < .001]
                if len(bars) == 3 and all(abs(float(b["z"]) + 140) > 8 for b in bars):
                    break
                yield ()
            else:
                raise ValueError("AC takeoff stayed obstructed")
        before = int(self.row["treasure"])
        yield from super().cross_ac_rail()
        self.rail_pearls += int(self.row["treasure"]) - before

    def descend_james(self):
        if self.lap == 0:
            yield from super().descend_james()
        else:
            yield from TempleSideLoop.descend_james(self)

    def board_whiz(self):
        yield from super().board_whiz()
        before = int(self.row["treasure"])
        # Approach the pivot along the rotating deck, then jump for the gem.
        def inner_deck():
            x, _, z = self.deck("whiz")
            return -39.8648 + .4 * (x + 39.8648), -126.809 + .4 * (z + 126.809)
        yield from self.steer(inner_deck, 1.5, maximum=5.8)
        yield from self.steer((-39.86, -126.85), .62, jump=True)
        if int(self.row["treasure"]) != before + 1:
            raise ValueError("missed the Whiz pivot gem")
        yield from self.steer(lambda: self.ride_point("whiz"), 2.0)

    def follow_drum_rim(self):
        for z in (-112.34, -119.53):
            yield from self.steer((-93.88, z), 3.5)
            yield from self.hold(.5)
        yield from super().follow_drum_rim()


control = PerfectTemple().control
