"""Collect the original LONGPOKE spearhead and return to the Hub."""

import math

from fixtures.monkey_first_tooth import MonkeyFirstTooth


class MonkeyLongpoke(MonkeyFirstTooth):
    jump_hub_approach = False
    spearhead_takeoff_height = -5.22

    def play(self):
        yield from super().play()
        self.phase="descending to the original UPHEAD lower shelf"
        for keys in self.drive((12.41,40.60),28):
            if -.79 < self.f("player_y") < -.46 and abs(float(self.frame.entities["PLAYER"][0]["vy"])) < .16:
                break
            yield keys
        else:
            raise ValueError("did not land on the lower UPHEAD shelf")
        self.checkpoint("dropped to the original UPHEAD lower shelf")
        yield from self.aim(math.pi*.5)
        yield from self.drive((12.88,40.50),.50)
        yield from self.hold(.35)
        self.phase="waiting for the returning HUBNORTH float"
        yield from self.wait_for(lambda:self.north_float_x()<17.47,12)
        yield from self.hold(.14,"up")
        self.checkpoint("running toward the returning HUBNORTH float")
        yield from self.hold(.89,"up","ctrl")
        yield from self.drive(lambda:(self.north_float_x(),40.49),.29)
        self.checkpoint("reboarded the original HUBNORTH float",("HUBNORTH",))
        if self.f("player_y") < -1.5:
            raise ValueError("missed the reverse HUBNORTH transfer")
        yield from self.wait_for(lambda:self.north_float_x()>23.28,12)
        yield from self.drive((24.45,38.79),1.04,jump=True)
        self.checkpoint("returned to the original HUBNORTH shore")
        yield from self.drive((24.46,34.89),1.42)
        self.checkpoint("returned to HUB with the tooth",("HUB",))
        for x,z,seconds in (
            (24.45,32.82,.92),(26.72,31.88,1.22),(26.95,28.84,1.30),
            (25.32,26.78,1.18),(24.45,25.29,.81),
        ):
            yield from self.drive((x,z),seconds,jump=self.jump_hub_approach)
        self.checkpoint("at the original HUBSOUTH lift approach")
        yield from self.aim(0)
        yield from self.drive((24.46,25.51),.40)
        self.phase="waiting for the descending HUBSOUTH wedge"
        prev=self.south_wedge()
        end=self.t+7.5
        while self.t<end:
            height=self.south_wedge()
            if height<-.53 and height<prev:
                break
            prev=height
            yield from self.drive((24.46,25.51),.026)
        else:
            raise ValueError("did not see the original wedge descend")
        self.checkpoint("at the original HUBSOUTH wedge takeoff")
        yield from self.hold(.26,"ctrl")
        self.checkpoint("jumped vertically before approaching the Hub wedge")
        yield from self.hold(.48,"up","ctrl")
        self.checkpoint("boarded the original HUBSOUTH wedge")
        for keys in self.drive((24.45,23.82),6):
            if self.f("player_y")>2.15:
                break
            yield keys
        else:
            raise ValueError("did not ride the original HUBSOUTH wedge")
        yield from self.drive((24.46,21.91),1.18,jump=True)
        self.checkpoint("entered HUBSOUTH",("HUBSOUTH",))

        yield from self.drive((24.50,21.07),.49)
        self.phase="waiting for the original LONGPOKE lift"
        yield from self.wait_for(lambda: self.poke_lift() > 1.42, 13)
        yield from self.drive((24.55,19.48),.96,jump=True)
        if self.f("player_y") < .2:
            raise ValueError("missed the original LONGPOKE lift")
        yield from self.drive((23.95,19.38),.43)
        self.phase="waiting for the original spearhead approach"
        yield from self.wait_for(lambda:self.room=="LONGPOKE" and self.f("player_y")<self.spearhead_takeoff_height
                                 and self.poke_float()>17.30,15)
        score=self.f("score")
        yield from self.drive((21.05,19.12),1.05,jump=True,maximum=4.5)
        if self.f("score") < score+100:
            raise ValueError("did not collect the original LONGPOKE spearhead")
        self.checkpoint("picked up the original LONGPOKE spearhead")
        self.phase="turning back before the original LONGPOKE platforms separate"
        yield from self.drive((23.61,19.44),.122,maximum=5.35)
        yield from self.drive((24.18,19.46),.95,jump=True,maximum=5.35)
        self.checkpoint("jumped back to the original LONGPOKE lift")
        if self.f("player_y") < -7.26:
            raise ValueError("missed the original LONGPOKE lift on the return")
        yield from self.drive((24.48,19.50),.42)
        self.phase="riding the original LONGPOKE lift up"
        yield from self.wait_for(lambda:self.f("player_y")>2.15,14)
        yield from self.drive((24.47,21.92),1.20,jump=True)
        self.checkpoint("returned to HUBSOUTH with both spearheads",("HUBSOUTH",))
        yield from self.drive((24.46,24.14),1.03)
        yield from self.drive((24.46,26.96),1.39)
        self.checkpoint("returned to HUB",("HUB",))


    def south_wedge(self):
        return next(float(r["y"]) for r in self.frame.entities.get("",())
                    if r["home_room"]=="HUB" and r["x"] and abs(float(r["z"])-23.8888)<.04)


    def poke_lift(self):
        return next(float(r["y"]) for r in self.frame.entities.get("",())
                    if r["home_room"] in ("HUBSOUTH","LONGPOKE") and r["x"] and abs(float(r["x"])-24.5569)<.06)

    def poke_float(self):
        return max(float(r["z"]) for r in self.frame.entities.get("",())
                   if r["home_room"]=="LONGPOKE" and r["x"] and abs(float(r["x"])-20.9714)<.06)



control = MonkeyLongpoke().control
