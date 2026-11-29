"""Complete the shipped four-room Circus boss layout using its four hammer hits."""

from fixtures.aztec_circus_boss import AztecCircusBoss
from fixtures.aztec_circus_finish import AztecCircusFinish

ENTITY_NAMES = ("KINGG", "KGHAM", "KGBUT0S", "KGBUT1S", "KG0", "KG1")


class CircusAlternate(AztecCircusFinish):
    control = AztecCircusBoss.control

    def checkpoint(self, label, rooms=()):
        rooms = tuple("KGROOMX" if room == "KGROOM" else room for room in rooms)
        super().checkpoint(label.replace("normal layout", "alternate layout"), rooms)

    def play(self):
        yield from self.fight_king()
        yield from self.wait_for(lambda: self.row["state"] == "4", 12)


control = CircusAlternate().control
