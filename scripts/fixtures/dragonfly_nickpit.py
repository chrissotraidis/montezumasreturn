"""Dismount the original SHSWING rope and reach the west key room."""

from fixtures.dragonfly_shswing import DragonflyShswing


class DragonflyNickpit(DragonflyShswing):
    def play(self):
        yield from super().play()
        yield from self.aim(0)
        self.checkpoint("facing the high SHSWING shore")
        self.phase = "swinging the rope toward the high shore"
        yield from self.wait_for(lambda: self.f("player_z") < -77.54
                                 and self.f("player_y") > 38.85, 2.0,"up")
        yield from self.wait_for(lambda: self.row["locomotion"] != "5", .45,"up","ctrl")
        self.checkpoint("released the original rope")
        yield from self.steer((-58.41, -80.72), 1.22)
        self.checkpoint("landed on the high SHSWING shore")
        if self.f("player_y") < 36.85:
            raise ValueError("missed the high shore")
        yield from self.steer((-53.12, -81.7), 1.9)
        self.checkpoint("entered TOKEY2", ("TOKEY2",))
        yield from self.cross_west_key_corridor()

    def cross_west_key_corridor(self):
        yield from self.steer((-48.6, -82.0), 1.48)
        yield from self.steer((-45.25, -87.82), 2.2)
        yield from self.steer((-45.25, -94.71), 2.4)
        self.checkpoint("entered NICKPIT", ("NICKPIT",))


control = DragonflyNickpit().control
