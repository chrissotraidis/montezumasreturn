"""Clear all nine WATERX enemies and enter the original finish zone."""
from fixtures.dragonfly_boss import DragonflyBoss, FIGHT_ORDER


class SwarmEvidence:
    def __init__(self):
        super().__init__()
        self.defeated = set()

    def approach_boss_door(self):
        # Approach the opening straight from the arena floor.
        yield from self.steer_water(-20.99, -54.0, 6.4)
        yield from self.steer_water(-21.04, -61.18, 3.5)
        self.checkpoint("at the raised arena door")

    def control(self, frame):
        for name in FIGHT_ORDER:
            if any(float(row["health"]) <= 0 for row in frame.entities.get(name, ())):
                self.defeated.add(name)
        return super().control(frame)

    def verify_swarm(self):
        if self.defeated != set(FIGHT_ORDER):
            raise ValueError(f"unconfirmed enemy defeats: {set(FIGHT_ORDER) - self.defeated}")


class DragonflyN64Swarm(SwarmEvidence, DragonflyBoss):
    def play(self):
        yield from super().play()
        self.verify_swarm()
        yield from self.wait_for(lambda: self.row["state"] == "4", 5)
        self.checkpoint("completed the alternate boss layout", ("WATENDX",))


ENTITY_NAMES = ("WEXIT",)
control = DragonflyN64Swarm().control
