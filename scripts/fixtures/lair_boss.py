"""Defeat HOT and reach the real finish in the stock UNX boss layout."""

import csv
import math

from fixtures.temple_waterway import Temple


class LairBoss(Temple):
    def control(self, frame):
        if not frame.campaign or "PLAYER" not in frame.entities:
            return ()
        self.frame = frame
        if self.row["level"] != "unx" or self.row["replay"] != "0" or self.row["lives"] == "0":
            raise ValueError("expected the stock Lavalord boss layout with live inputs")
        return next(self.plan, None)

    def mine(self):
        return next((row for row in self.frame.entities.get("LAVABALLPARENT", ())
                     if row["active"] == "1" and row["x"]), None)

    def steer(self, target_x, target_z):
        x, _, z, yaw = self.xyzh()
        player = self.frame.entities["PLAYER"][0]
        vx = max(-3.7, min(3.7, (target_x - x) * 6)) - float(player["vx"])
        vz = max(-3.7, min(3.7, (target_z - z) * 6)) - float(player["vz"])
        forward = vx * math.sin(yaw) - vz * math.cos(yaw)
        right = vx * math.cos(yaw) + vz * math.sin(yaw)
        keys = []
        if abs(forward) > .30:
            keys.append("up" if forward > 0 else "down")
        if abs(right) > .28:
            keys.append("x" if right > 0 else "z")
        return keys

    def settle(self, x, z, seconds):
        end = self.t + seconds
        while self.t < end:
            yield self.steer(x, z)

    def fight_hot(self):
        start_score = self.f("score")
        approach = (-68.43, 119.25)
        yield from self.settle(*approach, 1.4)
        for _ in range(9):
            # Meet the newly thrown mine down the hall; meeting it near the
            # hand tends to deflect it sideways off the bridge.
            end = self.t + 15
            while self.t < end and self.f("score") < start_score + 5000:
                mine = self.mine()
                if mine and float(mine["z"]) > 126 and float(mine["vz"]) < -5:
                    break
                yield self.steer(*approach)
            end = self.t + 5
            while self.t < end and self.f("score") < start_score + 5000:
                mine = self.mine()
                x, z = -68.43, 126.6
                if mine:
                    mx, my, mz, vx, vz = (float(mine[k]) for k in ("x", "y", "z", "vx", "vz"))
                    if 126.95 < mz < 133 and abs(mx + 68.42) < 3.7 and abs(vx) < .6 and abs(vz) < .55:
                        break
                    if (my > 55 and abs(mx + 68.42) < 1.22 and 118.3 < mz < 126.96 and
                            .6 < mz - self.f("player_z") < 3.5):
                        x = max(-69.15, min(-67.68, mx + .38 * (mx + 68.42)))
                        z = min(mz + .60, 126.65)
                yield self.steer(x, z)
            # Let the stock explosion run while the player is out of range.
            yield from self.settle(*approach, 2.8)
            end = self.t + 8
            while self.mine() and self.t < end and self.f("score") < start_score + 5000:
                yield self.steer(*approach)
            self.checkpoint("mine attempt ended")
            if self.f("score") >= start_score + 5000:
                self.checkpoint("defeated the Lavalord with his own mines")
                return
        raise ValueError("the original Lavalord death action did not award 5,000 points")

    def descend_to_exit(self, room):
        yield from self.settle(-68.41, 141.5, 7)
        end = self.t + 7
        while self.t < end and not (self.room == room and self.f("player_y") < 42):
            yield self.steer(-68.41, 156.36)
        self.checkpoint("falling toward the original finish", (room,))
        if self.f("player_y") >= 42:
            raise ValueError("missed the Lavalord exit shaft")

    def play(self):
        yield from self.hold(2)
        self.checkpoint("started the alternate Lavalord layout", ("SURFACEX",))
        yield from self.fight_hot()
        yield from self.descend_to_exit("UNDONEX")


def verify(output):
    with (output / "campaign.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            if (row["level"] == "unx" and row["room"] == "UNDONEX" and row["replay"] == "0" and
                    row["campaign_enabled"] == "0" and row["state"] == "4" and
                    row["exit_flag"] == "1" and int(row["score"]) == 5000 and row["lives"] == "3"):
                return
    raise ValueError("the original alternate Lavalord exit did not dispatch results")


control = LairBoss().control
