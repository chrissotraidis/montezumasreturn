"""Install the normal Lair fuse and cross the original bridge.

Use the same telemetry settings as lair_fuse_return.py, plus FUSE* and BEGIN2.
"""

import csv
import json

from fixtures.lair_fuse_return import LairFuseReturn


class LairBridge(LairFuseReturn):
    def play(self):
        yield from super().play()
        yield from self.install_fuse_and_cross()

    def install_fuse_and_cross(self):
        if self.room == "STBHAL2T":
            # Jump over the lip at the base of the drop shaft.
            yield from self.hold(.64, "x", "ctrl")
            yield from self.exact(-43.44, 39.75, .75)
        self.checkpoint("returned to the upper fuse socket approach", ("BEGINT",))
        yield from self.fight_guard("BEGIN2", -45.05, -41.9, 38.22, 46.75)
        yield from self.aim(1.57)
        score = self.f("score")
        yield from self.exact(-43.45, 46.61, 3.1)
        self.checkpoint("placed the fuse in its socket", ("BEGINT",))
        if self.f("score") != score + 500 or self.active("FUSEZ"):
            raise ValueError("did not trigger the original 500-point fuse socket")
        yield from self.hold(5.1)
        yield from self.exact(-43.45, 57.3, 4.6)
        self.checkpoint("crossed the original rotating bridge", ("BEGINT",))
        if self.f("player_y") < 3.6 or self.f("player_z") < 56:
            raise ValueError("did not reach the bridge's far ledge")
        yield from self.exact(-43.45, 65.9, 3.15)
        self.checkpoint("entered the boss approach hall", ("RETHALLT",))


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "RETHALLT" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or int(row["score"]) != 9200):
        raise ValueError("did not install the original Lair fuse and cross the bridge with three lives")
    enabled_fuse, disabled_socket = set(), set()
    with (output / "entities.csv").open(newline="") as source:
        for entity in csv.DictReader(source):
            if entity["room"] != "BEGINT" or entity["home_room"] != "BEGINT":
                continue
            if entity["id"] == "FUSEY" and entity["active"] == "1":
                enabled_fuse.add(entity["tick"])
            if entity["id"] == "FUSEZ" and entity["active"] == "0":
                disabled_socket.add(entity["tick"])
    if not (enabled_fuse & disabled_socket):
        raise ValueError("missing the original socket action installing the fuse")


control = LairBridge().control
