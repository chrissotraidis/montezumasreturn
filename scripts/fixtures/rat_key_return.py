"""Return from the original Rat Race key chamber to the high north ledge.

Use the same telemetry settings as rat_key.py.
"""

import json

from fixtures.rat_key import RatKey


class RatKeyReturn(RatKey):
    def play(self):
        yield from super().play()
        yield from self.hold(.49)
        yield from self.leave_placement_key_room()

    def leave_placement_key_room(self):
        self.phase = "rebounding from the original PURDIE return bumper"
        end = self.t + 3.3
        while self.t < end:
            if self.player_v("y") > 6.5 and self.f("player_x") > 133.1:
                break
            yield self.steer(134.35, -51.80)
        else:
            raise ValueError("missed the original PURDIE return bumper")
        yield from self.point(130.55, -51.81, 1.65)
        self.checkpoint("landed on the original raised return rim", ("PURDIE",))
        if self.f("player_y") < 8.4:
            raise ValueError("did not regain the raised return rim")

        # Circle north around the well instead of stepping back into it.
        for x, z, seconds in ((130.03, -50.52, .74), (129.26, -49.98, .72), (127.95, -49.96, .72),
                              (126.78, -50.89, .82), (126.63, -51.77, .72), (122.49, -51.77, 1.45),
                              (120.10, -50.10, 1.30), (120.06, -44.59, 1.83)):
            yield from self.point(x, z, seconds)
        self.checkpoint("returned to the high north ledge in DROPS", ("DROPS",))


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "DROPS" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) != 6000 or
            float(end["player_y"]) < 9 or float(end["player_z"]) > -44):
        raise ValueError("did not return from the original placement key to the north DROPS ledge")


control = RatKeyReturn().control
