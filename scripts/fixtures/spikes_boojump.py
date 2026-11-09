"""Reach the south side of the guarded key room over the original BOOJUMP pads."""

import csv
import json

from fixtures.spikes_south import SpikesSouth, verify_south_trace


class SpikesBooJump(SpikesSouth):
    def play(self):
        yield from super().play()
        yield from self.cross_boojump()

    def cross_boojump(self):
        yield from self.steer((76.22, 52.79), .61)
        yield from self.steer((75.07, 51.34), .83)
        yield from self.steer((73.81, 49.08), 1.04)
        yield from self.steer((73.79, 47.44), .78)
        self.checkpoint("at the south BOOJUMP ledge")
        yield from self.aim(0)
        yield from self.hold(.12, "up")
        self.phase = "jump onto the south rotating pad"
        start = self.t
        while self.t < start + 3:
            if self.f("player_y") < -7.15:
                raise ValueError("fell below the first rotating pad")
            yield from self.steer((73.79, 45.35), .026, jump=self.t < start + .72, maximum=4.25)
        self.checkpoint("landed on the south rotating pad")
        if self.f("player_y") < -3.1 or abs(self.f("player_z") - 45.35) > .2:
            raise ValueError("did not land on the original south rotating pad")

        # Its north edge gives enough run-up to jump past the second pad.
        # Landing on the second pad in this phase would launch Max south.
        self.phase = "move to the north lip of the first rotating pad"
        yield from self.wait_for(lambda: self.f("player_z") < 44.80, .85, "up")
        self.checkpoint("takeoff from the north side of the first rotating pad")
        self.phase = "jump past the outward-facing second pad"
        yield from self.wait_for(lambda: self.f("player_z") < 39.48, 2.4, "up", "ctrl")
        yield from self.steer((73.79, 39.27), .37)
        self.checkpoint("landed on the north BOOJUMP ledge")
        if self.f("player_y") < -4.7:
            raise ValueError("missed the north BOOJUMP ledge")
        yield from self.steer((73.81, 38.42), .83)
        self.checkpoint("entered HDKEE from the south", ("HDKEE",))


control = SpikesBooJump().control


def verify_boojump_trace(output, end_tick):
    verify_south_trace(output, end_tick)
    landed = False
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["room"] == "BOOJUMP":
                z, y = float(row["player_z"]), float(row["player_y"])
                landed |= abs(z - 45.35) < .2 and -3.0 < y < -2.6
    if not landed:
        raise ValueError("missing the first original BOOJUMP pad")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "HDKEE" or end["replay"] != "0"
            or end["score"] != "8000" or end["lives"] != "3"
            or not 38.2 < float(end["player_z"]) < 38.7):
        raise ValueError("did not reach the south guard-room entrance")
    verify_boojump_trace(output, int(end["tick"]))
