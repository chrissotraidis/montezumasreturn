"""Return across the original lava float and collect the Apeface spearhead."""

import json

from fixtures.monkey_longpoke import MonkeyLongpoke
from fixtures.steering import steer_world


class MonkeyReturnLava:
    drive = steer_world

    def cross_west_lift(self):
        yield from self.drive((16.09,30.20),.78)

    def return_lava(self):
        if self.room == "HUB":
            for x,z,s,jump in ((23.50,28.05,1.2,False),(22.59,29.04,.79,False),
                               (20.62,30.2,1.04,False),(19.34,30.2,.83,False),
                               (16.09,30.2,1.18,True)):
                yield from self.drive((x,z),s,jump=jump)
            if self.room == "HUB":
                yield from self.cross_west_lift()
            self.checkpoint("returned to original HUBEAST",("HUBEAST",))
        if self.room == "HUBEAST":
            for x,z,s,jump in ((16.22,28.55,.84,False),(16.16,25.68,1.13,True),
                               (14.58,25.56,.79,False),(11.26,25.56,1.4,False)):
                yield from self.drive((x,z),s,jump=jump)
        self.checkpoint("reached the east original PLATRO bank",("PLATRO",))
        yield from self.drive((10.08,25.57),.69)
        self.phase="waiting at the east bank for the original PLATRO float"
        yield from self.wait_for(lambda:self.float_x()>8.12,19)
        yield from self.drive((8.12,26.36),1.07,jump=True)
        self.checkpoint("boarded the original PLATRO float westbound")
        if self.f("player_y")< -4.25:
            raise ValueError("missed westbound PLATRO boarding")
        for beam in (6.235,2.251,-1.875,-6.122):
            self.phase=f"waiting at the east of original PLATRO beam {beam}"
            yield from self.wait_for(lambda:self.f("player_x")<beam+.79,7)
            yield from self.land_on_return_beam(beam)
            yield from self.hold(.18)
            self.checkpoint(f"returned across original PLATRO beam {beam}")
            if self.f("player_y")< -3.58:
                raise ValueError("did not land on the original beam")
            self.phase=f"waiting to reboard westbound float from {beam}"
            prior=self.float_x()
            end=self.t+20
            while self.t<end:
                x=self.float_x()
                if beam-.38 < x < beam+.16 and x<prior:
                    break
                prior=x
                yield ()
            else:
                raise ValueError("original float did not pass westbound")
            yield from self.drive(lambda:(self.float_x()-(.57 if beam<-6 else .20),26.29),.90)
            if self.f("player_y")< -4.38:
                raise ValueError("did not reboard the original westbound float")
        self.phase="waiting on the original westbound float for the bank"
        for keys in self.drive(lambda:(self.float_x()-.73,26.19),3.1):
            if self.f("player_x") < -8.08:
                break
            yield keys
        yield from self.drive((-10.70,26.32),1.19,jump=True,maximum=4.5)
        self.checkpoint("returned to the original PLATRO west bank")
        for x,z,s in ((-12.4,25.83,.82),(-14.4,25.55,.87),(-16.57,25.55,.99)):
            yield from self.drive((x,z),s)
        self.checkpoint("returned to FIRSTUP",("FIRSTUP",))
        yield from self.leave_firstup()

    def land_on_return_beam(self, beam):
        yield from self.drive((beam, 26.25), .87, jump=True)

    def leave_firstup(self):
        yield from self.drive((-18.13,24.86),.89)
        yield from self.hold(.80)
        self.checkpoint("descended to the low FIRSTUP ledge")
        yield from self.cross_firstup_exit_ledge()
        yield from self.drive((-21.68,25.55),1.35)
        self.checkpoint("returned to APEFACE",("APEFACE",))
        yield from self.drive((-25.85,25.55),1.58)
        yield from self.drive((-27.64,24.02),.95)
        yield from self.drive((-27.68,19.98),1.53)
        score=self.f("score")
        yield from self.drive((-27.72,17.55),.90,jump=True)
        self.checkpoint("at the original APEFACE spearhead")
        if self.f("score")<score+100:
            raise ValueError("did not collect the original APEFACE spearhead")

    def cross_firstup_exit_ledge(self):
        yield from self.drive((-18.83,25.52),.85)


class MonkeyApeKey(MonkeyReturnLava, MonkeyLongpoke):
    def play(self):
        yield from super().play()
        yield from self.return_lava()


control = MonkeyApeKey().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "platter" or end["room"] != "APEFACE" or end["replay"] != "0"
            or int(end["lives"]) < 1 or int(end["score"]) < 7000):
        raise ValueError("expected to return to Apeface with the original spearheads")
