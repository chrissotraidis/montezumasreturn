"""Climb the south HDKEE stairs and open the north guard-room bars."""

import csv
import json

from fixtures.spikes_boojump import SpikesBooJump, verify_boojump_trace


class SpikesGuardSwitch(SpikesBooJump):
    def play(self):
        yield from super().play()
        yield from self.press_guard_switch()

    def press_guard_switch(self):
        self.phase = "climb the lowest guard-room stair"
        yield from self.steer((73.81, 33.50), 2.7, jump=True)
        yield from self.steer((73.81, 32.83), .95)
        self.checkpoint("at the lower HDKEE stair")
        if self.f("player_y") < -2.66:
            raise ValueError("missed the lowest original HDKEE stair")

        for target, height in ((35.30, -1.72), (34.14, -.76), (33.37, .28)):
            self.phase = f"jump the next HDKEE stair toward z={target}"
            yield from self.hold(.15)
            yield from self.hold(.18, "ctrl")
            yield from self.steer((73.81, target), .94, jump=True)
            yield from self.hold(.15)
            self.checkpoint("landed on next HDKEE stair")
            if self.f("player_y") < height:
                raise ValueError("missed an original HDKEE stair")

        yield from self.steer((73.81, 32.79), .81)
        self.phase = "wait for the original HDKEE bars to open"
        yield from self.wait_for(lambda: any(e["home_room"] == "HDKEE" and e["x"]
                                           and float(e["x"]) < 73.15
                                           for e in self.frame.entities.get("HDBAR", ())), 4.5)
        self.checkpoint("opened the original HDKEE bars from the south")


control = SpikesGuardSwitch().control


def verify_guard_switch_trace(output, end_tick):
    verify_boojump_trace(output, end_tick)
    states = set()
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["home_room"] == "HDKEE" and row["id"] == "HDBAR" and row["x"]:
                x = float(row["x"])
                if x < 73.15:
                    states.add("open")
                if 73.53 < x < 73.58:
                    states.add("closed")
    if states != {"closed", "open"}:
        raise ValueError("missing the original guard-room bars opening")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "HDKEE" or end["replay"] != "0"
            or end["score"] != "8500" or end["lives"] != "3"
            or float(end["player_y"]) < .28 or float(end["player_z"]) > 33.5):
        raise ValueError("did not reach the guard-room button from the south")
    verify_guard_switch_trace(output, int(end["tick"]))
