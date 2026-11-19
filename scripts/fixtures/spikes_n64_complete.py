"""Full ordinary T2 route, including surface controls and both rotating pads."""
from fixtures.spikes_n64_conveyor import SpikesN64ConveyorRoute


class SpikesN64Complete(SpikesN64ConveyorRoute):
    def finish_skulls(self):
        yield from super().finish_skulls()
        self.phase = 'wait for the authored normal T2 exit'
        yield from self.wait_for(lambda: self.row['state'] == '4', 8)
        self.checkpoint('completed the authored normal T2 exit')


control=SpikesN64Complete().control
