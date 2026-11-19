"""Normal T2 start through earned bull-ring capture, release and door exit."""
from fixtures.spikes_n64_appearance import SpikesN64AppearanceRoute


class SpikesN64BullRope(SpikesN64AppearanceRoute):
    def checkpoint(self, message, *args, **kwargs):
        super().checkpoint(message, *args, **kwargs)
        if message == "passed the original bull door":
            self.bull_door_done = True

    def control(self, frame):
        keys = super().control(frame)
        return None if getattr(self, "bull_door_done", False) else keys


control = SpikesN64BullRope().control
