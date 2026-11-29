"""Play the west drum room and raise the first original Exit bridge."""

from fixtures.temple_to_rope import TempleToRope


class TempleDrum(TempleToRope):
    def velocity_y(self):
        return float(self.frame.entities["PLAYER"][0]["vy"])

    def play(self):
        yield from super().play()
        yield from self.drum_bridge()

    def follow_drum_rim(self):
        yield from self.steer_water(-93.22, -128.18, 3.55)
        self.checkpoint("high Drum walkway")

    def drum_bridge(self):
        # Stay below the pillar until the upper return from DRUM.
        yield from self.steer_water(-55.73, -125.88, 4.15)
        yield from self.steer_water(-65.60, -125.83, 3.05)
        self.checkpoint("passed west pillar at floor height")
        yield from self.steer_water(-66.65, -128.20, 1.1)
        yield from self.steer_water(-69.22, -128.23, 1.13, True)
        self.checkpoint("entered west side Drum room", ("DRUM",))
        yield from self.steer_water(-68.87, -114.18, 4.3)
        yield from self.steer_water(-70.14, -114.18, .55)
        self.checkpoint("first drum takeoff")
        self.phase = "jump toward the far edge of the first drum"
        yield from self.steer_water(-76.40, -114.18, 1.08, True)
        yield from self.wait_for(lambda: self.velocity_y() > 7, 1.2, "z")
        self.checkpoint("first drum bounced Max")

        # Move into range of the second drum before falling below its top.
        self.phase = "second drum bounce"
        for keys in self.steer_water(-83.0, -111.85, 3):
            if (self.velocity_y() > 7 and self.f("player_y") > -45.85
                    and self.f("player_x") < -79.8):
                break
            yield keys
        else:
            raise ValueError("missed the second drum")
        self.checkpoint("second drum bounced Max")
        yield from self.steer_water(-87.23, -117.08, 2.48)
        self.phase = "third drum bounce"
        yield from self.wait_for(lambda: self.velocity_y() > 7, 3)
        self.checkpoint("third drum bounced Max")
        # The north walkway is too far from the third drum. Land on the
        # west rim first and follow it around to the rising return path.
        yield from self.steer_water(-93.30, -117.12, 2.48)
        self.checkpoint("landed on west Drum rim")
        if self.f("player_y") < -38.0:
            raise ValueError("missed the high rim west of the third drum")
        yield from self.follow_drum_rim()
        yield from self.steer_water(-69.24, -128.22, 7.03)
        self.checkpoint("upper west portal approach")
        yield from self.steer_water(-66.6, -128.22, 1.05, True)
        self.checkpoint("returned to Exit via upper west portal", ("EXIT",))
        yield from self.steer_water(-63.68, -128.13, .86)
        yield from self.steer_water(-62.47, -128.10, .70, True)
        self.checkpoint("touched north bridge pillar")
        self.phase = "NorthBridge rises"
        yield from self.wait_for(
            lambda: any(row["active"] == "1" and -58 < float(row["x"]) < -52
                        and float(row["y"]) > -44
                        for row in self.frame.entities.get("NORTHBRIDGE", [])), 14)
        self.checkpoint("original north bridge rose")


control = TempleDrum().control
