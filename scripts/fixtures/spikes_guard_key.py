"""Collect the guarded original HDKEY1 and return to the upper corridor."""

import csv
import json
import math

from fixtures.spikes_guard_return import SpikesGuardReturn, verify_guard_return_trace
from fixtures.spikes_well import is_hidden_key, verify_hidden_key


class SpikesGuardKey(SpikesGuardReturn):
    def play(self):
        yield from super().play()
        yield from self.return_to_guard()
        yield from self.take_guard_key()
        yield from self.leave_lower()

    def return_to_guard(self):
        for x, z, seconds in ((96.94, 52.59, .73), (98.48, 51.56, .90),
                              (99.44, 49.52, .96), (99.44, 47.48, .86)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("returned from SKALLEY2 to DUH", ("DUH",))
        yield from self.steer((99.44, 42.60), 1.71)
        yield from self.hold(.13, "ctrl")
        yield from self.steer((99.44, 40.18), 1.20, jump=True)
        self.checkpoint("returned past the DUH hammer")
        for x, z, seconds in ((99.44, 34.55, 1.93), (99.44, 31.84, 1.08),
                              (101.31, 30.72, .92), (102.79, 28.58, 1.06),
                              (103.59, 25.70, 1.17), (103.58, 17.64, 2.48)):
            yield from self.steer((x, z), seconds)
        if self.room != "SKALLEY":
            for keys in self.steer((103.58, 17.64), .8):
                if self.room == "SKALLEY":
                    break
                yield keys
        self.checkpoint("returned to the north SKALLEY corridor", ("SKALLEY",))
        yield from self.steer((103.46, 14.49), 1.13)
        yield from self.steer((99.60, 14.62), 1.40)
        self.checkpoint("at the east SKALLEY ledge")
        yield from self.aim(-math.pi / 2)
        self.phase = "time the original SKALLEY skulls for the return"
        prior = self.skull_height()
        deadline = self.t + 7
        while self.t < deadline:
            height = self.skull_height()
            if 3.84 < height < 4.51 and height < prior:
                break
            prior = height
            yield ()
        else:
            raise ValueError("first return skull did not fall through its window")
        for index, (start, target) in enumerate(
            ((99.60, 96.03), (94.62, 91.09), (89.65, 86.11), (84.68, 81.14)), start=1
        ):
            if index > 1:
                yield from self.steer((start, 14.62), .81)
            yield from self.hold(.10, "up")
            yield from self.steer((target, 14.62), 1.16, jump=True, maximum=4.25)
            self.checkpoint(f"landed after reverse SKALLEY gap {index}")
            if self.f("player_y") < -.5:
                raise ValueError("missed a reverse SKALLEY landing")
        self.checkpoint("returned to FUNNEL", ("FUNNEL",))
        for x, z, seconds in ((79.73, 14.61, .75), (77.88, 15.84, .98),
                              (76.22, 17.64, .97), (74.30, 18.76, .98),
                              (74.27, 24.80, 2.0), (73.94, 26.62, .87),
                              (73.94, 28.24, .87)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("returned to north guard room after opening the bars", ("HDKEE",))

    def skull_height(self):
        return next(float(e["y"]) for e in self.frame.entities.get("", ())
                    if e["home_room"] == "SKALLEY" and e["x"] and e["y"]
                    and abs(float(e["x"]) - 95.4111) < .04
                    and abs(float(e["z"]) - 13.73362) < .06)


    def take_guard_key(self):
        self.phase = "wait for the original HDKEE bars"
        yield from self.wait_for(lambda: any(e["home_room"] == "HDKEE" and e["x"]
                                           and float(e["x"]) < 73.15
                                           for e in self.frame.entities.get("HDBAR", ())), 4.5)
        self.checkpoint("north guard-room bars still open")
        yield from self.steer((73.87, 30.98), 1.2)
        yield from self.steer((71.82, 30.98), .96)
        self.checkpoint("approached the hidden-key guard")
        yield from self.fight_guard()
        approach = math.hypot(self.f("player_x") - 64.30, self.f("player_z") - 30.97)
        yield from self.steer((64.30, 30.97), max(2.48, approach / 3.8 + .8))
        key = next((e["object"] for e in self.frame.entities.get("", ())
                    if is_hidden_key(e, "HDKEE")), None)
        if key is None:
            raise ValueError("original guard key was not found")
        yield from self.hold(.12, "ctrl")
        yield from self.steer((63.48, 30.98), 1.15, jump=True)
        self.checkpoint("touched the original guarded HDKEY1")
        if any(e["object"] == key and e["active"] == "1" for e in self.frame.entities.get("", ())):
            raise ValueError("did not collect the original guarded HDKEY1")

    def fight_guard(self):
        end = self.t + 95
        punch = -4
        saw = False
        while self.t < end:
            e = self.enemy("SKG_GUARD")
            if not e:
                if saw:
                    return
                yield ()
                continue
            saw = True
            if float(e["health"]) <= 0:
                yield from self.hold(.6)
                self.checkpoint("defeated original guard")
                return
            x, _, z, yaw = self.xyzh()
            dx, dz = float(e["x"]) - x, float(e["z"]) - z
            distance = math.hypot(dx, dz)
            angle = math.remainder(math.atan2(dx, -dz) - yaw, math.tau)
            keys = []
            if abs(angle) > .11:
                keys.append("right" if angle > 0 else "left")
            if distance > 1.08 and abs(angle) < .52:
                keys.append("up")
            elif distance < .58 and abs(angle) < .65:
                keys.append("down")
            if distance < 1.47 and abs(angle) < .40 and self.t > punch + .25:
                punch = self.t
            if self.t < punch + .092:
                keys.append("shift")
            yield keys
        raise ValueError("original HDKEE guard did not fall")

    def leave_lower(self):
        yield from self.steer((73.93, 30.98), 3.46)
        yield from self.steer((73.94, 30.12), .55)
        yield from self.hold(.12, "ctrl")
        yield from self.steer((73.94, 28.25), 1.09, jump=True)
        yield from self.steer((73.94, 26.63), .92)
        self.checkpoint("returned through the raised HDKEE bars", ("FUNNEL",))
        yield from self.steer((74.66, 24.96), .79)
        yield from self.steer((74.68, 22.72), 1.02)
        self.phase = "use the original FUNNEL return bumper"
        for keys in self.steer((79.53, 22.72), 2.32):
            if self.room == "ELBOW" and self.f("player_x") > 78.96:
                break
            yield keys
        self.checkpoint("returned above the original FUNNEL", ("ELBOW",))
        yield from self.steer((81.56, 22.29), 1.18)
        yield from self.steer((85.64, 21.89), 1.51)
        self.checkpoint("back west of the original hammers with both hidden keys", ("MCEAST",))



control = SpikesGuardKey().control


def verify_guard_key_trace(output, end_tick):
    verify_guard_return_trace(output, end_tick)
    verify_hidden_key(output, "HDKEE", end_tick)
    guard_dead = bounced = False
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["home_room"] == "HDKEE" and row["id"] == "SKG_GUARD" and row["health"]:
                guard_dead |= float(row["health"]) <= 0
            if row["room"] == "FUNNEL" and row["id"] == "PLAYER" and row["vy"]:
                bounced |= float(row["vy"]) > 20
    if not guard_dead or not bounced:
        raise ValueError("missing the original guard defeat or FUNNEL return bumper")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "MCEAST" or end["replay"] != "0"
            or end["score"] != "10000" or end["lives"] != "3"
            or not 85.3 < float(end["player_x"]) < 85.9):
        raise ValueError("did not return to the original upper corridor with both hidden keys")
    verify_guard_key_trace(output, int(end["tick"]))
