"""Finish normal Circus through the earned launcher gates at the live 16 ms clock."""
from fixtures.aztec_n64_finish import CircusFinish, ENTITY_NAMES as BASE_NAMES
from fixtures.guard_fight import punch_guard

ENTITY_NAMES = (*BASE_NAMES, "AGEORGE", "GECFHOOK", "PLAYER")


class CircusLiveFinish(CircusFinish):
    def drive(self, x, z, seconds, **options):
        if (x, z, seconds) == (6.32, 11.235, 1.68):
            # Line up with the return flinger before it lifts Max to the rope.
            x, z, seconds = 6.30, 11.20, 2.1
        yield from super().drive(x, z, seconds, **options)
        if (x, z) == (41.92, -20.5):
            yield from punch_guard(self, "GECFHOOK", 18, gap=1.30, attacks=("shift", "space"))

    def cross_fling(self):
        yield from punch_guard(self, "AGEORGE", 18, gap=1.30, attacks=("shift", "space"))
        yield from super().cross_fling()

    def fire_south(self):
        if self.active("SLINK"):
            yield from super().fire_south()
            return
        # The first shot can open both west and south before the ball returns.
        self.checkpoint("west shot also opened the south gate")
        for x, z, seconds in ((34.56, 108.63, .58), (34.54, 105.58, 1.15),
                              (30.55, 105.49, 1.50), (27.19, 105.67, 1.35)):
            yield from self.drive(x, z, seconds)

    def load_third_shot(self):
        x, y, z = self.entity_xyz("TOSSBLOK")
        if abs(x - 32.61) < .85 and abs(z - 108.34) < 1.4 and y < -6:
            return
        yield from super().load_third_shot()

    def fire_east(self):
        yield from self.drive(27.19, 105.68, .5)
        self.checkpoint("lined up with the loaded east launcher")
        previous = self.entity_xyz("EASTARG")[0]
        deadline = self.t + 4
        while self.t < deadline:
            current = self.entity_xyz("EASTARG")[0]
            if current >= 29.62 > previous:
                break
            previous = current
            yield ()
        else:
            raise ValueError("missed east gong firing window")
        yield from self.drive(27.19, 106.57, .70)
        if self.active("SHOTZONE"):
            raise ValueError("east switch press missed")
        yield from self.wait_for(lambda: not self.active("ELINK"), 8)
        self.checkpoint("earned open east launcher gate")

    def cross_south_hall(self):
        before = int(self.row["lives"])
        try:
            yield from super().cross_south_hall()
        except ValueError:
            if self.room != "BASHOOT2" or int(self.row["lives"]) >= before:
                raise
            self.checkpoint("respawned at the earned launcher flag")
            yield from self.enter_south_hall()
            yield from super().cross_south_hall()

    def fight_elevator_guard(self):
        yield from punch_guard(self, "SQGLEN", 20, gap=1.17, attacks=("space", "shift"))
        self.checkpoint("defeated the elevator guard", ("SQUIRTUP",))


control = CircusLiveFinish().control
