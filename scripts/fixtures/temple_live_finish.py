"""Normal Temple route at the production controller's fixed 16 ms timestep."""
from fixtures.temple_n64 import N64Temple


class LiveTemple(N64Temple):
    def ride_middle_skull(self):
        # The second skull damages Max throughout contact. Turn toward the ramp
        # on the ascent, leaving the first crest before the next damage cycle.
        end = self.t + 3.84
        rising = False
        while self.t < end and self.room == "FALL":
            rising |= self.vy() > 2 and self.f("player_y") > -47.1
            if rising and self.vy() < 1:
                return True
            yaw = self.f("yaw")
            if yaw > -.04:
                yield ("left",)
            elif yaw < -.13:
                yield ("right",)
            else:
                yield ()
        return False


ENTITY_NAMES = ("SOUTHBRIDGE", "NORTHBRIDGE", "JEFFRAT")


class OrdinaryLiveTemple(LiveTemple):
    def play(self):
        yield from self.hold(1.5)
        yield from super().play()

    def press_entrance_buttons(self):
        yield from self.go(-20.98, 104.15, 3, .16)
        yield from self.go(-20.98, 102.82, 2, .12)
        yield from self.go(-19.55, 102.82, 2, .12, settle=0)
        yield from self.go(-15.75, 102.82, 2.2, .28)


control = OrdinaryLiveTemple().control
