"""Defeat the original Spikes 'n' Skulls guard and open the submerged passage."""

import csv
import json
import math

from fixtures.temple_boss import TempleBoss
from fixtures.cat_caves import CatCaves
from fixtures.steering import steer_world


class SpikesOpening(TempleBoss):
    steer = steer_world
    enemy = CatCaves.enemy
    fight_limits = CatCaves.fight_limits

    def play(self):
        yield from self.wait_for(lambda: self.room == "FOYA" and self.f("player_y") < 6.58,12)
        self.checkpoint("landed in the original Spikes and Skulls entrance",("FOYA",))
        yield from self.steer((3.5,1.28),3.5)
        self.checkpoint("approached the skull guard",("FOYA",))
        self.phase = "defeating the original entrance skull guard"
        yield from CatCaves.fight(self, "SKG_ENTER", 1500, 115)
        yield from self.wait_for(lambda: self.f("score") >= 1500, 5)
        self.checkpoint("defeated the original entrance skull guard")
        yield from self.steer((17.1,1.68),4.5)
        yield from self.steer((22.65,1.7),2.1,jump=True)
        self.checkpoint("entered WORKS",("WORKS",))
        yield from self.steer((26.1,1.7),1.4)
        self.checkpoint("original WORKS passage")
        yield from self.water_button()
        yield from self.top_button()

    def water_button(self):
        self.phase = "step off the south side of the WORKS ledge"
        for keys in self.steer((27.8, 3.72), 1.9):
            if self.row["locomotion"] in ("2", "3"):
                break
            yield keys
        yield from self.wait_for(lambda: self.row["locomotion"] in ("2", "3"), 2.2)
        self.checkpoint("splashed into WORKS")
        self.phase = "press the original underwater button"
        until = self.t + 14
        while self.t < until and self.height("WATWORKS") < 3.85:
            yield from self.swim_to(30.96, 1.88, 2.67, .026)
        self.checkpoint("underwater button and rising WORKS pool")
        if self.height("WATWORKS") < 3.85:
            raise ValueError("failed to press the original submerged button")

    def top_button(self):
        self.phase = "rise with the WORKS water"
        until = self.t + 17
        while self.t < until and self.f("player_y") < 17.55:
            yield from self.swim_to(29.36, 18.30, 2.10, .026)
        self.checkpoint("high in the WORKS shaft")
        if self.f("player_y") < 17.4:
            raise ValueError("did not rise in the WORKS shaft")
        self.phase = "enter the north upper WORKS alcove"
        until = self.t + 8
        while self.t < until and self.f("player_z") > -.65:
            yield from self.swim_to(29.38, 18.21, -.77, .026)
        self.checkpoint("in the upper WORKS button alcove")
        if self.f("player_z") > -.65:
            raise ValueError("missed the upper WORKS button alcove")
        # Approach the center; the rim obstructs a vertical rise from the corner.
        self.phase = "float up at the upper WORKS button"
        until = self.t + 12
        while self.t < until and self.f("player_y") < 19.52:
            yield from self.swim_to(29.38, 19.61, -.77, .026)
        self.checkpoint("near the raised water surface")
        until = self.t + 3.0
        while self.t < until and math.hypot(self.f("player_x") - 29.38, self.f("player_z") + .77) > .09:
            yield from self.swim_to(29.38, self.f("player_y"), -.77, .026)
        self.checkpoint("centered below upper WORKS button")
        yield from self.press_top_button()
        self.checkpoint("pressed the upper WORKS button")
        if self.active("WORKSMASK") or not self.active("EXITDOWN"):
            raise ValueError("upper WORKS button did not open the lower passage")

    def press_top_button(self):
        yield from ()

    def active(self, name):
        return any(e["active"] == "1" for e in self.frame.entities.get(name, ()))

    def control(self, frame):
        if not frame.campaign:
            return ()
        self.frame = frame
        if (self.row["level"] != "t2" or self.row["replay"] != "0"
                or self.row["lives"] != "3"):
            raise ValueError("expected the original Spikes 'n' Skulls opening with all three lives")
        return next(self.plan, None)

    def height(self, name):
        return next(float(e["y"]) for e in self.frame.entities[name] if e["y"])

    def swim_to(self, tx, ty, tz, duration):
        end = self.t + duration
        while self.t < end:
            x, y, z, yaw = self.xyzh()
            dx, dy, dz = tx - x, ty - y, tz - z
            distance = math.hypot(dx, dz)
            a = math.remainder(math.atan2(dx, -dz) - yaw, math.tau)
            desired_pitch = max(-1.54, min(1.54, math.atan2(dy, distance)))
            pitch = desired_pitch - self.f("pitch")
            keys = []
            if abs(a) > .08 and distance > .1:
                keys.append("right" if a > 0 else "left")
            if abs(pitch) > .08:
                keys.append("down" if pitch > 0 else "up")
            if abs(a) < .4 and abs(pitch) < .45 and math.hypot(distance, dy) > .16:
                keys.append("ctrl")
            yield keys


control = SpikesOpening().control


def verify_opening_trace(output, end_tick):
    states = {key: set() for key in ("FOYAMASK", "WORKSMASK", "EXITUP", "EXITDOWN")}
    low, high = None, None
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            name = row["id"]
            if name in states:
                states[name].add(row["active"])
            elif name == "WATWORKS" and row["y"]:
                y = float(row["y"])
                low = y if low is None else min(low, y)
                high = y if high is None else max(high, y)
    if any(state != {"0", "1"} for state in states.values()) or low is None or high - low < 15.9:
        raise ValueError("missing the original guard door, water rise, or underwater door opening")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "WORKS" or end["score"] != "1500"
            or end["lives"] != "3" or end["replay"] != "0" or float(end["player_y"]) < 20):
        raise ValueError("did not reach the upper button from the original Spikes 'n' Skulls start")
    verify_opening_trace(output, int(end["tick"]))
