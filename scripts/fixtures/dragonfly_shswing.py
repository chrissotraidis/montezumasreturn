"""Cross the L guard hall and use the three BOOTY bouncers to reach the rope."""

from fixtures.dragonfly_streamer import DragonflyStreamer


class DragonflyShswing(DragonflyStreamer):
    def play(self):
        yield from super().play()
        yield from self.cross_guard_hall()
        yield from self.steer((-59.63, -59.9), .99)
        self.checkpoint("approached the first BOOTY bouncer")
        end = self.t + 3.5
        while self.t < end and self.velocity("vy") < 9:
            yield from self.steer((-59.64, -62.34), .042, jump=self.f("player_z") > -60.5)
        self.checkpoint("jumped to the first BOOTY bouncer")
        if self.velocity("vy") < 9:
            raise ValueError("first BOOTY bouncer did not launch Max")
        for x, z in ((-56.68, -67.92), (-59.79, -74.58)):
            self.phase = f"steering toward BOOTY at {z}"
            end = self.t + 3
            jumped = self.t
            while self.t < end:
                if self.t - jumped > .52 and self.velocity("vy") > 9:
                    break
                yield from self.steer((x, z), .026, maximum=4.3)
            self.checkpoint(f"next BOOTY launch at {z}")
            if self.velocity("vy") < 9:
                raise ValueError("missed original bouncer")
        yield from self.steer((-58.44, -79.92), 1.6, maximum=4.3)
        if self.row["locomotion"] != "5":
            raise ValueError("third bouncer did not reach the original horizontal rope")
        self.checkpoint("grabbed the original SHSWING rope")

    def cross_guard_hall(self):
        for x, z, duration, jump in (
            (-51.2, -40.25, 1.2, False), (-53.8, -44.22, 1.7, False),
            (-56.16, -48.1, 1.72, False), (-55.95, -52.2, 1.50, True),
            (-57.35, -55.55, 1.47, True), (-57.88, -58.64, 1.55, True),
        ):
            yield from self.steer((x, z), duration, jump=jump)
        self.checkpoint("entered SHSWING", ("SHSWING",))


control = DragonflyShswing().control
