"""Finish normal Rat Race after an earned SPINDY regeneration."""
from fixtures.rat_n64_complete import ENTITY_FRAMES, ENTITY_NAMES, RatPortable


class RatLandings(RatPortable):
    returning_with_flower_key = False

    def climb_south_fork(self):
        self.returning_with_flower_key = True
        yield from super().climb_south_fork()

    def control(self, frame):
        row = frame.campaign
        if (row and self.returning_with_flower_key and row["level"] == "christ" and
                row["room"] == "SPINDY" and int(row["lives"]) == self.start_lives - 1):
            self.start_lives = int(row["lives"])
            self.returning_with_flower_key = False
            self.plan = self.resume_flower_route()
        return super().control(frame)

    def resume_flower_route(self):
        self.checkpoint("recovered at earned SPINDY checkpoint", ("SPINDY",))
        yield from self.aim(.787)
        yield from self.exit_spindy(approach_seconds=1)
        yield from self.climb_spiral()
        yield from self.leave_spiral()
        yield from self.finish_flower_route()


control = RatLandings().control
