"""Take both hidden keys through the original maze and collect the brass ring."""

import csv
import json

from fixtures.spikes_guard_key import SpikesGuardKey, verify_guard_key_trace
from fixtures.spikes_maze import SpikesMaze, verify_maze_trace


class SpikesRing(SpikesGuardKey):
    open_maze = SpikesMaze.open_maze
    maze_skull = SpikesMaze.maze_skull
    reach_mazer = SpikesMaze.reach_mazer
    maze_turn = SpikesMaze.maze_turn

    def play(self):
        yield from super().play()
        yield from self.return_to_maze()
        yield from self.unlock_ring()

    def return_to_maze(self):
        yield from self.leave_mceast_west()
        yield from self.return_over_boppers()
        yield from self.return_to_beach()
        yield from self.maze_branch()
        yield from self.open_maze()
        yield from self.reach_mazer()

    def unlock_ring(self):
        self.phase = "install the first hidden key at the west pedestal"
        yield from self.steer((53.30, -48.23), 1.03)
        yield from self.wait_for(lambda: self.keyhole_height("KEY1", 53.415) > 17.55, 10)
        self.checkpoint("first original keyhole raised")
        self.phase = "install the second hidden key at the west pedestal"
        yield from self.steer((54.44, -48.26), 1.05)
        yield from self.wait_for(lambda: self.keyhole_height("KEY2", 54.440) > 17.65, 10)
        self.checkpoint("second original keyhole raised")
        yield from self.steer((56.24, -48.29), .98)
        yield from self.hold(.13, "ctrl")
        yield from self.steer((57.98, -48.29), 1.07, jump=True)
        if self.active("RING"):
            raise ValueError("the original brass ring did not get collected")
        self.checkpoint("collected the original brass ring")

    def keyhole_height(self, name, x):
        return next(float(e["y"]) for e in self.frame.entities[name]
                    if e["home_room"] == "MAZER" and e["x"] and e["y"]
                    and abs(float(e["x"]) - x) < .12)


control = SpikesRing().control


def verify_ring_trace(output, end_tick):
    verify_guard_key_trace(output, end_tick)
    verify_maze_trace(output, end_tick)
    raised = set()
    ring = set()
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["home_room"] != "MAZER" or not row["y"]:
                continue
            if row["id"] == "RING":
                ring.add(row["active"])
            if (row["id"] == "KEY1" and float(row["y"]) > 17.55
                    or row["id"] == "KEY2" and float(row["y"]) > 17.65):
                raised.add(row["id"])
    if raised != {"KEY1", "KEY2"} or ring != {"1", "0"}:
        raise ValueError("missing the original two keyholes or brass ring pickup")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "MAZER" or end["replay"] != "0"
            or end["score"] != "10000" or end["lives"] != "3"
            or not 57.5 < float(end["player_x"]) < 58.2):
        raise ValueError("did not collect the original brass ring")
    verify_ring_trace(output, int(end["tick"]))
