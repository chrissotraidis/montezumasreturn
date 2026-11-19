"""Portable T2X component route, using ordinary controller actions.

The original boss fixture supplies steering/combat. Wait for the portable
finish event as well as the descent so a pre-exit row cannot count as completion.
"""
from fixtures.spikes_boss import SpikesBoss


class PortableSpikesBoss(SpikesBoss):
    def play(self):
        yield from super().play()
        yield from self.wait_for(lambda: self.row["state"] == "4", 4)
        self.checkpoint("portable alternate finish event")


control = PortableSpikesBoss().control
