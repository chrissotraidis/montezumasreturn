"""Original native bull-ring reference; optional coast or normal release."""
import os

from fixtures.spikes_complete import SpikesComplete


class SpikesNativeBullRope(SpikesComplete):
    def __init__(self):
        super().__init__()
        self.rope_mode = os.environ.get("MONTE_NATIVE_ROPE_MODE", "door")
        if self.rope_mode not in ("door", "coast", "release"):
            raise ValueError("expected native rope mode door/coast/release")

    def checkpoint(self, message, *args, **kwargs):
        super().checkpoint(message, *args, **kwargs)
        if message == "the original bull door opened":
            if self.rope_mode == "coast":
                self.rope_coast = True
            elif self.rope_mode == "door":
                self.rope_done = True
        if message == "passed the original bull door" and self.rope_mode == "release":
            self.rope_done = True

    def control(self, frame):
        if getattr(self, "rope_coast", False):
            self.frame = frame
            if not hasattr(self, "coast_plan"):
                self.coast_plan = self.hold(10)
            return next(self.coast_plan, None)
        keys = super().control(frame)
        if getattr(self, "rope_done", False):
            return None
        return () if getattr(self, "rope_coast", False) else keys


control = SpikesNativeBullRope().control
