"""Swing through the pillar pearls and sweep the floor beneath the pendulum."""
from fixtures.lair_secret_room import LairSecretRoom, ENTITY_NAMES, ENTITY_FRAMES


class LairPendulumPearls(LairSecretRoom):
    def traverse_pillar_rope(self):
        for index in range(11):
            target = 52.1 - index * 2
            for _ in range(400):
                distance = self.f("player_z") - target
                if abs(distance) < .08:
                    break
                yield ["z" if distance > 0 else "x"]
            yield from self.hold(3.5, "up")
            yield from self.hold(3.5, "down")
        self.checkpoint("collected pillar rope pearls")

    def ride_pendulum_rope(self):
        initial = self.f("treasure")
        yield from self.hold(.095, "ctrl")
        for x, z, duration in ((-57.8, 78.3, 1.6), (-60.2, 78.32, 1.1),
                               (-60.28, 74.82, 1.5), (-60.28, 81.82, 2.3),
                               (-60.28, 78.32, 1.5), (-59.48, 78.32, 1.1)):
            yield from self.settle(x, z, duration)
        if self.f("treasure") != initial + 4:
            raise ValueError("missed the outer pendulum floor gems")
        for _ in range(180):
            if self.row["locomotion"] == "5":
                break
            yield self.steer(-59.10, 78.32) + ["ctrl"]
        else:
            raise ValueError("missed the lowered pendulum rope")
        yield from super().ride_pendulum_rope()


control = LairPendulumPearls().control
