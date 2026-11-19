"""Original full T2 route, retaining feedback until the authored exit."""
from fixtures.spikes_native_conveyor import SpikesNativeConveyor
from fixtures.spikes_complete import SpikesComplete


class SpikesNativeComplete(SpikesNativeConveyor):
    def checkpoint(self, message, *args, **kwargs):
        # Continue beyond the conveyor component's SWITCHD stopping point.
        SpikesComplete.checkpoint(self, message, *args, **kwargs)

    def finish_skulls(self):
        yield from super().finish_skulls()
        self.phase = 'wait for the authored normal T2 exit'
        yield from self.wait_for(lambda: self.row['state'] == '4', 8)


control = SpikesNativeComplete().control
