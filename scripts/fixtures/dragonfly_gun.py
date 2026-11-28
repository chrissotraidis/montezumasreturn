"""Reach the original Dragonfly east route via the underwater pipe and GUN."""

import csv
import json
import math

from fixtures.dragonfly_lifts import DragonflyLifts
from fixtures.dragonfly_pipe import DragonflyPipe


class DragonflyGunRoute:
    def gun_from_tsquare(self):
        """Start at the west TSQUARE return shelf and reach the high NJ shelf."""
        self.checkpoint("at the original TSQUARE junction", ("TSQUARE",))
        for x, z, duration in ((-24.00, -8.15, 2.28), (-17.20, -8.18, 2.24),
                               (-11.16, -8.50, 2.12), (-8.25, -9.54, 1.10),
                               (-5.64, -9.91, 1.03), (-3.25, -12.00, 1.16),
                               (-2.05, -13.55, .82)):
            yield from self.steer((x, z), duration)
        self.checkpoint("entered original DIVE", ("DIVE",))
        yield from self.gun_from_dive()

    def gun_from_dive(self):
        yield from self.steer((-4.51, -15.82), 1.13)
        yield from self.steer((-5.97, -19.52), 1.38)
        self.phase = "fall into the original PLUNGE pipe"
        yield from self.wait_for(lambda: self.room == "PLUNGE", 8)
        yield from self.swim_pipe_fast()
        yield from self.surface_gun()
        yield from self.leave_gun_pool()
        yield from self.move_gun_block()
        yield from self.reach_nj()
        yield from self.rise_nj()

    def swim_pipe_fast(self):
        self.phase = "let Max fall to the PLUNGE opening"
        yield from self.wait_for(lambda: self.f("player_y") < -11.0, 4)
        yield from self.swim_to(-5.91, -12.54, -19.82, 4, .30,
                                lambda: self.f("player_y") < -11.90)
        self.phase = "swim through the first original PLUNGE opening"
        yield from self.swim_to(-2.53, -12.95, -19.55, 6, .63,
                                lambda: self.room == "PLDOWN" and self.f("player_x") > -2.85)
        self.checkpoint("original PLDOWN")
        self.phase = "take the sloping PLDOWN pipe"
        yield from self.swim_to(6.44, -22.10, -19.56, 10, .72,
                                lambda: self.room == "PL2DOWN")
        self.checkpoint("original PL2DOWN")
        for x,y,z,cond in (
            (8.45,-22.11,-21.15, lambda: self.f("player_z") < -20.96 and self.f("player_x") > 7.96),
            (9.22,-22.11,-25.63, lambda: self.f("player_z") < -25.18),
            (10.21,-22.11,-27.39, lambda: self.f("player_z") < -27.01),
            (12.68,-22.11,-28.02, lambda: self.room == "PL2UP"),
            (14.88,-22.12,-26.90, lambda: self.f("player_x") > 14.48),
            (15.65,-22.12,-22.55, lambda: self.f("player_z") > -22.98),
            (17.20,-22.12,-19.26, lambda: self.f("player_z") > -19.67),
            (19.20,-22.10,-18.89, lambda: self.room == "PLUP"),
        ):
            self.phase=f"swim through the pipe to {(x,y,z)}"
            yield from self.swim_to(x,y,z,6,.53,cond)
            self.checkpoint(self.phase)

    def surface_gun(self):
        self.phase = "keep south of the original GUN block while swimming up"
        yield from self.swim_to(21.63, -21.80, -18.54, 4, .18,
                                lambda: self.f("player_x") > 21.50 and self.f("player_z") > -18.72)
        self.checkpoint("lined up on the south side of PLUP")
        yield from self.swim_to(21.66, -9.48, -18.56, 9, .40,
                                lambda: self.room == "GUN")
        self.checkpoint("entered original GUN from the south side")
        yield from self.swim_to(22.50, -5.61, -18.43, 7, .39,
                                lambda: self.room == "GUN" and self.f("air") > .99
                                and self.f("player_y") > -5.90)
        self.checkpoint("surfaced in the original GUN pool")

    def leave_gun_pool(self):
        self.phase = "surface leap onto the south side of the GUN bank"
        yield from self.aim(0)
        yield from self.steer_water(24.62, -18.40, 2.30, True)
        self.checkpoint("jumped onto the original dry GUN bank")
        if self.f("player_x") < 23.91 or self.row["locomotion"] != "1":
            raise ValueError("did not get out of the original GUN pool")
        yield from self.steer((25.90, -17.69), .90)
        yield from self.steer((28.58, -17.57), 1.31)
        yield from self.wait_for(lambda: self.f("player_y") < -8.90
                                 and abs(self.velocity("vy")) < .22, 4.5)
        self.checkpoint("settled on original GUN ramp", ("GUN",))

    def gun_block(self):
        return next(e for e in self.frame.entities.get("", ())
                    if e["object"] == self.gun_block_id)

    def gun_block_coord(self, axis):
        return float(self.gun_block()[axis])

    def find_gun_block(self):
        return next((e for e in self.frame.entities.get("", ())
                      if e["home_room"] == "GUN" and e["x"] and e["y"] and e["z"]
                      and e["getter"] == "004465b4" and float(e["x"]) > 26.90
                      and -9.50 < float(e["y"]) < -7.90), None)

    def move_gun_block(self):
        block = self.find_gun_block()
        if block is None:
            raise ValueError("missing original movable GUN block")
        self.gun_block_id = block["object"]
        bx, bz = self.gun_block_coord("x"), self.gun_block_coord("z")
        if bx < 28.05:
            self.phase = "push the original GUN block around the north wall bevel"
            yield from self.steer((27.04, bz + 1.43), 1.65)
            yield from self.aim(0)
            end = self.t + 7
            while self.t < end and self.gun_block_coord("x") < 28.20:
                x, z = self.gun_block_coord("x"), self.gun_block_coord("z")
                yield from self.steer((max(27.03, x - .16), z - 1.20), .026, maximum=3.8)
            self.checkpoint("freed the GUN block using the original beveled corner")
            if self.gun_block_coord("x") < 27.90:
                raise ValueError("GUN block did not slide around the original bevel")
            yield from self.steer((27.10, self.gun_block_coord("z")), .90)
        else:
            yield from self.steer((bx - 1.35, bz), 1.62)
        yield from self.aim(math.pi / 2)
        self.phase = "push the original GUN block up the ramp"
        end = self.t + 9
        while self.t < end and self.gun_block_coord("x") < 34.45:
            yield from self.steer((35.45, self.gun_block_coord("z")), .026, maximum=3.6)
        self.checkpoint("pushed the original GUN block below the doorway")
        if self.gun_block_coord("x") < 34.30:
            raise ValueError("GUN block did not reach the upper ramp")
        yield from self.hold(.17, "ctrl")
        yield from self.steer(lambda: (self.gun_block_coord("x"), self.gun_block_coord("z")),
                              .77, jump=True)
        yield from self.hold(.24)
        self.checkpoint("stood atop the original GUN block")
        if self.f("player_y") < self.gun_block_coord("y") + .58:
            raise ValueError("did not stand atop the original GUN block")
        yield from self.steer((36.31, -19.49), 1.35, jump=True)
        yield from self.steer((41.16, -19.49), 2.0)
        self.checkpoint("reached original JOINT", ("JOINT",))

    def reach_nj(self):
        self.phase = "walk the original JOINT dogleg to NJ"
        for x, z, sec in ((44.55, -20.42, 1.42), (47.80, -21.97, 1.23),
                          (50.68, -23.60, 1.10), (50.79, -29.80, 2.05),
                          (50.79, -36.14, 2.16), (50.76, -42.87, 2.46)):
            if z < -40:
                for keys in self.steer((x, z), sec):
                    if self.room=="NJ" and self.velocity("vy")>15.6:
                        break
                    yield keys
            else:
                yield from self.steer((x,z),sec)
        self.checkpoint("entered original NJ",("NJ",))
        yield from self.aim(-math.pi / 2)
        yield from self.hold(.13, "ctrl")
        for keys in self.steer((50.76, -42.87), 2.8, jump=True):
            if self.bounced(50.77, -17.732, -42.873):
                break
            yield keys

    def bounced(self,x,y,z):
        return (abs(self.f("player_x")-x)<1.85 and abs(self.f("player_z")-z)<1.85
                and y-.18<self.f("player_y")<y+3.0 and self.velocity("vy")>15.6)

    def rise_nj(self):
        self.phase="touch the first original NJ bumper"
        end=self.t+7
        while self.t<end and not self.bounced(50.77,-17.732,-42.873):
            yield from self.steer((50.77,-42.873),.026,maximum=4.0)
        if not self.bounced(50.77,-17.732,-42.873):
            raise ValueError("did not reach first NJ bumper")
        self.checkpoint("bounced off original NJ low pad")
        pads = (
            (41.46,-12.826,-42.873),(41.43,-8.140,-53.330),(41.46,-3.521,-63.344),
            (50.64,1.088,-63.403),(59.56,5.706,-63.344),(59.59,10.294,-53.364),
            (59.56,14.896,-42.873),(50.76,19.550,-42.873),(41.43,24.158,-42.873),
            (41.43,28.858,-53.332),(41.43,25.5,-67.85),
        )
        for (x,y,z),(nx,_,nz) in zip(pads,pads[1:]):
            self.phase=f"aim for original NJ bumper {(x,y,z)}"
            end=self.t+9
            while self.t<end and not self.bounced(x,y,z):
                dx, dz = x - self.f("player_x"), z - self.f("player_z")
                target = math.atan2(dx, -dz)
                if math.hypot(dx, dz) < 2.25:
                    target = math.atan2(nx-x, -(nz-z))
                steer = list(next(self.steer((x,z),.026,maximum=5.3)))
                heading = math.remainder(target-self.f("yaw"), math.tau)
                if abs(heading) > .10:
                    steer.append("right" if heading > 0 else "left")
                yield steer
            if not self.bounced(x,y,z):
                self.checkpoint("missed original NJ bumper")
                raise ValueError("original NJ bumper landing missed")
            self.checkpoint("bounced from "+self.phase)
        yield from self.land_nj_shelf()

    def land_nj_shelf(self):
        self.phase = "take the original high NJ exit"
        yield from self.steer((41.43, -67.85), 4.70, maximum=5.9)
        self.checkpoint("landed on the original high NJ shelf")
        if self.f("player_y") < 25.1:
            raise ValueError("fell short of the high NJ shelf")


class DragonflyGun(DragonflyGunRoute, DragonflyPipe):
    def play(self):
        yield from DragonflyLifts.play(self)
        yield from self.enter_dive()
        yield from self.gun_from_dive()


control = DragonflyGun().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "water" or end["room"] != "NJ" or end["replay"] != "0"
            or float(end["player_y"]) < 25.1 or int(end["lives"]) <= 0):
        raise ValueError("did not reach the original high NJ shelf")
    path = ("PLUNGE", "PLDOWN", "PL2DOWN", "PL2UP", "PLUP", "GUN", "JOINT", "NJ")
    current = 0
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if current < len(path) and row["room"] == path[current]:
                current += 1
    if current != len(path):
        raise ValueError("missing the original pipe and GUN path")
