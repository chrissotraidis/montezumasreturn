"""Ordinary T2 platform boarding, ride and exit into SWITCHD."""
from fixtures.spikes_n64_appearance import SpikesN64AppearanceRoute


class SpikesN64ConveyorRoute(SpikesN64AppearanceRoute):
    def steer(self, target, seconds, **kwargs):
        if callable(target) and self.room == 'CONVOY':
            # Land east of the inverted plate's raised tip and follow it.
            original = target
            target = lambda: (original()[0] + .35, original()[1])
        yield from super().steer(target, seconds, **kwargs)


class SpikesN64Conveyor(SpikesN64ConveyorRoute):
    def checkpoint(self, message, *args, **kwargs):
        super().checkpoint(message, *args, **kwargs)
        if message == 'dropped into original SwitchD':
            self.conveyor_done = True

    def control(self, frame):
        keys = super().control(frame)
        return None if getattr(self, 'conveyor_done', False) else keys


control = SpikesN64Conveyor().control
