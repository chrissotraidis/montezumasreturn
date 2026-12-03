"""Complete the original normal Rat Race using ordinary keyboard input.

Leave --close-on-stop off so the original finish and profile save can run
after the controller releases all keys in the exit shaft.
"""

import csv
import math

from audit_profile import inspect, read_profile
from fixtures.rat_boss import RatBoss
from fixtures.rat_spiral_ascent import RatSpiralAscent
from verify_native_profile import PLAYER


class RatComplete(RatSpiralAscent):
    arena = False
    mount_island = RatBoss.mount_island
    remount_island = RatBoss.remount_island
    mount_from_floor = RatBoss.mount_from_floor
    fight_on_island = RatBoss.fight_on_island
    exit_arena = RatBoss.exit_arena

    def control(self, frame):
        if not self.arena:
            return super().control(frame)
        row = frame.campaign
        if not row or row["level"] != "christ" or "PLAYER" not in frame.entities:
            return ()
        self.frame = frame
        if self.f("lives") < 1:
            raise ValueError("lost all lives in the original Rat Race arena")
        return next(self.plan, None)

    def play(self):
        yield from super().play()
        yield from self.finish_flower_route()

    def finish_flower_route(self):
        yield from self.climb_south_fork()
        yield from self.install_flower_key()
        for attempt in range(3):
            try:
                yield from self.cross_flowers()
            except ValueError:
                if attempt == 2 or self.room != "FLOWER" or self.f("player_y") > 4.4:
                    raise
                self.checkpoint("missed a flower petal; returning by the original floor bumper")
                yield from self.hold(.9)
                yield from self.reset_flowers()
            else:
                break
        yield from self.boss()

    def boss(self):
        self.arena = True
        points = self.f("score")
        yield from self.mount_island()
        yield from self.fight_on_island(points)
        self.phase = "waiting for the original normal Boss Rat death"
        yield from self.wait_for(lambda: self.f("score") >= points + 5000, 7)
        self.checkpoint("defeated the original normal Boss Rat")
        yield from self.exit_arena("RATEND")

    def climb_south_fork(self):
        yield from self.point(62.2, -15.16, 3.8)
        end = self.t + 1.07
        while self.t < end:
            yield ["ctrl", *self.steer(64.28, -15.16)]
        yield from self.hold(.10)
        yield from self.jump((64.85, -15.16), (65.94, -15.16), (70.25, -15.16))
        yield from self.point(71.72, -15.13, 1.1)
        yield from self.point(73.91, -20.60, 1.95)
        yield from self.jump((74.03, -20.63), (74.80, -20.63), (78.25, -20.70))
        yield from self.jump((78.76, -20.69), (79.70, -20.69), (82.73, -20.69))
        yield from self.point(84.20, -20.70, .95)
        self.checkpoint("entering the original south fork ramps", ("F",))
        for run, takeoff, landing, seconds, height in (
            ((87.26, -20.72), (88.17, -20.48), (91.59, -18.55), 1.13, 2.2),
            ((91.55, -18.44), (92.01, -17.89), (95.38, -15.91), 1.14, 3.2),
            ((95.40, -15.85), (95.68, -14.99), (98.14, -12.34), 1.16, 4.9),
        ):
            yield from self.jump(run, takeoff, landing, seconds)
            if self.f("player_y") < height:
                raise ValueError("missed the original south fork ramp")
        for x, z, seconds in ((99.96, -11.16, 1.25), (99.96, -8.15, 1.32),
                              (100.23, -6.80, .8), (101.40, -5.66, .9),
                              (102.43, -5.56, .62), (107.42, -5.52, 1.82)):
            yield from self.point(x, z, seconds)
        self.checkpoint("entered the original FLOWER from the south fork", ("FLOWER",))

    def install_flower_key(self):
        yield from self.point(121.01, -5.21, 4.45)
        yield from self.point(121.01, -4.13, .74)
        self.phase = "using CONKEY in the original flower socket"
        yield from self.wait_for(lambda: any(
            row["home_room"] == "FLOWER" and row["active"] == "1" and row["z"] and
            -3.3 < float(row["z"]) < -2.65 for row in self.frame.entities.get("CONCHE", ())
        ), 4)
        self.checkpoint("placed the original flower key", ("FLOWER",))

    def seats(self, group, horizon=0):
        # GOLD.OAT rotates each six-seat ring by -0.5 radians/sec.
        # PETAL.VRX puts the sitting surface outside the object's pivot.
        cx = (116.01, 126.01)[group]
        cz = 7.427
        for row in self.frame.entities.get("GOLD", ()):
            if row["home_room"] != "FLOWER" or row["active"] != "1" or not row["x"]:
                continue
            x, y, z = (float(row[k]) for k in ("x", "y", "z"))
            if abs(x - cx) > 3.19 or abs(y - 4.90) > .18 or not 2.85 < math.hypot(x - cx, z - cz) < 3.15:
                continue
            angle = math.atan2(z - cz, x - cx) - .5 * horizon
            yield row["object"], cx + 3.92 * math.cos(angle), y - .45, cz + 3.92 * math.sin(angle)

    def neighbor(self, group, ident):
        seats = list(self.seats(group))
        current = next((seat for seat in seats if seat[0] == ident), None)
        if current is None or self.f("player_y") < 4.38:
            raise ValueError("lost the original flower petal")
        cx = (116.01, 126.01)[group]
        cz = 7.427
        target_angle = math.atan2(current[3] - cz, current[1] - cx) + math.tau / 6
        target = min((seat for seat in seats if seat[0] != ident), key=lambda seat: abs(math.remainder(
            math.atan2(seat[3] - cz, seat[1] - cx) - target_angle, math.tau)), default=None)
        if target is None:
            raise ValueError("no neighboring original flower petal")
        return target[0]

    def jump_petal(self, group, ident):
        start = self.t
        while self.t < start + 1.29:
            horizon = max(.02, 1.02 - (self.t - start))
            current = next((seat for seat in self.seats(group, horizon) if seat[0] == ident), None)
            if current is None:
                raise ValueError("lost the original flower petal in flight")
            keys = self.steer(current[1], current[3])
            if self.t < start + .66:
                keys.append("ctrl")
            yield keys
            if (self.t > start + .63 and abs(self.player_v("y")) < .28 and
                    abs(self.f("player_y") - current[2]) < .35):
                return
        raise ValueError("missed the original moving flower petal")

    def reset_flowers(self):
        self.phase = "walking under FLOWER to the original reset bumper"
        x, _, z, _ = self.xyzh()
        distance = math.hypot(111.18 - x, -1.76 - z)
        yield from self.point(111.18, -1.76, max(4.7, distance / 3 + .58))
        end = self.t + 4.5
        while self.t < end and self.player_v("y") < 8:
            yield self.steer(108.31, -1.76)
        self.checkpoint("touched the original FLOWER floor bumper")
        end = self.t + 2
        while self.t < end and self.f("player_y") < 4.88:
            yield self.steer(108.29, -1.73)
        yield from self.point(108.28, -4.72, 1.30)
        self.checkpoint("returned to the original FLOWER north balcony")
        if self.f("player_y") < 4.45:
            raise ValueError("missed original reset balcony")

    def cross_flowers(self):
        yield from self.reach_west_flower_balcony()
        yield from self.cross_flower_petals()
        yield from self.leave_east_flower_balcony()

    def reach_west_flower_balcony(self):
        yield from self.point(108.25, -4.41, 3.15)
        for start, lip, landing in ((-4.48, -3.36, .54), (2.20, 3.38, 7.02), (8.89, 10.0, 13.64)):
            yield from self.jump((108.25, start), (108.25, lip), (108.25, landing), 1.18)
            if self.f("player_y") < 4.55:
                raise ValueError("missed the original FLOWER west balcony")
        yield from self.point(108.25, 14.82, .72)
        yield from self.point(115.97, 14.66, 2.61)
        yield from self.point(115.97, 13.20, .84)
        self.checkpoint("ready at the original flower south launch lip", ("FLOWER",))

    def cross_flower_petals(self):
        self.phase = "waiting at the south balcony for the original flower petal"
        end = self.t + 6.4
        while self.t < end:
            x, _, z, _ = self.xyzh()
            candidate = min(self.seats(0, 1.02), key=lambda seat: math.hypot(seat[1] - x, seat[3] - z),
                            default=None)
            if candidate and candidate[3] > 11 and abs(candidate[1] - x) < .78:
                break
            yield self.steer(115.97, 13.21)
        else:
            raise ValueError("no original flower petal approached the south balcony")
        ident = candidate[0]
        yield from self.jump_petal(0, ident)
        self.checkpoint("landed on the original west flower")
        # The wall extends south from z=9.2 between the rings. Jump
        # backward to the adjacent seats to reach the gap north of it.
        self.phase = "jumping around the north side of the west flower"
        for _ in range(14):
            yield from self.hold(.06)
            x, _, z, _ = self.xyzh()
            choices = [seat for seat in self.seats(1, 1.02) if seat[3] < 8.66 and seat[1] < 123.25]
            candidate = min(choices, key=lambda seat: math.hypot(seat[1] - x, seat[3] - z), default=None)
            if (x > 118.65 and z < 8.25 and candidate and
                    math.hypot(candidate[1] - x, candidate[3] - z) < 3.73):
                break
            ident = self.neighbor(0, ident)
            yield from self.jump_petal(0, ident)
            self.checkpoint("landed on the neighboring original west petal")
        else:
            raise ValueError("could not align the original flower transfer")
        ident = candidate[0]
        yield from self.jump_petal(1, ident)
        self.checkpoint("landed on the original east flower")
        # The wall also blocks the east flower's forward orbit. Jump
        # backward around its north and east sides to the south balcony.
        self.phase = "jumping around the north side of the east flower"
        for _ in range(13):
            yield from self.hold(.06)
            x, y, z, _ = self.xyzh()
            if z > 10.93 and 124.1 < x < 129.1 and y > 4.38:
                break
            ident = self.neighbor(1, ident)
            yield from self.jump_petal(1, ident)
            self.checkpoint("landed on the neighboring original east petal")
        else:
            raise ValueError("could not align the original flower exit jump")
        x = self.f("player_x")
        self.checkpoint("taking off for the original east flower balcony")
        end = self.t + 1.22
        while self.t < end:
            yield ["ctrl", *self.steer(x, 14.22)]
        self.checkpoint("landed on the original east flower balcony")
        if self.f("player_y") < 4.45:
            raise ValueError("missed original east flower balcony")

    def leave_east_flower_balcony(self):
        yield from self.point(134.13, 14.82, 3.0)
        yield from self.point(138.36, 14.82, 1.72)
        self.checkpoint("entered the original normal Rat Race arena", ("RBOSS",))


def verify(output):
    opening = defeated = finish = None
    previous_score = None
    with (output / "campaign.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            if row["level"] != "christ" or row["replay"] != "0" or row["level_mode"] != "0":
                continue
            score = int(row["score"])
            opening = opening or row
            if row["room"] == "RBOSS" and previous_score is not None and score - previous_score == 5000:
                defeated = row
            if row["room"] == "RATEND" and row["state"] == "4" and row["exit_flag"] == "1":
                finish = row
                break
            previous_score = score
    if not opening or opening["room"] != "WELCOME" or not defeated or not finish:
        raise ValueError("missing the original normal Rat Race opening, boss award, or exit")

    if finish["campaign_enabled"] == "1":
        before = inspect(read_profile(output / "before.plr"))
        saved = inspect(read_profile(output / "profile" / PLAYER))
        stage = saved["stages"][7]
        if (before["highest_unlocked_stage_index"] != 7 or saved["highest_unlocked_stage_index"] != 8 or
                finish["campaign_index"] != "7" or stage["best_score"] < int(finish["score"]) or
                stage["best_time_raw"] <= 0 or not stage["boss_start"]["available"]):
            raise ValueError("the Rat Race result, Boss Start, and Halls of Montezuma unlock were not saved")


control = RatComplete().control
