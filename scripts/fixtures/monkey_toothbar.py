"""Cross the original upper lava floats and install the double-arrow.

Include TARB, TLIZ*, and SINKT in the entity trace, and anonymous rooms
PLATRO,HUB,GLASSES,LOWUPTRI,UPTRI,OBHALL,OBHALL2.
"""

import math

from fixtures.monkey_uptri import MonkeyUptri
from fixtures.steering import steer_world


class MonkeyToothbar(MonkeyUptri):
    drive = steer_world
    def float_position(self, room, y):
        row = next(r for r in self.frame.entities.get("", ())
                   if r["home_room"]==room and abs(float(r["y"])-y)<.035)
        return float(row["x"]), float(row["z"])

    def leave_tower(self):
        previous_yaw = self.f("yaw")
        for keys in self.drive((-16.69, 9.69), 1.80, maximum=4.3):
            yaw = self.f("yaw")
            error = math.remainder(math.pi-yaw, math.tau)
            turn = math.remainder(yaw-previous_yaw, math.tau)
            previous_yaw = yaw
            command = error - 4*turn
            if abs(command) > .12:
                keys.append("right" if command > 0 else "left")
            yield keys
        self.checkpoint("at the southern edge of the top lift")
        yield from self.hold(1.32,"up","ctrl")
        yield from self.drive((-16.69, 15.77), .45)
        self.checkpoint("jumped from the tower to the first float", ("OBHALL",))
        if self.f("player_y")<22.10 or self.f("player_z")<14.35:
            raise ValueError("did not reach the original upper float")

    def play(self):
        yield from super().play()
        self.phase = "riding the original OBHALL float around the first block"
        end = self.t + 5
        while self.t < end and self.f("player_z")<18.62:
            z=self.float_position("OBHALL", 21.98038)[1]
            yield from self.drive((-15.63, z-.45), .026)
        self.checkpoint("passed the first OBHALL block")
        if self.f("player_z")<18.60 or self.f("player_y")<22.85:
            raise ValueError("failed the first OBHALL block")
        self.phase = "crossing to the opposite side of the float"
        end = self.t + 1.12
        while self.t < end and self.f("player_x")> -17.84:
            z=self.float_position("OBHALL", 21.98038)[1]
            yield from self.drive((-17.96, min(z-.66, 20.39)), .026, maximum=4.4)
        self.checkpoint("moved to the left side of the float")
        if self.f("player_x")> -17.76 or self.f("player_y")<22.85:
            raise ValueError("failed the side transfer on the OBHALL float")
        self.phase = "passing the second original OBHALL block"
        end = self.t + 5
        while self.t < end and self.f("player_z")<22.92:
            z=self.float_position("OBHALL", 21.98038)[1]
            yield from self.drive((-17.92, z-.35), .026)
        self.checkpoint("passed both OBHALL blocks")
        if self.f("player_z")<22.85 or self.f("player_y")<22.85:
            raise ValueError("failed the second OBHALL block")
        yield from self.drive((-17.50, 24.63), .68)
        self.checkpoint("at the southern edge of the first float")
        yield from self.drive((-17.56, 28.77), 1.20, jump=True, maximum=4.45)
        yield from self.drive((-17.51, 28.78), .24)
        self.checkpoint("reached the stable shelf in OBHALL2", ("OBHALL2",))
        if self.f("player_y") < 22.8:
            raise ValueError("missed the stable western shelf")
        yield from self.drive((-16.72, 29.03), .45)
        self.checkpoint("at the original OBHALL2 float approach")
        self.phase = "waiting for the second upper float"
        yield from self.wait_for(lambda: self.float_position("OBHALL2", 21.958224)[0] < -11.87, 16)
        yield from self.drive((-13.24, 28.45), 1.16, jump=True)
        self.checkpoint("boarded the original OBHALL2 float")
        if self.f("player_y")<22.05:
            raise ValueError("missed the second upper float")
        self.phase = "riding the original OBHALL2 float east"
        yield from self.wait_for(lambda: self.f("player_x") > -7.35, 16)
        yield from self.drive((-4.87, 28.43), 1.05, jump=True)
        yield from self.drive((-4.87, 31.1), 1.10)
        yield from self.drive((-4.87, 33.8), 1.17, jump=True)
        self.checkpoint("entered TOOTHBAR", ("TOOTHBAR",))
        yield from self.drive((-4.83, 36.39), 1.17)
        for name in ("TARB", "TLIZ1", "TLIZ2"):
            # The portable actor trace separates ENABLE from waking its AI.
            if not any(row.get("enabled", row["active"]) == "1" for row in self.frame.entities.get(name, ())):
                raise ValueError(f"original arrow did not activate {name}")
        self.checkpoint("installed the original TOOTHBAR arrow", ("TOOTHBAR",))


control = MonkeyToothbar().control
