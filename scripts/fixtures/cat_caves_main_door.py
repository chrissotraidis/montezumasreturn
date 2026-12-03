"""Return to the original Cat Caves main door and install all three keys."""

import csv
import json
import math

from fixtures.cat_caves_third_key import CatCavesThirdKey, verify_third_trace
from fixtures.cat_caves_wind_gate import verify_gate_trace
from fixtures.cat_caves_wind_key import verify as verify_wind


class CatCavesMainDoor(CatCavesThirdKey):
    def play(self):
        yield from super().play()
        yield from self.return_wind_channel()
        yield from self.return_to_main_door()
        yield from self.install_keys()

    def fight_third_keyholder(self):
        # Retreat after each kick. The rest of the route starts with
        # more health than the short third-key diagnostic.
        begin = self.t
        jump_until = kick_at = hit_until = recover_until = 0
        while self.t < begin + 60:
            target = self.enemy("PZKING")
            if not target or float(target["health"]) <= 0:
                yield from self.hold(1.15)
                return
            x, _, z, yaw = self.xyzh()
            dx, dz = float(target["x"]) - x, float(target["z"]) - z
            d = math.hypot(dx, dz)
            a = math.remainder(math.atan2(dx, -dz) - yaw, math.tau)
            if d < 1.70 and abs(a) < .39 and self.t > recover_until:
                jump_until = self.t + .28
                kick_at = self.t + .115
                hit_until = kick_at + .105
                recover_until = self.t + .70
            keys = []
            if abs(a) > .13:
                keys.append("right" if a > 0 else "left")
            if self.t < jump_until:
                keys.append("ctrl")
            if kick_at <= self.t < hit_until:
                keys.append("space")
            if abs(a) < .7:
                if self.t >= hit_until and self.t < recover_until and d < 2.48:
                    keys.append("down")
                elif d > 1.53 and (self.t >= recover_until or self.t < hit_until):
                    keys.append("up")
            yield keys
        raise ValueError("PZKING fight did not finish")

    def return_wind_channel(self):
        yield from self.aim(math.pi/2)
        yield from self.point(4.55, 235.76, tol=.20)
        yield from self.air_point(6.40, 235.78, duration=1.05, jump_hold=.6)
        self.checkpoint("BLOWLIL elevator")
        if self.f("player_y") < 45.5:
            raise ValueError("missed BLOWLIL on the return")
        self.phase = "ride BLOWLIL to upper wind channel"
        yield from self.wait_for(lambda: self.f("player_y") > 54.95 or self.f("player_x") > 12, 14)
        self.checkpoint("upper wind channel")
        self.phase = "ride eastbound wind"
        yield from self.wait_for(lambda: self.f("player_x") > 53.4, 10)
        self.checkpoint("flew back over BLOW2Z")
        yield from self.air_point(55.06, 235.78, duration=1.38, jump_hold=0)
        self.checkpoint("east shelf after wind return")

    def cross_stalactite_floor(self):
        yield from self.point(77.2, 248.0)
        yield from self.point(82.1, 255.5)
        yield from self.point(91.78, 255.3)

    def return_to_main_door(self):
        yield from self.point(57.60, 235.75, tol=.22)
        yield from self.point(59.55, 235.95, tol=.22)
        yield from self.point(60.13, 240.30, tol=.22)
        yield from self.point(60.00, 244.55, tol=.22)
        yield from self.point(64.55, 244.95, tol=.22)
        yield from self.point(68.67, 245.34, tol=.22)
        yield from self.point(72.0, 245.35, tol=.22)
        self.checkpoint("returned from the third key to STALFALZ", ("STALFALZ",))
        yield from self.cross_stalactite_floor()
        yield from self.point(96.44, 261.4)
        yield from self.hop(98.5, 261.42, 32.90, "return ramp foot")
        yield from self.point(98.05, 265.2)
        yield from self.point(98.55, 271.7)
        yield from self.point(99.1, 278.0)
        self.checkpoint("return to weapon hall", ("WTPNHALZ",))
        yield from self.cross_weapon_hall()
        yield from self.point(107.45, 284.6)
        yield from self.point(107.6, 287.25)
        self.checkpoint("return to wind platforms", ("BLOWHALZ",))
        yield from self.aim(2.44)
        self.phase = "wait for BLHL1 at west shelf"
        yield from self.wait_for(lambda: self.wind_platform(40.208)[0] < 111.9, 14)
        yield from self.point(111.1, 290.1, True, tol=.30, seconds=1.25)
        yield from self.hold(.24)
        self.checkpoint("boarded west platform on return")
        if not 40.90 < self.f("player_y") < 41.50:
            raise ValueError("missed returning west platform")
        yield from self.aim(1.20)
        self.phase = "ride BLHL1 back toward BLHL2"
        yield from self.wait_for(
            lambda: (self.wind_platform(40.208)[0] > 125.0
                     and self.wind_platform(39.239)[1] < 293.0),
            13,
        )
        yield from self.point(127.2, 294.05, tol=.27, seconds=1.0)
        yield from self.hold(.25)
        self.checkpoint("overlapping wind platforms")
        yield from self.hold(.72)
        yield from self.point(129.35, 294.10, tol=.26, seconds=1.45)
        self.phase = "drop from west platform onto east platform"
        yield from self.wait_for(lambda: 39.9 < self.f("player_y") < 40.5, 2.5)
        self.checkpoint("returned to first platform")
        yield from self.aim(1.55)
        self.phase = "ride BLHL2 to east platform"
        yield from self.wait_for(lambda: self.f("player_z") > 297.75, 13)
        yield from self.point(130.37, 298.92, True, tol=.27, seconds=1.2)
        yield from self.point(133.8, 298.95)
        self.checkpoint("returned to Tony hall", ("LTHALLZ",))
        yield from self.point(135.0, 300.45)
        yield from self.point(134.98, 305.6)
        self.checkpoint("return to west hall", ("LEDHALLZ",))
        yield from self.point(134.9, 307.05)
        yield from self.point(139.1, 309.36, True)
        yield from self.point(142.35, 308.75)
        yield from self.point(146.05, 305.86, True)
        yield from self.point(149.3, 305.2)
        self.checkpoint("returned to DWAYZ with key", ("DWAYZ",))

    def cross_weapon_hall(self):
        yield from self.point(104.4, 278.0)
        yield from self.point(107.5, 278.1)

    def install_keys(self):
        yield from self.point(153.32, 307.5)
        yield from self.point(153.40, 310.45)
        yield from self.point(153.39, 312.20, tol=.18)
        yield from self.hold(1.2)
        for x, index in ((151.40, 2), (155.40, 1)):
            yield from self.air_point(self.f("player_x"), 310.11, duration=.85, jump_hold=0)
            yield from self.air_point(x, 310.11, duration=1.7, jump_hold=0)
            yield from self.point(x, 312.21, tol=.18, seconds=2.8)
            yield from self.hold(1.2)
            self.checkpoint(f"placed original KEY in ZONE{index}")
        for index in range(3):
            key = f"KEY{index}"
            door = f"DOOR{index}"
            if (not any(e["active"] == "1" for e in self.frame.entities.get(key, ()))
                    or not any(e["active"] == "0" for e in self.frame.entities.get(door, ()))):
                raise ValueError(f"missing installed {key} or released {door}")
        self.checkpoint("all three main key sockets opened")

    def cross_main_door(self):
        yield from self.point(153.55, 311.94, tol=.20)
        yield from self.aim(math.pi)
        yield from self.point(153.55, 314.89, tol=.22, seconds=3)
        if self.room == "DWAYZ":
            # Jump above the visible key and its ring before moving south.
            yield from self.hold(.35, "ctrl")
            yield from self.hold(.75, "ctrl", "up")
            yield from self.hold(.18)
        self.checkpoint("crossed the open original main doorway", ("SNAKE",))

    def drop_balloon_room(self):
        yield from self.point(153.58, 318.1, tol=.23)
        yield from self.point(153.58, 320.54, tol=.23)
        self.phase = "drop into BALLYUP"
        yield from self.wait_for(lambda: self.room == "BALLYUP", 6, "up")
        self.checkpoint("entered BALLYUP")


control = CatCavesMainDoor().control


def verify_sockets_trace(output, end_tick):
    states = {}
    names = {f"{kind}{index}" for kind in ("KEY", "DOOR", "ZONE") for index in range(3)}
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if row["room"] != "DWAYZ" or row["home_room"] != "DWAYZ" or row["id"] not in names:
                continue
            changes = states.setdefault(row["id"], [])
            now = (row["object"], row["active"])
            if not changes or changes[-1] != now:
                changes.append(now)
    for name in sorted(names):
        before, after = ("0", "1") if name.startswith("KEY") else ("1", "0")
        history = states.get(name, ())
        if (len(history) < 2 or history[-2][0] != history[-1][0]
                or (history[-2][1], history[-1][1]) != (before, after)):
            raise ValueError(f"missing original main-door transition for {name}")


def verify(output):
    verify_wind(output, end_room="DWAYZ", end_score="22400", end_treasure="19")
    end = json.loads((output / "report.json").read_text())
    end_tick = int(end["tick"])
    verify_gate_trace(output, end_tick)
    verify_third_trace(output, end_tick)
    verify_sockets_trace(output, end_tick)
