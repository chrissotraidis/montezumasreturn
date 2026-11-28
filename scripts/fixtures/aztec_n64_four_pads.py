"""Open the four timed pads and enter CIRFLIN2 from regular Circus entry."""

from fixtures.aztec_circus import AztecCircus

ENTITY_NAMES = ("FBZONE1", "FBZONE2", "FBZONE3", "FBZONE4")


class CircusFourPads(AztecCircus):
    def play(self):
        yield from self.open_four_pads()
        yield from self.hold(2.2)


control = CircusFourPads().control
