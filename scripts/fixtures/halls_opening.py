"""Reach the west shelf of the first rotating bridge in the normal Halls.

Use verify_native_feedback.py with --guest-args='-wwood.wpr wood',
--clock-step 8, --entity-ids=PLAYER and --close-on-stop.
"""

from fixtures.steering import steer_world
from fixtures.temple_waterway import Temple


class HallsOpening(Temple):
    steer = steer_world

    def control(self, frame):
        if not frame.campaign or "PLAYER" not in frame.entities:
            return ()
        self.frame = frame
        if self.row["level"] != "wood" or self.row["replay"] != "0" or self.row["level_mode"] != "0":
            raise ValueError("expected stock normal Halls of Montezuma gameplay")
        return next(self.plan, None)

    def approach_rotating_bridge(self):
        self.phase = "waiting for the original opening fall"
        yield from self.wait_for(lambda: self.room == "WSTART", 10)
        yield from self.hold(1.25)
        self.checkpoint("landed in the Halls of Montezuma", ("WSTART",))
        for x, z, seconds, room in (
            (-2.20, -187.54, 1.35, None), (-2.20, -190.52, 1.25, "SOLVE"),
            (-2.20, -192.48, 1.10, None), (1.18, -192.48, 1.48, "T0"),
            (3.13, -192.48, 1.00, None), (3.13, -195.84, 1.42, "L2"),
            (3.13, -197.79, 1.04, None), (-.27, -197.79, 1.48, "TTOO"),
        ):
            yield from self.steer((x, z), seconds)
            if room:
                self.checkpoint(f"entered {room}", (room,))
        # The full-height center divider separates the east and west
        # arms. Follow the walls around its north tip.
        for x, z, seconds in (
            (-1.34, -198.66, .85), (-1.45, -198.99, .54),
            (-1.55, -199.37, .58), (-1.74, -199.61, .58),
            (-2.45, -199.65, .65), (-2.72, -199.47, .54),
            (-2.81, -198.97, .70), (-3.03, -198.55, .69),
            (-3.60, -197.78, .73), (-5.15, -197.79, 1.04),
        ):
            yield from self.steer((x, z), seconds)
        self.checkpoint("walked around the divider to the rotating bridge", ("ROTATE",))

    def across_rotating_bridge(self):
        z = -197.84
        yield from self.steer((-5.55, z), .36)
        yield from self.steer((-9.40, z), .25, jump=True)
        for _ in range(5):
            yield from self.steer((-9.40, z), .20)
        self.checkpoint("landed on the first original rotating deck")
        # The three boards tip on contact and throw Max upward as he
        # advances across each pivot. Move during each resulting flight.
        for x, seconds in ((-10.43, .55), (-11.84, .48)):
            yield from self.steer((x, z), seconds)
        yield from self.steer((-15.30, z), .24, jump=True)
        for _ in range(5):
            yield from self.steer((-15.30, z), .20)
        yield from self.steer((-15.36, z), .37)
        self.checkpoint("landed on the second original rotating deck")
        for x, seconds in ((-16.43, .55), (-17.84, .48)):
            yield from self.steer((x, z), seconds)
        yield from self.steer((-21.32, z), .24, jump=True)
        for _ in range(6):
            yield from self.steer((-21.32, z), .21)
        self.checkpoint("landed on the third original rotating deck")
        for x, seconds in ((-22.43, .55), (-23.84, .48)):
            yield from self.steer((x, z), seconds)
        yield from self.steer((-27.88, z), .24, jump=True)
        for _ in range(6):
            yield from self.steer((-27.88, z), .24)
        if self.f("player_x") > -27.5 or self.f("player_y") < .55:
            raise ValueError("missed the original west shelf")
        self.checkpoint("crossed the original rotating bridge", ("ROTATE",))

    def play(self):
        yield from self.approach_rotating_bridge()
        yield from self.across_rotating_bridge()


control = HallsOpening().control
