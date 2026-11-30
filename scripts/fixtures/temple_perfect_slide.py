"""Perfect-Temple controller route for the authored-plane physics trial."""

from fixtures.temple_perfect_landing import LandingTemple


ENTITY_NAMES = ("SOUTHBRIDGE", "NORTHBRIDGE", "SECGEO", "GGEM", "JEFFRAT")


class SlideTemple(LandingTemple):
    def press_entrance_buttons(self):
        # Line up west of both plates, then cross each plate once going east.
        yield from self.go(-20.98, 104.15, 3, .16)
        yield from self.go(-20.98, 102.82, 2, .12)
        yield from self.go(-19.55, 102.82, 2, .12, settle=0)
        yield from self.go(-15.75, 102.82, 2.2, .28)


control = SlideTemple().control
