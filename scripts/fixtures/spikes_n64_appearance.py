"""Earn both inserted appearances through ordinary T2 progression."""
from fixtures.spikes_n64_water_wheel import SpikesN64WaterRoute


class SpikesN64AppearanceRoute(SpikesN64WaterRoute):
    def west_hammers(self, *, reverse):
        if not reverse:
            yield from super().west_hammers(reverse=False)
            return
        yield from self.steer((75.92, 32.65), .65)
        for z, target, seconds, increasing in ((31.2402, 29.6, 1.2, False),
                                                (28.0081, 26.9, 1.15, True)):
            self.phase = "observe the return MCWEST hammer clearance"

            def x():
                return next(float(e["x"]) for e in self.frame.entities.get("", ())
                            if e["home_room"] == "MCWEST" and e["z"]
                            and abs(float(e["z"]) - z) < .01)

            last = x()
            deadline = self.t + 4
            while self.t < deadline:
                now = x()
                clear = now > 76.15 and now > last if increasing else now < 74.75 and now < last
                if clear:
                    break
                last = now
                yield ()
            else:
                raise ValueError("missing return MCWEST hammer clearance")
            self.checkpoint("observed return hammer clearance")
            yield from self.steer((75.92, target), seconds)


class SpikesN64Appearance(SpikesN64AppearanceRoute):
    def checkpoint(self, message, *args, **kwargs):
        super().checkpoint(message, *args, **kwargs)
        if message == "consumed the brass ring at original moving approach":
            self.appearance_done = True

    def control(self, frame):
        keys = super().control(frame)
        return None if getattr(self, "appearance_done", False) else keys


control = SpikesN64Appearance().control
