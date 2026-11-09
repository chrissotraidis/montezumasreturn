"""Ride the original Aztec Circus lift past the three moving wedges.

Use aztec_circus_guard.py's settings and include SQUIRTUP in the
MONTE_ENTITY_ANONYMOUS_ROOM list for the deck and wedges.
"""

import math

from fixtures.aztec_circus_guard import AztecCircusGuard


class AztecCircusLift(AztecCircusGuard):
    def moving_model(self, room, x, z):
        models = [row for row in self.frame.entities.get("", ())
                  if row["home_room"] == room and row["active"] == "1" and row["x"]]
        if not models:
            raise ValueError(f"include {room} in MONTE_ENTITY_ANONYMOUS_ROOM")
        return min(models, key=lambda row: abs(float(row["x"]) - x) + abs(float(row["z"]) - z))

    def deck_y(self):
        return float(self.moving_model("SQUIRTUP", 45.10554, 149.65253)["y"])

    def ride_to_phase(self, z, seconds_since_low):
        deadline = self.t + 20
        while self.t < deadline:
            y = self.deck_y()
            if self.f("player_y") < y + .37:
                raise ValueError("lost the original elevator deck")
            # The original deck's height gives its phase on the ascent.
            phase = math.acos(max(-1, min(1, (3.679024 - y) / 4.64507))) / .25
            if phase >= seconds_since_low:
                return
            yield self.steering(45.11, z, maximum=2.8)
        raise ValueError("did not reach the next elevator phase")

    def ride_lift(self):
        self.phase = "boarding the original elevator"
        yield from self.drive(43.91, 147.41, 1.58)
        deadline = self.t + 28
        while self.t < deadline:
            y = self.deck_y()
            south_wedge_y = float(self.moving_model("SQUIRTUP", 44.90554, 147.31253)["y"])
            if y < -.61 and south_wedge_y - y > 1.18:
                break
            yield self.steering(43.91, 147.34, maximum=1)
        else:
            raise ValueError("did not reach the elevator's lower stop")
        yield from self.drive(45.11, 147.41, .28, jump=True)
        yield from self.drive(45.11, 147.41, .85)
        self.checkpoint("boarded the original elevator", ("SQUIRTUP",))
        yield from self.drive(45.11, 147.90, .40)

        # Clear the low wedges by crossing the deck on the three original
        # openings, measured from the deck's lower turnaround.
        for until, stay_z, cross_z, side in ((2.78, 147.90, 151.40, "north"),
                                               (6.95, 151.40, 147.90, "south"),
                                               (11.15, 147.90, 151.40, "north")):
            yield from self.ride_to_phase(stay_z, until)
            yield from self.drive(45.11, cross_z, 1.13, maximum=4.30)
            self.checkpoint(f"crossed to the {side} side under the moving wedges")
        yield from self.drive(45.11, 152.06, .41)
        self.checkpoint("reached the high elevator shelf")
        yield from self.drive(46.73, 152.07, .36, jump=True)
        yield from self.drive(46.73, 152.07, .54)
        yield from self.drive(48.04, 152.08, .85)
        self.checkpoint("entered the upper roller room", ("ROLLERM",))

    def play(self):
        yield from super().play()
        yield from self.ride_lift()


control = AztecCircusLift().control
