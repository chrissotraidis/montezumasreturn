"""The Temple route for the N64 port: the native temple_complete fixture,
with waits where the original's timing relied on object phases.

The N64 engine runs a room's object clocks only while the room is seen (as
the original does), so after small timing differences a platform can be at
another point of its cycle when Max arrives. Each wait below holds the
route until the platform reaches the phase the native run met it in.
Drive it with n64/tools/sim_feedback.py.
"""
from fixtures.temple_complete import CompleteTemple, verify  # noqa: F401


class N64Temple(CompleteTemple):
    def lower_cavern(self):
        # The native route's timed walks and jumps, each followed by a short
        # walk to where the native run landed, so small differences do not add up.
        self.checkpoint("reached lower cavern")
        yield from self.go(-58.35, -6.75, 2.7, .28)
        yield from self.go(-58.48, -6.64, 1.0, .12)
        yield from self.aim(1.57)
        yield from self.seq((.51, "up"), (.98, "ctrl", "up"), (.20,))
        yield from self.go(-52.51, -6.69, 1.5, .15)
        yield from self.aim(1.04)
        yield from self.seq((.20, "up"), (.72, "ctrl", "up"), (.18,))
        yield from self.go(-48.87, -10.31, 1.5, .15)
        yield from self.aim(.53)
        # Native walks to the ledge's edge and the skull rises under Max there.
        yield from self.go(-47.14, -13.18, 2.0, .12)
        self.checkpoint("second gap in lower cavern")
        yield from self.ride_skull_up()
        yield from self.aim(-.08)
        yield from self.seq((.12, "up"), (.58, "ctrl", "up"), (.18,))
        yield from self.aim(-.42)
        yield from self.go(-50.92, -19.67, 2.4, .35)
        self.checkpoint("far end of the cavern ramp")
        yield from self.aim(-1.36)
        yield from self.seq((.12, "up"), (.67, "ctrl", "up"), (.55, "up"), (.25,))
        yield from self.aim(0.03)
        yield from self.go(-55.4, -32.7, 5.2, .35)
        self.checkpoint("entered Waterway", ("WATERWAY",))

    def skull(self):
        """Height of FALL's middle bouncing skull, the one Max rides."""
        for row in self.frame.entities.get("", ()):
            if row.get("home_room") == "FALL" and abs(float(row["x"]) + 48.158) < .3 \
                    and abs(float(row["z"]) + 13.70) < .3:
                return float(row["y"])
        raise ValueError("expected FALL's bouncing skull")

    def skull_descending(self):
        # Native walks off the ledge as the skull falls past y -47.2, so it is
        # low when Max arrives and lifts him on its next bounce.
        self.phase = "waiting for the FALL skull to fall"
        prior = self.skull()
        end = self.t + 3
        while True:
            y = self.skull()
            if y < prior and -47.35 < y < -47.05:
                return
            if self.t > end:
                raise ValueError("FALL skull did not come down")
            prior = y
            yield ()

    def ride_skull_up(self):
        # Native jumps off FALL's bouncing skull near the top of its bounce
        # (Max at y -46.5); ride it there first.
        self.phase = "riding the FALL skull up"
        yield from self.wait_for(lambda: self.f("player_y") > -46.75, 3)


control = N64Temple().control
