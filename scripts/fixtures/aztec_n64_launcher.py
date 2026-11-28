"""Open all three Circus gong gates using the original launcher and returning ball."""

from fixtures.aztec_circus_east import AztecCircusEast
from fixtures.aztec_n64_west_gong import CircusWestGong, ENTITY_NAMES as WEST_NAMES

ENTITY_NAMES = (*WEST_NAMES, "SOUTARG", "SLINK", "EASTARG", "ELINK")


class CircusLauncher(CircusWestGong, AztecCircusEast):
    def load_returned_ball(self):
        yield from self.drive(28.15, 105.49, .66)
        deadline = self.t + 7
        while self.t < deadline:
            x, y, z = self.entity_xyz("TOSSBLOK")
            if x < 29 and abs(z - 109.4) < .2 and y < -5.6:
                break
            yield ()
        else:
            raise ValueError("west shot did not reach the loading floor")

        yield from self.drive(29.1, 109.90, 1.7)
        # Approach the west side against the sloped wall. Offset Max from the
        # ball's centerline before pushing it east into the central basket.
        yield from self.push_ball_from_west(offset=-.48, align_seconds=1.55)
        yield from self.drive(30.30, 110, .75)
        yield from self.drive(34.56, 110, 1.4)

    def load_third_shot(self):
        yield from self.drive(28.15, 105.49, .66)
        yield from self.drive(29.1, 107.20, .86)
        deadline = self.t + 12
        while self.t < deadline:
            x, y, z = self.entity_xyz("TOSSBLOK")
            if y < -5.6 and z < 109 and x > 28.5:
                break
            yield ()
        else:
            raise ValueError("south shot did not reach the loading groove")
        yield from self.drive(28.0, 107.5, 1.2)
        yield from self.drive(27.98, 108.7, 1.25)
        yield from self.push_into_basket()

    def open_three_gates(self):
        yield from self.fire_west_gong()
        yield from self.load_returned_ball()
        yield from self.fire_south()
        yield from self.load_third_shot()
        yield from self.fire_east()

    def play(self):
        yield from self.open_three_gates()
        yield from self.hold(2.2)


control = CircusLauncher().control
