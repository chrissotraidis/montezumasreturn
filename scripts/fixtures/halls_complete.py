"""Finish the original Halls layout and verify its exit event."""

import csv
import math

from fixtures.halls_boss_exit import HallsBossExit
from fixtures.halls_boss_fight import HallsBossFight


class HallsComplete(HallsBossFight, HallsBossExit):
    def visible_arena_objects(self):
        return {row["object"]: row for row in self.frame.entities.get("", ())
                if row["home_room"] in ("MROOM", "MROOMX") and row["active"] == "1"
                and row["x"] and row["y"] and row["z"]}

    def take_montezuma_key(self):
        self.checkpoint("at the original Montezuma arena", ("MROOM", "MROOMX"))
        score = int(self.row["score"])
        existing = set(self.visible_arena_objects())
        yield from self.steer((19.8, -175.54), 1.7)
        yield from self.aim(math.pi / 2)
        self.phase = "fighting the original Montezuma"
        yield from self.head_kicks(280)
        self.phase = "waiting for the original key factory"
        yield from self.wait_for(lambda: int(self.row["score"]) == score + 10000
                                 and bool(set(self.visible_arena_objects()) - existing), 15)
        self.checkpoint("Montezuma defeated; original key appeared")

        # The original anonymous factory product appears after the death
        # animation. Track it as it settles rather than assuming a drop point.
        end = self.t + 14
        key = None
        while self.t < end:
            objects = self.visible_arena_objects()
            if int(self.row["score"]) == score + 11000 and key and key not in objects:
                self.checkpoint("collected the original Montezuma key")
                return
            if key is None:
                key = next((obj for obj, row in objects.items()
                            if obj not in existing and 13 < float(row["x"]) < 36
                            and -185 < float(row["z"]) < -165), None)
            if key not in objects:
                yield ()
                continue
            pos = objects[key]
            yield from self.steer((float(pos["x"]), float(pos["z"])), .025)
        raise ValueError("did not collect the original Montezuma key")

    def play(self):
        yield from super().play()
        yield from self.take_montezuma_key()
        yield from self.return_boss_key()
        yield from self.finish_halls()


control = HallsComplete().control


def verify(output):
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["level"] == "wood" and row["room"] == "WSTART"
                   and row["state"] == "4" and row["exit_flag"] == "1"
                   and row["level_mode"] == "0" and row["replay"] == "0"
                   for row in csv.DictReader(file)):
            raise ValueError("did not observe the original Halls finish")
