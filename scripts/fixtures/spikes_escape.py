"""Pass the original bull door and ride the ESCAPE wheel to CONVOY."""

import csv
import json
import math

from fixtures.spikes_endor import SpikesEndor, verify_endor_trace


class SpikesEscape(SpikesEndor):
    def after_boppers(self):
        yield from super().after_boppers()
        yield from self.pass_bull()
        yield from self.ride_escape_wheel()
        yield from self.reach_convoy()

    def pass_bull(self):
        self.phase = "wait for the bull door to finish opening"
        yield from self.wait_for(lambda: self.position("BULLDOOR", "y") > 4.013, 5)
        self.checkpoint("original bull door fully open")
        yield from self.wait_for(lambda: self.row["locomotion"] != self.rope_locomotion, .54, "up", "ctrl")
        self.phase = "run continuously through the bull door"
        yield from self.steer((89.04, 47.70), 3.50, maximum=4.10)
        self.checkpoint("passed the original bull door", ("SLIDE",))

    def ride_escape_wheel(self):
        yield from self.steer((89.04, 61.95), 4.75)
        self.checkpoint("entered the original ESCAPE chamber", ("ESCAPE",))
        for attempt in range(3):
            if (yield from self.wheel_attempt(3.45 if attempt == 0 else 2.40)):
                break
        else:
            raise ValueError("could not ride the original wheel to its upper stop")
        self.phase = "jump from the original wheel to the high shelf"
        yield from self.steer((88.94, 77.85), 1.36, jump=True, maximum=4.45)
        self.checkpoint("high ESCAPE shelf")
        if self.f("player_y") < 28.80:
            raise ValueError("missed the original high shelf")
        yield from self.steer((88.94, 84.17), 2.30)
        yield from self.steer((90.72, 84.18), 1.10)
        self.phase = "jump through the raised original ESCAPE portal"
        yield from self.steer((91.08, 84.193), 1.57, jump=True)
        self.checkpoint("entered the original LEAVE passage", ("LEAVE",))

    def wheel_attempt(self, return_seconds):
        self.phase = "line up the opening in the original wheel"
        yield from self.steer((88.93, 70.04), return_seconds)
        yield from self.wait_for(lambda: self.position("HAMSTER", "y") < -5.402, 12)
        yield from self.aim(math.pi)
        yield from self.wait_for(lambda: self.f("player_z") > 70.46, 3, "up")
        until = self.t + 1.45
        while self.t < until and self.position("HAMSTER", "y") < -5.39:
            yield from self.steer((88.94, 73.50), .026, jump=True, maximum=4.25)
        if self.position("HAMSTER", "y") < -5.39:
            return False
        self.checkpoint("boarded the original ESCAPE wheel")

        # The original tread has an opening that passes beneath Max once
        # per revolution. Keep his feet over the tread and jump the gap.
        self.phase = "keep moving inside the original wheel"
        start = self.t
        last_jump = -10
        while self.t < start + 30:
            y = self.position("HAMSTER", "y")
            if y >= 29.49:
                self.checkpoint("original wheel at the high shelf")
                return True
            rel = self.f("player_y") - y
            if self.f("player_z") < 71.80 or rel < -3.90:
                self.checkpoint("fell off the original wheel; return to its opening")
                return False
            if (rel < -2.59 and float(self.frame.entities["PLAYER"][0]["vy"]) < .95
                    and self.t - last_jump > .41 and self.t > start + .60):
                last_jump = self.t
            # Vertical path: center 12.088074, amplitude 17.5 and
            # angular speed .1367188. The wheel turns at 1.2646484.
            a = math.acos(max(-1, min(1, (12.088074 - y) / 17.5)))
            phase = (a * 1.2646484 / .1367188) % math.tau
            z = 73.27 if phase < 5.70 else 74.35
            yield from self.steer((88.94, z), .026, jump=self.t < last_jump + .14, maximum=5.30)
        return False

    def reach_convoy(self):
        self.phase = "walk the original LEAVE fruit corridor"
        yield from self.steer((105.45, 84.193), 4.80)
        yield from self.steer((110.52, 84.18), 1.85)
        yield from self.steer((110.54, 80.65), 1.58)
        self.checkpoint("reached the original CONVOY room", ("CONVOY",))
        yield from self.steer((110.58, 76.55), 1.60)
        yield from self.steer((112.30, 76.55), 1.02)
        self.checkpoint("lined up at the original conveyor platforms")


control = SpikesEscape().control


def verify_escape_trace(output, end_tick):
    verify_endor_trace(output, end_tick)
    path = ("SLIDE", "ESCAPE", "LEAVE", "CONVOY")
    current = 0
    high = False
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if current < len(path) and row["room"] == path[current]:
                current += 1
            if row["room"] == "ESCAPE":
                high |= float(row["player_y"]) > 29.0 and float(row["player_z"]) > 76.5
    low, top = math.inf, -math.inf
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["id"] == "HAMSTER" and row["home_room"] == "ESCAPE" and row["y"]:
                y = float(row["y"])
                low, top = min(low, y), max(top, y)
    if current != len(path) or not high or top - low < 34.8:
        raise ValueError("missing the original ESCAPE lift or upper passage")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "CONVOY" or end["replay"] != "0"
            or end["checkpoint"] != "1"):
        raise ValueError("did not reach the original conveyor from ESCAPE")
    verify_escape_trace(output, int(end["tick"]))
