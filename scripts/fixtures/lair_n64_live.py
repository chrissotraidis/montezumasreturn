"""Normal Lair controller route for the live cartridge's fixed 16 ms clock."""
from fixtures.lair_n64_complete import ENTITY_FRAMES, ENTITY_NAMES, LairPortable


class LairLive(LairPortable):
    def fight_guard(self, enemy, xmin, xmax, zmin, zmax):
        if enemy == "TIC2":
            # Cross the fifth tile while its guard is still on the far side.
            yield from self.hold(.12, "shift")
            return
        yield from super().fight_guard(enemy, xmin, xmax, zmin, zmax)

    def west_release(self):
        return (self.f("player_x") < -59.6 and self.f("player_y") > 27.14 and
                self.player_velocity("x") < -1.2 and self.player_velocity("y") > 1.3)


control = LairLive().control
