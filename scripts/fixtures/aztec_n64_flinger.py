"""Play from the normal Circus entrance across the five stones into CFHOOK."""

from fixtures.aztec_n64_four_pads import CircusFourPads, ENTITY_NAMES


class CircusFlinger(CircusFourPads):
    def ledge(self, tx, tz, **options):
        # Max reaches the fifth platform's near edge at the native timeout.
        # Finish braking at its center before entering the bumper chute.
        if (tx, tz) == (13.55, -32.35):
            options["seconds"] = 2.05
        yield from super().ledge(tx, tz, **options)

    def circular_steps(self):
        # Let the sweeping arm pass while Max is still on the entry bank.
        yield from self.hold(3)
        yield from super().circular_steps()

    def play(self):
        yield from self.open_four_pads()
        yield from self.circular_steps()
        yield from self.hold(.3)


control = CircusFlinger().control
