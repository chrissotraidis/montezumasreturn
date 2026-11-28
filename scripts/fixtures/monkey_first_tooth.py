"""Collect the first original Monkey Madness tooth and return to UPHEAD."""

import csv
import json

from fixtures.guard_fight import punch_guard
from fixtures.monkey_toothbar import MonkeyToothbar


class MonkeyFirstTooth(MonkeyToothbar):
    arena_reached = False

    def control(self, frame):
        if not self.arena_reached:
            return super().control(frame)
        if not frame.campaign:
            return ()
        self.frame = frame
        if self.row["level"] != "platter" or self.row["replay"] != "0" or not self.f("lives"):
            raise ValueError("expected the original Monkey Madness arena")
        return next(self.plan, None)

    def fight_tooth_guard(self, name):
        yield from punch_guard(self, name, 105, gap=1.1)

    def north_float_x(self):
        return next(float(r["x"]) for r in self.frame.entities.get("", ())
                    if r["home_room"]=="HUBNORTH" and r["x"] and abs(float(r["z"])-40.4838)<.035)

    def play(self):
        yield from super().play()
        for x, z, dt, room, jump in (
            (-4.85, 32.52, 1.75, "OBHALL2", False),
            (-4.86, 29.10, 1.50, None, False),
            (-4.07, 28.86, .64, None, False),
            (1.45, 28.86, 1.36, None, True),
            (5.75, 28.83, 1.70, "OBHALL3", False),
            (12.21, 28.85, 2.45, None, False),
            (18.95, 28.87, 2.40, None, False),
            (21.61, 28.94, 1.23, None, False),
            (24.43, 29.29, 1.38, None, True),
            (24.46, 26.56, 1.28, None, False),
            (24.46, 25.49, .78, None, False),
        ):
            yield from self.drive((x, z), dt, jump=jump, maximum=4.55 if jump else 4.0)
            if room:
                self.checkpoint(f"returned through {room}", (room, ))
        self.checkpoint("at the original drop toward HUBTOP")
        yield from self.hold(1.1)
        self.checkpoint("entered HUBTOP", ("HUBTOP", ))
        yield from self.drive((24.46, 30.18), 1.67)
        yield from self.hold(1.14)
        self.checkpoint("returned through the original HUBTOP shaft", ("HUB", ))
        for x, z, dt, jump in (
            (24.46, 31.43, 1.2, True), (24.43, 32.65, .95, True),
            (24.45, 34.18, 1.17, True), (24.44, 36.07, 1.26, True),
        ):
            yield from self.drive((x, z), dt, jump=jump, maximum=4.55 if jump else 4.0)
            yield from self.hold(.12)
        self.checkpoint("reached the lower HUBNORTH approach", ("HUBNORTH", ))
        yield from self.drive((24.45, 38.72), 1.17)
        self.checkpoint("at the original HUBNORTH float bank")
        self.phase = "waiting for the horizontal HUBNORTH float"
        yield from self.wait_for(lambda: self.north_float_x()>23.44, 16)
        yield from self.drive((23.21, 40.45), 1.05, jump=True)
        self.checkpoint("boarded the original HUBNORTH float")
        if self.f("player_y") < -2.1:
            raise ValueError("missed the HUBNORTH float")
        yield from self.drive(lambda:(self.north_float_x()-.60, 40.48), .72)
        yield from self.wait_for(lambda: self.north_float_x()<17.19, 13)
        self.checkpoint("at the west edge of the original HUBNORTH float")
        yield from self.drive((12.73, 40.55), 1.10, jump=True, maximum=4.45)
        self.checkpoint("reached the UPHEAD shelf", ("UPHEAD", ))
        if self.f("player_y") < -.97:
            raise ValueError("missed the lower static UPHEAD shelf")
        yield from self.drive((12.31, 39.96), .53)
        self.checkpoint("at the original UPHEAD spearhead")
        yield from self.drive((13.15, 41.55), .68)
        self.phase = "waiting for the lowest original UPHEAD lift"
        yield from self.wait_for(lambda: self.lift_y(14.745, 45.189)<-1.50, 14)
        yield from self.drive((14.74, 45.19), 1.24, jump=True, maximum=4.35)
        self.checkpoint("boarded the lowest original UPHEAD lift")

        if self.f("player_y") < -2.7:
            raise ValueError("missed the lowest original UPHEAD lift")
        yield from self.drive((14.12, 45.13), .45)
        self.phase = "aligning the first two original UPHEAD lifts"
        yield from self.wait_for(lambda: self.f("player_y")>5.65 and self.lift_y(11.275, 45.189)<5.6, 13)
        self.checkpoint("at the middle UPHEAD lift takeoff")
        yield from self.drive((11.58, 45.13), 1.06, jump=True, maximum=4.3)
        self.checkpoint("boarded the middle original UPHEAD lift")
        if self.f("player_y") < 4.45:
            raise ValueError("missed the middle original UPHEAD lift")
        yield from self.drive((11.71, 44.48), .56)
        self.phase = "waiting for the high UPHEAD lift"
        yield from self.wait_for(lambda: self.f("player_y")>9.14 and self.high_lift()[1]<9.70, 13)
        self.checkpoint("at the high UPHEAD lift takeoff")
        yield from self.drive(lambda:(self.high_lift()[0], 41.04), 1.16, jump=True, maximum=4.55)
        self.checkpoint("boarded the highest original UPHEAD lift")
        if self.f("player_y") < 9.0:
            raise ValueError("missed the highest original UPHEAD lift")
        yield from self.drive(lambda:(self.high_lift()[0]-.47, 40.68), .39)
        self.phase = "waiting to jump to the original TOOTHBAR side shelf"
        yield from self.wait_for(lambda: self.f("player_y")>13.64, 13)
        yield from self.drive((11.18, 40.65), 1.15, jump=True, maximum=4.40)
        self.checkpoint("landed on the original TOOTHBAR side shelf")
        yield from self.drive((9.19, 40.66), 1.08)
        self.checkpoint("entered lower TOOTHBAR", ("TOOTHBAR", ))
        self.arena_reached = True
        yield from self.drive((3.15, 40.65), 2.02)
        yield from self.drive((.51, 43.44), 1.34)
        self.checkpoint("entered the lizard pit")
        for enemy in ("TLIZ1", "TLIZ2"):
            self.phase = f"fighting {enemy}"
            yield from self.fight_tooth_guard(enemy)
            self.checkpoint(f"defeated {enemy}")
        yield from self.hold(2.5)
        self.checkpoint("the original lizard gate opened")
        yield from self.drive((-4.91, 54.90), 4.4)
        yield from self.drive((-4.96, 58.43), 1.25, jump=True)
        self.checkpoint("at the approach to the first original Monkey Madness tooth")
        yield from self.hold(.22)
        score = self.f("score")
        yield from self.drive((-4.96, 58.58), 1.25, jump=True, maximum=4.2)
        if self.f("score") != score+100:
            raise ValueError("did not pick up the original first tooth")
        self.checkpoint("collected the first original Monkey Madness tooth")
        yield from self.drive((-4.96, 51.00), 2.75)
        yield from self.drive((1.80, 43.15), 3.18)
        yield from self.drive((5.25, 40.68), 1.75)
        yield from self.drive((9.97, 40.65), 1.67, jump=True)
        self.checkpoint("returned to UPHEAD with the tooth", ("UPHEAD", ))

    def high_lift(self):
        r=next(r for r in self.frame.entities.get("", ())
               if r["home_room"]=="UPHEAD" and r["x"] and abs(float(r["z"])-40.6929)<.035)
        return float(r["x"]), float(r["y"])

    def lift_y(self, x, z):
        return next(float(r["y"]) for r in self.frame.entities.get("", ())
                    if r["home_room"]=="UPHEAD" and r["x"] and abs(float(r["x"])-x)<.04
                    and abs(float(r["z"])-z)<.04)



control = MonkeyFirstTooth().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if end["room"] != "UPHEAD" or end["replay"] != "0" or int(end["score"]) != 6800:
        raise ValueError("expected the original first tooth and return to UPHEAD")
    defeated = set()
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["id"] in ("TLIZ1", "TLIZ2") and row["health"] and float(row["health"]) <= 0:
                defeated.add(row["id"])
    if defeated != {"TLIZ1", "TLIZ2"}:
        raise ValueError("expected both original lizards to be defeated")
