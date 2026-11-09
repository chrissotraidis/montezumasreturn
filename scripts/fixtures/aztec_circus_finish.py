"""Play and verify the original normal-layout Aztec Circus finish.

Use aztec_circus_wind.py's feedback settings and trace KINGG, KGHAM,
KGBUT0S, KGBUT1S, KG0 and KG1. Let the original shaft fall finish after
the controller stops; do not pass --close-on-stop.
"""

import csv
import math

from fixtures.aztec_circus_boss import AztecCircusBoss
from fixtures.aztec_circus_wind import AztecCircusWind


class AztecCircusFinish(AztecCircusWind):
    checkpoints = AztecCircusBoss.checkpoints
    king_health = AztecCircusBoss.king_health

    def enter_arena(self):
        yield from self.drive(-3.68, 36.42, 1.1)
        for x, z in ((-7.28, 34.31), (-7.28, 37.81), (-10.28, 36.06),
                     (-13.28, 36.06)):
            yield from self.drive(x, z, 1.64)
            if self.f("health") < .99:
                yield from self.drive(x, z, .18, jump=True)
                yield from self.drive(x, z, .87)
            if self.f("health") > .99:
                break
        self.checkpoint("reached the boss approach and recovered health", ("TOBOSS",))
        if self.f("health") < .99:
            raise ValueError("the original food pickups did not recover enough health")
        yield from self.checkpoints(((-15.35, 36.10, 3.0), (-20.86, 36.12, 1.95)))
        yield from self.drive(-23.10, 36.12, .26, jump=True)
        yield from self.drive(-23.10, 36.12, .91)
        self.checkpoint("jumped the original approach threshold", ("SHORT",))
        yield from self.aim(-1.55)
        yield from self.checkpoints(((-27.32, 36.12, 1.45), (-31.77, 36.12, 1.49)))
        self.checkpoint("entered the normal King George arena", ("KGROOM",))

    def grounded(self):
        return (self.f("player_y") < 106.31 and abs(self.player_velocity("y")) < .14
                and "1d" not in self.row["active_scans"].split(":"))

    def nearby_georges(self, radius):
        x, y, z, _ = self.xyzh()
        result = []
        for name in ("KG0", "KG1"):
            for row in self.frame.entities.get(name, ()):
                if row["active"] != "1" or not row["health"] or float(row["health"]) <= 0:
                    continue
                gx, gy, gz = (float(row[axis]) for axis in ("x", "y", "z"))
                distance = math.hypot(gx - x, gz - z)
                if distance < radius and abs(y - gy) < 1.2:
                    result.append((distance, gx - x, gz - z))
        return sorted(result)

    def arena_run(self, targets):
        jump_until = ready = 0
        for x, z, duration in targets:
            deadline = self.t + duration
            while self.t < deadline:
                if self.t > ready and self.grounded() and self.nearby_georges(1.72):
                    jump_until, ready = self.t + .18, self.t + .91
                yield self.steering(x, z, jump=self.t < jump_until)

    def wait_hammer_window(self, index, back):
        start = self.t
        deadline = start + 24
        ready = jump_until = kick_at = kick_until = dodge_until = 0
        dodge_x = -38.45
        while self.t < deadline:
            x, _, z, yaw = self.xyzh()
            king = self.frame.entities["KINGG"][0]
            # The outer edge of the switch trips before Max reaches its
            # center. Allow for that step and the swing's wind-up.
            kx = float(king["x"]) + .37 * float(king["vx"])
            kz = float(king["z"]) + .37 * float(king["vz"])
            late_sweep = kx < -39.95 if index == 0 else kx > -37.20
            angled_hit = (37.35 < kz < 38.28 if index == 0 else
                          34.20 < kz < 35.20 and kx > -40.2)
            in_reach = -43.1 < kx < -33.9 and abs(kz - 36.12) < 2.10
            if (in_reach and (late_sweep or angled_hit) and abs(x + 38.45) < .36 and
                    abs(z - back) < .32 and self.grounded() and self.t >= kick_until):
                return
            enemies = self.nearby_georges(2.75)
            if enemies and enemies[0][0] < 1.55 and self.t >= dodge_until:
                _, dx, dz = enemies[0]
                dodge_x = max(-40.40, min(-36.76, x + (-1.65 if dx > 0 else 1.65)))
                dodge_until = self.t + .55
            if self.t < dodge_until:
                keys = self.steering(dodge_x, back + (-.26 if index == 0 else .26),
                                     maximum=3.90)
            else:
                keys = self.steering(-38.45, back, maximum=3.55)
            if enemies:
                distance, dx, dz = enemies[0]
                angle = math.remainder(math.atan2(dx, -dz) - yaw, math.tau)
                if abs(angle) > .20:
                    keys.append("right" if angle > 0 else "left")
                if self.t >= ready and self.grounded() and distance < 1.7 and abs(angle) < .70:
                    jump_until, kick_at, kick_until = self.t + .20, self.t + .075, self.t + .25
                    ready = self.t + .78
            if self.t < jump_until:
                keys.append("ctrl")
            if kick_at <= self.t < kick_until:
                keys.append("space")
            yield keys
        raise ValueError(f"did not reach the original hammer {index} timing window")

    def fight_king(self):
        self.phase = "fighting original King George"
        score, lives = int(self.row["score"]), int(self.row["lives"])
        yield from self.arena_run(((-35.86, 30.3, 2.1), (-36.25, 25.57, 1.8),
                                     (-38.45, 25.57, 1.0)))
        for strike in range(8):
            index = strike % 2
            front = 27.24 if index == 0 else 45.0
            back = 25.57 if index == 0 else 46.74
            for _ in range(3):
                yield from self.wait_hammer_window(index, back)
                before = self.king_health()
                yield from self.drive(-38.45, front, 1.15, jump=True)
                yield from self.hold(.48)
                kings = self.frame.entities.get("KINGG", ())
                after = float(kings[0]["health"]) if kings else -1
                if after <= 0 or not self.active(f"KGBUT{index}S"):
                    break
                yield from self.drive(-38.45, back, .62)
            else:
                raise ValueError("the original hammer switch did not alternate")
            # Contact duration determines damage, so a graze can require
            # another circuit of the arena.
            self.checkpoint(f"hammer {index}: King George health {before:g} to {after:g}")
            yield from self.drive(-36.86, back, .79, jump=True)
            if after <= 0:
                break
            if index == 0:
                yield from self.arena_run(((-36.18, 25.57, 1), (-35.7, 31, 1.8),
                                             (-33, 39.2, 2.55), (-36.22, 46.7, 2.35),
                                             (-38.45, 46.75, 1)))
            else:
                yield from self.arena_run(((-36.19, 46.75, 1), (-35.7, 40.2, 2),
                                             (-33, 32.5, 2.4), (-36.24, 25.57, 2.35),
                                             (-38.45, 25.57, 1)))
        else:
            raise ValueError("did not defeat King George with the original hammer")
        yield from self.hold(3)
        if int(self.row["score"]) < score + 5000 or int(self.row["lives"]) != lives:
            raise ValueError("the original King George fight did not award its score or cost a life")
        self.checkpoint("defeated King George in the original normal layout", ("KGROOM",))
        if index == 0:
            yield from self.arena_run(((-36.25, 25.57, 1), (-35.7, 31.3, 1.85)))
        else:
            yield from self.arena_run(((-36.25, 46.8, 1), (-35.7, 40.95, 1.85)))
        yield from self.arena_run(((-40.3, 36.12, 2.05), (-47.35, 36.13, 2.42)))
        yield from self.wait_for(lambda: self.room == "ENDIT" and self.f("player_y") < 74, 8)
        self.checkpoint("falling toward the original Aztec Circus finish", ("ENDIT",))

    def play(self):
        yield from super().play()
        yield from self.enter_arena()
        yield from self.fight_king()


def verify(output):
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["level"] == "flingy" and row["room"] == "ENDIT" and
                   row["replay"] == "0" and row["level_mode"] == "0" and
                   row["exit_flag"] == "1" and row["state"] == "4" and
                   int(row["score"]) >= 19000 for row in csv.DictReader(file)):
            raise ValueError("did not trigger the normal Aztec Circus finish")


control = AztecCircusFinish().control
