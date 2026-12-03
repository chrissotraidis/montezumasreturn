"""Reach the original Rat Race placement key through the sweep room and well.

Use rat_washer.py's telemetry settings, adding ATEKEY to --entity-ids.
"""

import csv
import json

from fixtures.rat_washer import RatWasher


class RatKey(RatWasher):
    def play(self):
        yield from super().play()
        yield from self.get_placement_key()

    def player_v(self, axis):
        return float(self.frame.entities["PLAYER"][0]["v" + axis])

    def beam_supported(self, z):
        # A moving rod can briefly support the player above the static beam.
        return (abs(self.f("player_z") - z) < .56 and 28.65 < self.f("player_y") < 29.55 and
                abs(self.player_v("y")) < .28)

    def cross_sweep(self):
        self.phase = "stepping onto the original sweep room bumper"
        end = self.t + 2.5
        while self.t < end and self.row["locomotion"] != "5":
            yield self.steer(138.2, -22.28)
        if self.row["locomotion"] != "5":
            raise ValueError("missed the original sweep rope")
        self.checkpoint("caught the original moving sweep rope")
        yield from self.aim(0)
        self.phase = "swinging north onto the first crossbeam"
        yield from self.wait_for(lambda: self.f("player_z") < -22.42 and self.player_v("z") < -1.20 and
                                self.player_v("y") > .45, 6, "up")
        yield from self.hold(.095, "ctrl", "up")

        self.phase = "landing from the rope onto the first crossbeam"
        end = self.t + .85
        while self.t < end:
            if self.beam_supported(-24.15):
                break
            yield self.steer(138.24, -24.15)
        else:
            raise ValueError("missed the first original sweep beam")
        self.checkpoint("landed on the first original sweep beam")

        for z in (-27.00, -29.85, -32.72, -35.54):
            yield from self.jump_sweep_beam(138.24, z)
        yield from self.point(138.34, -38.91, 1.65)
        self.checkpoint("crossed the original sweep corridor", ("SWEEP",))

    def jump_sweep_beam(self, x, z, timeout=1.62):
        self.phase = f"jumping to original sweep beam {z}"
        start = self.t
        while self.t < start + timeout:
            keys = self.steer(x, z)
            if self.t < start + .60:
                keys.append("ctrl")
            yield keys
            if self.t > start + .62 and self.beam_supported(z):
                break
        else:
            self.checkpoint("missed the next original beam")
            raise ValueError("missed an original sweep beam")
        self.checkpoint(f"landed on original sweep beam {z}")

    def get_placement_key(self):
        score = self.f("score")
        yield from self.cross_sweep()
        yield from self.point(138.34, -42.06, 1.2)
        self.checkpoint("entered TOWELL", ("TOWELL",))
        for x, z, duration in ((137.87, -43.35, .63), (136.52, -44.39, .82), (134.08, -45.08, 1.03),
                               (132.71, -45.90, .72), (132.72, -47.35, .74)):
            yield from self.point(x, z, duration)
        self.checkpoint("entered the original descending passage", ("TOOWELL",))
        yield from self.point(132.72, -50.67, 1.32)
        self.checkpoint("entered the original drop shaft approach", ("INTOIT",))

        # Go around the raised well to the launch pad on its west side.
        yield from self.point(132.40, -50.02, .65)
        yield from self.point(124.64, -50.03, 2.75)
        self.checkpoint("reached the west side of the raised original well")
        self.phase = "launching from the original well bumper"
        end = self.t + 2.0
        while self.t < end and self.f("player_y") < 28.31:
            yield self.steer(124.62, -51.80)
        self.checkpoint("rose above the well rim")
        if self.f("player_y") < 28.3:
            raise ValueError("missed the original well bumper")
        yield from self.point(128.26, -51.78, 1.40)

        self.phase = "falling into the original placement key"
        yield from self.wait_for(lambda: self.room == "PURDIE" and self.f("score") >= score + 1000 and
                                self.key_taken(), 3)
        self.checkpoint("collected the original placement key", ("PURDIE",))

    def key_taken(self):
        rows = self.frame.entities.get("ATEKEY", ())
        return bool(rows) and all(row["active"] == "0" for row in rows)


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "PURDIE" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) < 1000):
        raise ValueError("did not reach the original placement key")
    saw_key = False
    with (output / "entities.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            if row["id"] != "ATEKEY" or row["home_room"] != "PURDIE" or row["room"] != "PURDIE":
                continue
            if row["active"] == "1":
                saw_key = True
            elif saw_key:
                return
    raise ValueError("the original placement key did not deactivate after pickup")


control = RatKey().control
