"""Use the original WATERX approach and attacks, then observe the surviving light."""
from fixtures.dragonfly_boss import DragonflyBoss


class DragonflyBossLight(DragonflyBoss):
    def play(self):
        yield from self.wait_for(lambda: self.room == "BMIKESX" and self.f("player_y") < 9, 7)
        yield from self.go(-21.0, -47.8, 4, .25)
        yield from self.fight("BIGMIKE", 100)
        self.checkpoint("defeated BIGMIKE with ordinary attacks")
        yield from self.hold(35)
        self.checkpoint("remained in the arena after the death light faded", ("BMIKESX",))


control = DragonflyBossLight().control
