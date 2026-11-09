"""Return from the brass ring to the original water key on the west balcony."""

import csv
import json

from fixtures.spikes_maze_return import SpikesRingReturn
from fixtures.spikes_ring import SpikesRing, verify_ring_trace


class SpikesWaterKey(SpikesRingReturn, SpikesRing):
    def __init__(self):
        super().__init__()
        self.in_maze_return = False
        self.recovered = False

    def play(self):
        yield from super().play()
        self.in_maze_return = True
        yield from self.leave_maze()
        self.in_maze_return = False
        yield from self.maze_to_ball()
        yield from self.cross_boppers()
        yield from self.after_boppers()

    def from_beach_respawn(self):
        self.checkpoint("original BEACH respawn after collecting the brass ring", ("BEACH",))
        yield from self.steer((51.115, -7.53), 3.2)
        yield from self.board_platform()
        yield from self.cross_boppers()
        yield from self.after_boppers()

    def after_boppers(self):
        yield from self.get_water_key()

    def control(self, frame):
        if not frame.campaign:
            return ()
        self.frame = frame
        if self.row["level"] != "t2" or self.row["replay"] != "0" or self.row["lives"] == "0":
            raise ValueError("expected live original Spikes 'n' Skulls")
        if self.in_maze_return and not self.recovered and self.row["lives"] == "2":
            if self.room != "BEACH":
                return ()
            self.in_maze_return = False
            self.recovered = True
            self.plan = self.from_beach_respawn()
        return next(self.plan, None)

    def get_water_key(self):
        for x,z,t in ((84.77,8.88,.82),(85.02,14.45,1.85),(84.84,20.62,2.05),(85.6,22.28,.85),
                      (83.62,22.30,.91),(81.28,22.31,1.04),(79.52,22.64,.91),
                      (79.03,23.62,.74),(77.93,24.02,.69),(76.72,24.68,.72),
                      (76.05,26.55,.91),(75.78,27.63,.71)):
            yield from self.steer((x,z),t)
        self.checkpoint("entered original MCWEST",("MCWEST",))
        yield from self.west_hammers(reverse=False)
        for x,z,t in ((76.27,35.71,.97),(78.19,36.05,.98),(80.18,36.06,1.03),
                      (81.03,35.64,.70),(81.73,34.61,.72),(82.08,33.78,.61)):
            yield from self.steer((x,z),t)
        self.checkpoint("entered original HOWEST",("HOWEST",))
        self.phase="jump the west crusher plate"
        yield from self.hold(.12,"ctrl")
        yield from self.steer((82.08,31.46),1.18,jump=True)
        for x,z,t in ((82.25,30.62,.65),(83.03,29.43,.69),(84.05,28.73,.78),
                      (85.26,28.73,.75)):
            yield from self.steer((x,z),t)
        self.checkpoint("entered original Endor west balcony",("ENDOR",))
        key=next((e["object"] for e in self.frame.entities.get("",())
                  if self.is_water_key(e) and e["active"]=="1"),None)
        if not key:
            raise ValueError("original WATKEY was not visible")
        yield from self.steer((85.24,42.43),5.3)
        self.checkpoint("touched the original WATKEY")
        if any(e["object"]==key and e["active"]=="1" for e in self.frame.entities.get("",())):
            raise ValueError("did not collect original WATKEY")
        for x,z,t in ((85.26,28.73,4.7),(84.05,28.73,.80),(83.03,29.43,.74),
                      (82.25,30.62,.70),(82.08,31.45,.65)):
            yield from self.steer((x,z),t)
        self.checkpoint("returned to original HOWEST",("HOWEST",))
        yield from self.hold(.12,"ctrl")
        yield from self.steer((82.08,33.78),1.18,jump=True)
        for x,z,t in ((81.73,34.61,.70),(81.03,35.64,.72),(80.18,36.06,.78),
                      (78.19,36.05,.95),(76.22,35.75,.90),(75.83,34.26,.84)):
            yield from self.steer((x,z),t)
        self.checkpoint("returned to original MCWEST",("MCWEST",))
        yield from self.west_hammers(reverse=True)
        for x,z,t in ((75.78,26.90,.72),(76.72,24.68,1.01),(77.93,24.02,.72),
                      (79.03,23.62,.66),(79.52,22.64,.72),(80.90,22.31,.84)):
            yield from self.steer((x,z),t)
        self.checkpoint("returned to upper ELBOW with WATKEY",("ELBOW",))

    @staticmethod
    def is_water_key(e):
        return (e["home_room"] == "ENDOR" and e["x"] and e["y"] and e["z"]
                and abs(float(e["x"]) - 85.2393) < .18
                and abs(float(e["z"]) - 42.4260) < .18
                and 12.91 < float(e["y"]) < 13.48)

    def west_hammers(self,*,reverse):
        self.phase="pass both original MCWEST hammers"
        if reverse:
            for x,z,t in ((75.92,32.23,.80),(75.96,30.15,1.04),(75.92,27.76,1.18)):
                yield from self.steer((x,z),t)
        else:
            for x,z,t in ((75.92,29.31,.83),(75.92,30.32,.62),(75.92,33.85,1.57)):
                yield from self.steer((x,z),t)


control = SpikesWaterKey().control


def verify_water_key_trace(output, end_tick):
    verify_ring_trace(output, end_tick)
    last_key_tick = last_player_tick = None
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if row["id"] == "" and SpikesWaterKey.is_water_key(row) and row["active"] == "1":
                last_key_tick = tick
            if row["room"] == "ENDOR" and row["id"] == "PLAYER" and row["x"] and row["z"]:
                if abs(float(row["x"]) - 85.24) < .38 and abs(float(row["z"]) - 42.43) < .47:
                    last_player_tick = tick
    if last_key_tick is None or last_player_tick is None or last_player_tick <= last_key_tick:
        raise ValueError("missing original WATKEY pickup")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "ELBOW" or end["replay"] != "0"
            or int(end["score"]) < 11000 or end["lives"] not in ("2", "3")):
        raise ValueError("did not bring the original WATKEY back to ELBOW")
    verify_water_key_trace(output, int(end["tick"]))
