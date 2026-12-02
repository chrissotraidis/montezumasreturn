"""Complete Temple with the signed landing materials and ordinary controls."""

from fixtures.temple_jeffer import TempleJeffer
from fixtures.temple_perfect import PerfectTemple


class LandingTemple(PerfectTemple):
    # Release before the last moving bar can drive Max down into the platform.
    ac_release_z = -196.5

    def fight(self, enemy, seconds=38):
        if enemy == "SECGEO":
            yield from self.fight_guard(enemy, seconds)
        else:
            yield from super().fight(enemy, seconds)

    def raise_south_bridge(self):
        lives = self.f("lives")
        for keys in super().raise_south_bridge():
            yield keys
            if self.f("lives") < lives:
                self.checkpoint("returned to the earned EXIT checkpoint", ("EXIT",))
                yield from self.hold(.4)
                yield from TempleJeffer.enter_jeffer(self)
                yield from super().raise_south_bridge()
                return


control = LandingTemple().control
