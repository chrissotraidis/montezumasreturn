"""Collect the original east OCTKEY after the GUN and NJ route."""

import csv
import json
import math

from fixtures.dragonfly_gun import DragonflyGun, DragonflyGunRoute


class DragonflyEastRoute(DragonflyGunRoute):
    def land_nj_shelf(self):
        # Continue north from the last bumper. Turning east at the first
        # landing puts Max directly in the original shelf guard's path.
        self.phase = "go north around the original NJ shelf guard"
        yield from self.steer((40.38, -72.25), 5.68, maximum=5.90)
        self.checkpoint("west end of the original north NJ wall")
        if self.f("player_y") < 25:
            raise ValueError("failed to get past the original NJ shelf guard")

    def reach_statues(self):
        if self.f("player_z") > -71.8:
            yield from self.steer((40.38, -72.25), 1.84, maximum=5.90)
        if self.f("player_y") < 25:
            raise ValueError("expected the original high NJ shelf")
        yield from self.aim(math.pi / 2)
        yield from self.steer((57.94, -72.55), 5.90)
        yield from self.steer((58.29, -73.03), .54)
        yield from self.steer((58.29, -74.05), 1.25, jump=True)
        self.checkpoint("reached original TOKEY1", ("TOKEY1",))
        self.phase = "follow the original TOKEY1 corridor"
        for x, z, seconds in ((58.33, -77.73, 1.43), (59.68, -79.73, .93),
                              (62.13, -81.29, 1.13), (65.15, -82.77, 1.26),
                              (68.32, -83.73, 1.14), (74.40, -83.85, 2.12)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("entered original STATUES", ("STATUES",))

    @staticmethod
    def is_east_key(e):
        return (e["home_room"] == "STATUES" and e["x"] and e["y"] and e["z"]
                and abs(float(e["x"]) - 102.246) < .25
                and abs(float(e["z"]) + 83.912) < .25
                and 25.60 < float(e["y"]) < 26.65)

    def take_east_key(self):
        if self.f("health") < .87:
            for x, z, seconds in ((79.10, -81.03, 1.9), (82.24, -79.55, 1.3),
                                  (85.01, -82.97, 1.5), (87.20, -86.17, 1.4),
                                  (90.80, -86.8, 1.3), (95.23, -87.81, 1.5)):
                yield from self.steer((x, z), seconds)
            self.checkpoint("ate original STATUES fruit")
        self.phase = "collect the original east OCTKEY"
        key = next((e["object"] for e in self.frame.entities.get("", ())
                    if e["active"] == "1" and self.is_east_key(e)), None)
        if key is None:
            raise ValueError("original east OCTKEY was not found")
        score = int(self.row["score"])
        yield from self.steer((97.75, -83.90), 8.40)
        yield from self.steer((102.28, -83.90), 1.83)
        self.checkpoint("collected the original east OCTKEY")
        if int(self.row["score"]) != score + 1000:
            raise ValueError("did not receive the original east key award")
        if any(e["object"] == key and e["active"] == "1" for e in self.frame.entities.get("", ())):
            raise ValueError("original east OCTKEY remains active")

    def statue_door_open(self):
        return any(e["home_room"] == "STATUES" and e["z"] and float(e["z"]) > -80.5
                   for e in self.frame.entities.get("NKDOOR", ()))

    def leave_statues(self):
        self.phase = "leave through the original reopened STATUES door"
        yield from self.wait_for(self.statue_door_open, 10)
        yield from self.steer((84.21, -83.88), 2.45)
        yield from self.steer((78.18, -83.84), 3.0)
        yield from self.steer((73.48, -83.86), 2.1)
        if self.room == "STATUES":
            yield from self.steer((73.42, -83.86), 1.32, jump=True)
        self.checkpoint("left STATUES with the original east key", ("TOKEY1",))


class DragonflyEastKey(DragonflyEastRoute, DragonflyGun):
    def play(self):
        yield from super().play()
        yield from self.reach_statues()
        yield from self.take_east_key()


control = DragonflyEastKey().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if end["level"] != "water" or end["room"] != "STATUES" or end["replay"] != "0":
        raise ValueError("expected the original east key room")
    last_key = last_player = 0
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > int(end["tick"]):
                break
            if row["id"] == "" and row["active"] == "1" and DragonflyEastRoute.is_east_key(row):
                last_key = tick
            if row["room"] == "STATUES" and row["id"] == "PLAYER" and row["x"]:
                if abs(float(row["x"]) - 102.246) < .45 and abs(float(row["z"]) + 83.912) < .45:
                    last_player = tick
    if not last_key or last_player <= last_key:
        raise ValueError("missing the original east key pickup")
