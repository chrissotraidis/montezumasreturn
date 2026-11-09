"""Pass the original hammers and collect the skull maze key in ENDOR."""

import csv
import json

from fixtures.spikes_boppers import SpikesBoppers, verify_boppers_trace


class SpikesKey(SpikesBoppers):
    def play(self):
        yield from super().play()
        yield from self.endor_key()

    def endor_key(self):
        yield from self.reach_endor()
        self.phase = "collect the original skull maze key"
        key = next((e["object"] for e in self.frame.entities.get("", ()) if self.is_key(e)), None)
        if key is None:
            raise ValueError("missing the original SKEY before pickup")
        yield from self.steer((92.83, 28.27), 2.05)
        self.checkpoint("touched the original SKEY")
        if any(e["object"] == key and e["active"] == "1" for e in self.frame.entities.get("", ())):
            raise ValueError("did not collect the original SKEY")

    def reach_endor(self, *, time_first_hammer=False):
        self.phase = "cross the original LILINK corridor"
        yield from self.steer((84.77, 8.88), .82)
        yield from self.steer((85.02, 14.45), 1.85)
        yield from self.steer((84.84, 20.62), 2.05)
        self.checkpoint("entered MCEAST", ("MCEAST",))
        yield from self.steer((85.6, 22.28), .85)
        self.phase = "pass the MCEAST swinging hammers"
        if time_first_hammer:
            yield from self.steer((86.37, 21.89), .63)
            yield from self.wait_hammer_south(87.93148)
            yield from self.steer((89.54, 21.89), 1.23)
        else:
            yield from self.steer((89.54, 22.28), 1.45)
        self.checkpoint("passed first MCEAST hammer")
        yield from self.steer((89.52, 21.89), .50)
        self.phase = "wait for the second hammer to swing south"
        yield from self.wait_hammer_south(91.16983)
        self.checkpoint("second hammer moving away")
        yield from self.steer((93.87, 21.89), 1.62)
        self.checkpoint("passed second MCEAST hammer")
        if self.f("player_x") < 93.1:
            raise ValueError("stopped at MCEAST hammers")
        yield from self.steer((95.37, 22.68), .82)
        yield from self.steer((96.12, 24.31), .84)
        yield from self.steer((96.13, 27.67), 1.32)
        self.checkpoint("entered HOEAST", ("HOEAST",))
        self.phase = "jump over the HOEAST crusher plate"
        yield from self.hold(.15, "ctrl")
        yield from self.steer((96.13, 30.42), 1.18, jump=True)
        self.checkpoint("passed HOEAST crusher")
        yield from self.steer((96.1, 32.06), .85)
        yield from self.steer((95.39, 33.72), .87)
        yield from self.steer((94.70, 34.23), .67)
        yield from self.steer((92.88, 34.23), .95)
        self.checkpoint("entered original ENDOR east balcony", ("ENDOR",))

    @staticmethod
    def is_key(entity):
        return (entity["home_room"] == "ENDOR" and entity["x"]
                and abs(float(entity["x"]) - 92.8372) < .03
                and abs(float(entity["z"]) - 28.2716) < .03)

    def wait_hammer_south(self, x):
        last = self.hammer_z(x)
        deadline = self.t + 5
        while self.t < deadline:
            z = self.hammer_z(x)
            if 22.48 < z < 22.80 and z > last:
                break
            last = z
            yield ()
        else:
            raise ValueError("MCEAST hammer did not swing south")

    def hammer_z(self, x):
        return next(float(e["z"]) for e in self.frame.entities.get("", ())
                    if e["home_room"] == "MCEAST" and e["x"] and e["y"]
                    and abs(float(e["x"]) - x) < .015 and 14.1 < float(e["y"]) < 14.8)


control = SpikesKey().control


def verify_key_trace(output, end_tick):
    verify_boppers_trace(output, end_tick)
    key_ticks = set()
    near_ticks = set()
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if row["room"] != "ENDOR":
                continue
            if SpikesKey.is_key(row) and row["id"] == "" and row["active"] == "1":
                key_ticks.add(tick)
            elif row["id"] == "PLAYER" and row["x"] and row["z"]:
                if abs(float(row["x"]) - 92.8372) < .35 and abs(float(row["z"]) - 28.2716) < .45:
                    near_ticks.add(tick)
    if not key_ticks or not near_ticks or max(near_ticks) <= max(key_ticks):
        raise ValueError("missing the original SKEY pickup on the ENDOR balcony")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "ENDOR" or end["replay"] != "0"
            or end["lives"] != "3" or end["score"] != "2500"):
        raise ValueError("did not reach the original ENDOR key balcony")
    verify_key_trace(output, int(end["tick"]))
