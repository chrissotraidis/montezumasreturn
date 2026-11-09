"""Collect the original WELL key and swim back to the dry DUH corridor."""

import csv
import json
import math

from fixtures.spikes_lower import SpikesLower, verify_lower_trace


HIDDEN_KEYS = {"WELL": (86.603, -3.419, 46.941), "HDKEE": (63.440, .781, 30.972)}


def is_hidden_key(row, room):
    x, y, z = HIDDEN_KEYS[room]
    return (row["home_room"] == room and row["x"] and row["y"] and row["z"]
            and abs(float(row["x"]) - x) < .25 and abs(float(row["z"]) - z) < .25
            and abs(float(row["y"]) - y) < .29)


class SpikesWell(SpikesLower):
    def play(self):
        yield from super().play()
        yield from self.well_key()
        yield from self.return_from_well()

    def well_key(self):
        self.phase = "follow DUH to the original diver passage"
        for x, z, seconds in ((103.60, 25.85, 2.35), (102.81, 28.61, 1.12),
                              (101.32, 30.74, 1.05), (98.64, 31.58, 1.17)):
            yield from self.steer((x, z), seconds)
        for keys in self.steer((95.06, 31.59), 2.2):
            if self.row["locomotion"] == "2":
                break
            yield keys
        self.phase = "enter the original DIVER water"
        yield from self.wait_for(lambda: self.row["locomotion"] == "2", 2.4)
        self.checkpoint("splashed into DIVER", ("DIVER",))
        self.phase = "dive below the sloping DIVER roof"
        yield from self.swim_until(92.12, -11.34, 31.57, 9,
                                   lambda: self.f("player_y") < -10.86 and self.f("player_x") < 92.64)
        self.checkpoint("below DIVER ceiling")
        yield from self.swim_until(86.21, -12.08, 31.75, 9,
                                   lambda: self.f("player_x") < 86.5)
        self.phase = "swim south into CROSS"
        yield from self.swim_until(86.20, -11.95, 36.3, 8,
                                   lambda: self.room == "CROSS")
        self.checkpoint("entered CROSS from DIVER", ("CROSS",))
        self.phase = "reach the WELL shaft"
        yield from self.swim_until(86.18, -9.96, 41.15, 8,
                                   lambda: self.f("player_z") > 40.82)
        self.checkpoint("below the WELL shaft")
        self.phase = "surface through the WELL shaft"
        yield from self.swim_until(86.18, -5.74, 41.16, 8,
                                   lambda: self.room == "WELL")
        self.checkpoint("entered the original WELL", ("WELL",))
        yield from self.steer((86.2, 43.55), 1.38, jump=True)
        self.checkpoint("dry lower WELL shelf")
        yield from self.steer((84.34, 43.83), .88)
        yield from self.steer((84.41, 46.67), 1.13, jump=True)
        yield from self.hold(.14)
        yield from self.hold(.13, "ctrl")
        yield from self.steer((84.41, 46.66), .96, jump=True)
        self.checkpoint("west step below the WELL key")
        key = next((e["object"] for e in self.frame.entities.get("", ())
                    if is_hidden_key(e, "WELL")), None)
        if key is None:
            raise ValueError("could not identify the original WELL key")
        yield from self.hold(.20)
        yield from self.hold(.13, "ctrl")
        yield from self.steer((86.60, 46.94), 1.20, jump=True)
        self.checkpoint("touched the original WELL key")
        if any(e["object"] == key and e["active"] == "1" for e in self.frame.entities.get("", ())):
            raise ValueError("did not collect the original WELL HDKEY1")


    def return_from_well(self):
        yield from self.steer((84.38, 46.67), 1.04)
        yield from self.steer((84.40, 43.76), 1.22)
        yield from self.steer((86.19, 43.60), .89)
        for keys in self.steer((86.18, 41.3), 1.25):
            if self.row["locomotion"] == "2":
                break
            yield keys
        self.phase = "dive back from WELL into CROSS"
        yield from self.wait_for(lambda: self.room == "CROSS" and self.row["locomotion"] == "2", 4)
        self.checkpoint("back below WELL")
        yield from self.swim_until(86.17, -11.91, 39.27, 8,
                                   lambda: self.f("player_y") < -11.34 and self.f("player_z") < 39.9)
        self.phase = "swim back north into DIVER"
        yield from self.swim_until(86.22, -11.95, 34.62, 8,
                                   lambda: self.room == "DIVER")
        self.checkpoint("returned to DIVER with WELL key")
        self.phase = "follow the low DIVER tunnel east"
        yield from self.swim_until(90.67, -11.72, 31.57, 8,
                                   lambda: self.f("player_x") > 90.33 and self.f("player_z") < 32.0)
        yield from self.swim_until(93.97, -8.11, 31.57, 8,
                                   lambda: self.f("player_x") > 93.55 and self.f("player_y") > -8.8)
        self.phase = "rise onto the east bank of DIVER"
        yield from self.swim_until(96.79, -2.45, 31.56, 9,
                                   lambda: self.f("player_y") > -3.32 and self.f("player_x") > 95.2)
        self.checkpoint("reached the east DIVER surface")
        yield from self.aim(math.pi / 2)
        yield from self.wait_for(lambda: self.room == "DUH", 8, "up", "ctrl")
        self.checkpoint("returned to the dry DUH corridor")



control = SpikesWell().control


def verify_hidden_key(output, room, end_tick):
    x, _, z = HIDDEN_KEYS[room]
    last_key, last_player = None, None
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if row["room"] != room:
                continue
            if row["id"] == "" and row["active"] == "1" and is_hidden_key(row, room):
                last_key = tick
            elif row["id"] == "PLAYER" and row["x"] and row["z"]:
                if abs(float(row["x"]) - x) < .55 and abs(float(row["z"]) - z) < .55:
                    last_player = tick
    if last_key is None or last_player is None or last_player <= last_key:
        raise ValueError(f"missing the original HDKEY1 pickup in {room}")


def verify_well_trace(output, end_tick):
    verify_lower_trace(output, end_tick)
    verify_hidden_key(output, "WELL", end_tick)
    path = ("DUH", "DIVER", "CROSS", "WELL", "CROSS", "DIVER", "DUH")
    position = 0
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if position < len(path) and row["room"] == path[position]:
                position += 1
    if position != len(path):
        raise ValueError("missing the original WELL swim and return")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "DUH" or end["replay"] != "0"
            or end["score"] != "5000" or end["lives"] != "3"
            or float(end["air"]) < .98):
        raise ValueError("did not return to the dry DUH corridor with the WELL key")
    verify_well_trace(output, int(end["tick"]))
