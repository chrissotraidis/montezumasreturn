"""Return with the original Aztec Circus key and open the Fling gate.

Use aztec_circus_swing_return.py's feedback settings and trace SWMASK.
"""

from fixtures.aztec_circus_swing_return import AztecCircusSwingReturn


class AztecCircusFlingReturn(AztecCircusSwingReturn):
    def finish_reverse_swings(self):
        self.phase = "crossing from the spinner to the last rocker"
        deadline = self.t + 12
        previous_z = self.swing("spinner")[1]
        previous_target_z = self.swing("near")[1]
        while self.t < deadline:
            y, z = self.swing("spinner")
            target_y, target_z = self.swing("near")
            dt = self.f("sim_dt")
            vz = (z - previous_z) / dt
            target_vz = (target_z - previous_target_z) / dt
            previous_z, previous_target_z = z, target_z
            if self.f("player_y") < y + .16:
                raise ValueError("lost the spinner before the final transfer")
            # Take off while the next deck is still nearly stationary.
            if (z - target_z < 4.87 and target_y - y < .68 and target_vz > -.65 and
                    abs(self.f("player_z") - z + .62) < .55):
                break
            yield self.steering(33.56, z - .62, maximum=3.15, feed=(0, vz))
        else:
            raise ValueError("the original last rocker did not reach its pickup phase")
        yield from self.follow_swing("near", .57, 1.13, jump=.33, maximum=4.42)
        y, z = self.swing("near")
        if self.f("player_y") < y + .32 or abs(self.f("player_z") - z) > 1.17:
            raise ValueError("missed the last rocker deck")
        self.checkpoint("landed on the last original rocker")

        deadline = self.t + 12
        previous_y, previous_z = self.swing("near")
        while self.t < deadline:
            y, z = self.swing("near")
            dt = self.f("sim_dt")
            vy = (y - previous_y) / dt
            vz = (z - previous_z) / dt
            previous_y, previous_z = y, z
            if self.f("player_y") < y + .3:
                raise ValueError("fell from the last rocker")
            if z < 25.21 and y > 2.65 and vy > 0 and self.f("player_z") < 25.45:
                break
            yield self.steering(33.56, z - .53, maximum=3.15, feed=(0, vz))
        else:
            raise ValueError("no jump window onto the original exit ramp")

        yield from self.drive(33.57, 22.30, .34, jump=True)
        yield from self.drive(33.57, 22.30, .80)
        if self.f("player_y") < 4.1:
            raise ValueError("missed the original exit ramp")
        yield from self.drive(33.58, 20.52, .92)
        yield from self.hold(.12)
        yield from self.hold(.18, "ctrl")
        yield from self.drive(33.58, 19.42, .82, jump=True)
        self.checkpoint("jumped through the upper swing portal and landed", ("DROPHALL",))
        for x, z, seconds in ((33.65, 18.02, .82), (33.50, 17.05, .75), (29.79, 17.07, 1.22)):
            yield from self.drive(x, z, seconds)
        self.checkpoint("returned to Fling with the original key", ("FLING",))

    def ride_return_rope(self):
        yield from self.wait_for(lambda: self.f("player_x") > 24.30, 9, "up")

    def return_to_upper_fling(self):
        self.phase = "using the original Fling recovery jet"
        for x, z, seconds in ((26.15, 17.07, 1.27), (20.00, 15.52, 2.18),
                              (18.73, 11.07, 1.63), (13.43, 10.76, 2.02)):
            yield from self.drive(x, z, seconds)
        yield from self.wait_for(lambda: self.f("player_y") > 6.32, 8)
        yield from self.drive(11.18, 11.18, .97)
        if self.f("player_y") < 6:
            raise ValueError("missed the west Fling ledge")
        self.checkpoint("rose from the pit to the west ledge")
        yield from self.drive(6.32, 11.235, 1.68)
        yield from self.aim(3.13)

        # Match the same original arm pickup phase as the outbound climb.
        previous_x = self.fling_arm()[0]
        deadline = self.t + 7
        while self.t < deadline:
            x, y = self.fling_arm()
            if x >= 4.91 > previous_x and y < 2.08:
                break
            previous_x = x
            yield ()
        else:
            raise ValueError("the Fling arm did not reach its pickup phase")
        offset = self.t - 203.53
        deadline = self.t + 3.2
        while self.row["locomotion"] != "5" and self.t < deadline:
            yield self.hint(offset)
        if self.row["locomotion"] != "5":
            raise ValueError("did not grab the Fling rope on return")
        yield from self.ride_return_rope()
        yield from self.wait_for(lambda: self.row["locomotion"] != "5", .45, "ctrl")
        yield from self.hold(.75)
        if self.f("player_y") < 12:
            raise ValueError("missed the high Fling shelf")
        yield from self.drive(24.86, 20.94, 2.35)
        yield from self.drive(24.86, 22.70, .93)
        if self.active("SWMASK"):
            raise ValueError("the original Fling gate did not accept the key")
        self.checkpoint("used the original key to open the Fling gate", ("FLING",))

    def play(self):
        yield from super().play()
        yield from self.finish_reverse_swings()
        yield from self.return_to_upper_fling()


control = AztecCircusFlingReturn().control
