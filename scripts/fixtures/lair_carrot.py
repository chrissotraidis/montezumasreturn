"""Reach the original normal Lair carrot room through the four timed lifts.

Use MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT and
--entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*'. No state is injected.
"""

import csv
import json

from fixtures.lair_return import LairReturn


class LairCarrot(LairReturn):
    def ride_spiral_platform(self):
        yield from self.reach_spiral_south_arm()
        self.phase = "waiting on the southern arm"
        yield from self.wait_for(lambda: .62 < self.spiral_platform()[0] < .86 and
                                self.spiral_platform()[2] < -12.95, 18)
        yield from self.hold(.73, "up")
        self.phase = "riding the original platform to the east exit"
        yield from self.wait_for(lambda: self.spiral_platform()[0] > 6.63 and
                                -6.73 < self.spiral_platform()[2] < -6.26, 14)
        yield from self.hold(.65, "up", "ctrl")
        yield from self.exact(11.4, -5.84, .85)
        self.checkpoint("entered THALLT", ("THALLT",))
        yield from self.exact(13.77, -5.82, 1.10)
        yield from self.exact(13.82, 1.92, 2.55)
        self.checkpoint("entered UPPLATST", ("UPPLATST",))
        yield from self.climb_lifts()
        yield from self.descend_to_carrot_room()

    def enter_spiral(self):
        yield from self.exact(-.55, 17.5, 1.4)
        yield from self.exact(-.55, 5.75, 4.7)
        self.checkpoint("entered SPIRBRIT", ("SPIRBRIT",))

    def reach_spiral_south_arm(self):
        yield from self.enter_spiral()
        yield from self.exact(-.55, -3.5, 3)
        self.phase = "SPIRBRIT central gap"
        yield from self.wait_for(lambda: self.f("player_z") < -4.58, 2, "z")
        yield from self.wait_for(lambda: self.f("player_z") < -7.5, 2, "z", "ctrl")
        yield from self.exact(-.55, -13.14, 2.2)

    def lift_y(self, number):
        name = f"UPPL{number}"
        rows = self.frame.entities.get(name, ())
        if len(rows) != 1:
            raise ValueError(f"expected exactly one original lift {name}; include it in --entity-ids")
        return float(rows[0]["y"])

    def climb_lifts(self):
        # The BINK plate provides the height to start the four lift sequence.
        yield from self.exact(19.50, 1.92, 2)
        yield from self.exact(19.52, 7, 2)
        self.checkpoint("entered BINK", ("BINK",))
        self.phase = "BINK rebound"
        yield from self.wait_for(lambda: self.f("player_y") > 7.15, 4, "x")
        yield from self.exact(19.52, 1.98, 3.45)
        self.checkpoint("returned over the starter lip", ("UPPLATST",))
        yield from self.wait_for(lambda: self.f("player_x") > 20.15, 1, "up")
        yield from self.hold(.40, "up", "ctrl")
        yield from self.exact(22.05, 1.98, 1)
        self.phase = "rising on lift one"
        yield from self.wait_for(lambda: self.lift_y(1) > 8, 3)
        yield from self.wait_for(lambda: self.f("player_x") > 23.87, 2, "up")
        yield from self.hold(.94, "up", "ctrl")
        yield from self.exact(28.82, 1.98, .45)
        self.checkpoint("riding lift two", ("UPPLATST",))
        yield from self.wait_for(lambda: self.f("player_x") > 30.82, 2, "up")
        yield from self.hold(.97, "up", "ctrl")
        self.checkpoint("landed on lift three", ("UPPLATST",))
        yield from self.hold(.065, "up")
        yield from self.wait_for(lambda: self.f("player_x") > 37.80, 2, "up")
        yield from self.hold(.98, "up", "ctrl")
        yield from self.exact(43.32, 1.98, 1.2)
        self.checkpoint("riding lift four", ("UPPLATST",))
        yield from self.wait_for(lambda: self.lift_y(4) > 27, 10)
        yield from self.wait_for(lambda: self.f("player_x") > 44.72, 2, "up")
        yield from self.hold(1.40, "up", "ctrl")
        yield from self.exact(51.5, 1.98, .75)
        self.checkpoint("landed on the high ledge", ("UPPLATST",))
        if self.f("player_y") < 25:
            raise ValueError("missed the original ledge above the four lifts")

    def descend_to_carrot_room(self):
        # Alternate sides of the shaft to use its intermediate ledges.
        yield from self.exact(60.47, 1.98, 3.5)
        self.checkpoint("entered the shaft at its east ledge", ("UPPLADOT",))
        yield from self.exact(57.91, 1.98, 1.8)
        yield from self.exact(59.17, 1.66, 1.6)
        yield from self.exact(58.55, -8.44, 3.35)
        self.checkpoint("crossed the guard hall", ("YYYHALLT",))
        yield from self.exact(64.65, -8.44, 2.55)
        self.checkpoint("entered the carrot room", ("BOUNCE",))


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "BOUNCE" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or int(row["score"]) != 7100):
        raise ValueError("did not reach the original carrot room carrying the fuse with three lives")
    with (output / "campaign.csv").open(newline="") as source:
        if not any(row["room"] == "UPPLATST" and float(row["player_x"]) > 49 and
                   float(row["player_y"]) > 25 for row in csv.DictReader(source)):
            raise ValueError("did not reach the original high ledge above the lifts")


control = LairCarrot().control
