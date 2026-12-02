"""Use both original Dragonfly keys and take the updraft into the arena."""

from fixtures.dragonfly_boss import DragonflyBoss


class DragonflyFanRoute:
    def use_octopus_sockets(self):
        self.checkpoint("at the original east TSQUARE entrance", ("TSQUARE",))
        for x, z, duration in (
            (4.28, 1.18, 1.2), (1.02, -.74, 1.34), (-.55, -4.07, 1.4),
            (-1.77, -7.73, 1.4), (-2.04, -11.08, 1.34), (-2.04, -13.60, 1.03),
        ):
            yield from self.steer((x, z), duration)
        self.checkpoint("entered DIVE with both original keys", ("DIVE",))
        yield from self.descend_to_sockets()
        self.checkpoint("at the original DIVE sockets", ("DIVE",))
        yield from self.steer((-2.11, -14.56), 1.16)
        yield from self.steer((-2.11, -13.61), .83)
        if not self.active("OCF2") or not self.active("OCTZ2"):
            raise ValueError("first original key did not open the second socket")
        self.checkpoint("seated the first original octopus key")
        for x, z, duration in ((-2.10, -17.08, 1.37), (-2.10, -20.94, 1.42),
                               (-2.10, -24.80, 1.46), (-2.10, -25.35, .52)):
            yield from self.steer((x, z), duration)
        if not self.active("OCF1") or not self.active("FANFORCE"):
            raise ValueError("second original key did not open the air shaft")
        self.checkpoint("seated the second original octopus key")

    def descend_to_sockets(self):
        yield from self.steer((-4.35, -14.17), 1.28)
        self.phase = "descend beside the original DIVE bridge"
        yield from self.wait_for(lambda: self.f("player_y") < 1.05, 9)

    def take_updraft(self):
        for x, z, duration in ((-2.11, -23.0, 1.12), (-3.35, -21.70, .88), (-4.55, -20.45, .74)):
            yield from self.steer((x, z), duration)
        self.phase = "riding the original DIVE updraft"
        for keys in self.steer((-5.92, -19.61), 13):
            if self.f("player_y") > 31.9:
                break
            yield keys
        else:
            # After installing the real keys Max can stop at the lip
            # above PLUNGE. Jump across it into the original air stream.
            yield from self.hold(.16)
            for keys in self.steer((-5.92, -19.61), 5.2, jump=True, maximum=4.55):
                if self.f("player_y") > 31.9:
                    break
                yield keys
            else:
                raise ValueError("did not rise through the original fan shaft")
        self.checkpoint("riding the original DIVE updraft")
        yield from self.steer((-2.04, -19.60), 1.70)
        yield from self.steer((-2.04, -23.72), 1.55)
        yield from self.steer((-2.04, -24.09), .34)
        self.checkpoint("landed on the original upper DIVE bridge")
        if not 36.3 < self.f("player_y") < 37:
            raise ValueError("missed the original DIVE bridge")
        yield from self.steer((-2.04, -27.22), 1.10, jump=True, maximum=4.7)
        for x, z, duration in ((-2.17, -28.70, .78), (-3.81, -29.98, .92),
                               (-10.06, -30.77, 2.76), (-14.35, -30.84, 1.7),
                               (-18.29, -32.09, 1.60), (-20.70, -34.92, 1.33),
                               (-20.98, -37.37, 1.21)):
            yield from self.steer((x, z), duration)
        self.checkpoint("entered original DROPIT", ("DROPIT",))
        self.phase = "dropping into the original Dragonfly arena"
        for keys in self.steer((-20.92698, -37.40884), 8):
            if self.room == "BMIKES" and self.f("player_y") < 9:
                break
            yield keys
        else:
            raise ValueError("did not land in the original Dragonfly arena")
        self.checkpoint("arrived in the original Dragonfly arena", ("BMIKES",))

    def finish_dragonfly(self):
        yield from self.use_octopus_sockets()
        yield from self.take_updraft()
        yield from DragonflyBoss.defeat_swarm(self, "WATEND")
