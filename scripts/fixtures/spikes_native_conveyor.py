"""Native normal boarding/ride/exit reference, using ordinary held controls."""
from fixtures.spikes_complete import SpikesComplete


class SpikesNativeConveyor(SpikesComplete):
    def steer(self, target, seconds, **kwargs):
        yield from super().steer(target, seconds, **kwargs)
        if target == (88.94, 77.85) and kwargs.get('jump') and self.f('player_z') < 77.5:
            # Finish climbing the ESCAPE tread before checking its high shelf.
            yield from super().steer(target, .55, **kwargs)

    def checkpoint(self, message, *args, **kwargs):
        super().checkpoint(message, *args, **kwargs)
        if message == 'dropped into original SwitchD':
            self.conveyor_done = True

    def control(self, frame):
        keys = super().control(frame)
        return None if getattr(self, 'conveyor_done', False) else keys


control = SpikesNativeConveyor().control
