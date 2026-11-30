"""Normal Spikes route with the revised underwater steering."""
from fixtures.spikes_n64_combat_recovery import SpikesN64CombatRecovery


class SpikesSwimTurns(SpikesN64CombatRecovery):
    first_pad_threshold = .60

    def steer(self, target, seconds, **kwargs):
        yield from super().steer(target, seconds, **kwargs)
        # Finish the approach before waiting for the first west hammer.
        if target == (75.78, 27.63) and self.room == "ELBOW":
            yield from super().steer((75.78, 28.1), 1.2, **kwargs)


control = SpikesSwimTurns().control
