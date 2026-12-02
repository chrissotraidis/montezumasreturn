"""Clear the swarm from the earned pre-landing Dragonfly-to-Monkey save."""
from fixtures.dragonfly_live_finish import DragonflyLiveFinish, ENTITY_NAMES


class DragonflyEarnedArena(DragonflyLiveFinish):
    swarm_gap = .58

    def play(self):
        if self.room != "BMIKES" or self.f("score") != 30000 or self.f("lives") != 2:
            raise ValueError("expected the earned two-hat save above the Dragonfly arena")
        self.can_respawn = True
        yield from self.wait_for(lambda: self.f("player_y") < 7.4, 6)
        yield from self.aim(0)
        yield from self.clear_arena()


control = DragonflyEarnedArena().control
