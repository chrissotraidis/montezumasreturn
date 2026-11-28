"""Earn both normal WATER discs and resurface in WRITE."""
from fixtures.dragonfly_n64_write_entry import DragonflyWriteEntry


class DragonflyTwoDiscs(DragonflyWriteEntry):
    def play(self):
        yield from super().play()
        yield from self.write_disc()
        yield from self.pitch_to(1.52, 2.65)
        yield from self.wait_for(lambda: self.f("air") > .99 and self.f("player_y") > 5.15,
                                 10, "ctrl")
        self.checkpoint("surfaced after the WRITE disc", ("WRITE",))


control = DragonflyTwoDiscs().control
