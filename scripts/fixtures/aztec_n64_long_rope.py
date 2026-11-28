"""Reach DROPHALL from the first Circus room using the flinger, basket and ropes."""

import math
from dataclasses import replace

from fixtures.aztec_n64_flinger import CircusFlinger, ENTITY_NAMES


class CircusLongRope(CircusFlinger):
    def wait_for_basket(self):
        # Step off when the basket passes the approach moving west, at the
        # same position and height as the successful native rim departure.
        previous = None
        deadline = self.t + 56
        while self.t < deadline:
            candidates = [(float(r["x"]), float(r["y"])) for r in self.frame.entities.get("", ())
                          if r["home_room"] == "BOINGRM" and r["z"] and abs(float(r["z"]) + 10.2634) < .01]
            if candidates:
                x, y = min(candidates)
                if previous is not None and x < previous and 19.5 < x < 19.85 and -9.9 < y < -8.4:
                    return
                previous = x
            yield ()
        raise ValueError("westbound basket did not reach the approach")

    def ride_long_rope(self):
        # The side of the rope caught by Max determines his initial heading.
        yield from self.aim(math.pi / 2)
        yield from super().ride_long_rope()

    def control(self, frame):
        if frame.campaign and frame.campaign["rope_horizontal"] == "1":
            frame = replace(frame, campaign={**frame.campaign, "locomotion": "5"})
        return super().control(frame)

    def reach_drop_hall(self):
        yield from self.open_four_pads()
        yield from self.circular_steps()
        yield from self.bounce_room()
        yield from self.climb_header()
        yield from self.cross_fling()

    def play(self):
        yield from self.reach_drop_hall()
        yield from self.hold(.3)


control = CircusLongRope().control
