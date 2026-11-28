"""Reverse the CIRCDRP orbit and open the timed door to the second tooth."""

from fixtures.monkey_n64_cannon import ENTITY_NAMES as CANNON_NAMES, MonkeyCannonClimb
from fixtures.monkey_second_tooth import MonkeySecondToothRoute

ENTITY_NAMES = CANNON_NAMES + ("CIRCLER", "CBUTTZL", "CBUTTZR", "TRAPPY")


class MonkeyTimedDoor(MonkeyCannonClimb, MonkeySecondToothRoute):
    def land_on_right_button(self):
        yield from super().land_on_right_button()
        # The dismount crosses the sensor twice. Step off and back on once
        # from the ledge to send the platforms toward the left button.
        yield from self.hold(.45)
        yield from self.drive((-51.88, 40.20), .85)
        yield from self.drive((-51.94, 38.53), .87)

    def play(self):
        yield from super().play()
        yield from self.open_tooth_door()


control = MonkeyTimedDoor().control
