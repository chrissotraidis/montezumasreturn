"""Carry the original Lair fuse and carrot back to Francis.

Use MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE and
--entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SL*,REPE,SCARROT,FRANCIS'.
"""

import csv
import json

from fixtures.lair_carrot_pickup import LairCarrotPickup


class LairFrancis(LairCarrotPickup):
    def play(self):
        yield from super().play()
        yield from self.leave_carrot_room()
        yield from self.cross_sliding_platforms()
        yield from self.return_west_across_spiral()
        yield from self.deliver_carrot()

    def reach_spiral_south_arm(self):
        # Leave the upper walkway to take two melons, then use the lift
        # through its north opening to return to the walkway.
        yield from self.enter_spiral()
        yield from self.exact(-.55, 1.43, 1.8)
        for z, seconds in ((.719, 3.35), (-11.76, 3.95)):
            previous = self.f("health")
            observed = False
            for keys in self.exact(5.57, z, seconds):
                yield keys
                health = self.f("health")
                if health > previous and abs(health - min(1, previous + .25)) < .001:
                    observed = True
                previous = health
            if not observed and previous < .999:
                raise ValueError("missed an east floor melon")
        self.checkpoint("collected the east floor melons", ("SPIRBRIT",))
        yield from self.return_to_spiral_lift()

    def return_to_spiral_lift(self):
        yield from self.exact(2.2, -3.95, 3)
        yield from self.exact(-.585, -4.09, 1.25)
        yield from self.hold(.54, "z", "ctrl")
        yield from self.exact(-.585, -5.88, .62)
        self.phase = "riding the central lift up"
        yield from self.wait_for(lambda: self.f("player_y") > 1.78, 6)
        self.checkpoint("rode the central lift to the upper cross", ("SPIRBRIT",))
        yield from self.exact(-.55, -13.14, 2.7)

    def leave_carrot_room(self):
        yield from self.exact(79.2, -8.36, 2.8)
        yield from self.exact(79.2, -10.25, .9)
        yield from self.exact(71.5, -10.25, 2.65)
        yield from self.ride_exit_rope()
        yield from self.return_through_guard_hall()

    def return_through_guard_hall(self):
        yield from self.exact(64.33, -8.82, .95)
        yield from self.hold(.85, "down", "ctrl")
        self.checkpoint("reentered the guard hall", ("YYYHALLT",))
        yield from self.hold(.08, "down")
        yield from self.wait_for(lambda: self.f("player_z") < -10.75, 1.65, "z", "ctrl")
        yield from self.exact(60.55, -15.82, 2.1)
        self.checkpoint("passed the guard on the way back", ("YYYHALLT",))

    def cross_sliding_platforms(self):
        yield from self.exact(51.12, -15.82, 3.6)
        self.checkpoint("activated the sliding platforms", ("FLATSLIT",))
        yield from self.wait_for(lambda: self.f("player_x") < 48.87, 2, "down")
        yield from self.hold(.89, "down", "ctrl")
        self.checkpoint("first platform landing", ("FLATSLIT",))
        for number, edge in enumerate((43.85, 38.75, 33.65, 28.55, 23.45, 18.35), 1):
            self.phase = f"crossing sliding platform {number}"
            yield from self.hold(.065, "down")
            yield from self.wait_for(lambda: self.f("player_x") < edge, 2, "down")
            yield from self.hold(.84, "down", "ctrl")
            if self.f("player_y") < 4.3:
                raise ValueError(f"missed the landing from sliding platform {number}")
        yield from self.exact(13.78, -15.82, 2.2)
        yield from self.exact(13.78, -9.88, 2.3)
        self.checkpoint("crossed all six sliding platforms", ("THALLT",))

    def return_west_across_spiral(self):
        yield from self.exact(13.8, -5.85, 1.4)
        yield from self.exact(1.22, -5.86, 3.45)
        self.checkpoint("east arm of SPIRBRIT", ("SPIRBRIT",))
        self.phase = "jumping across the center to the west arm"
        yield from self.wait_for(lambda: self.f("player_x") < .48, 2, "down")
        yield from self.hold(.63, "down", "ctrl")
        yield from self.exact(-1.88, -5.52, .61)
        self.checkpoint("west arm of SPIRBRIT", ("SPIRBRIT",))
        yield from self.hold(.53, "up", "x", "ctrl")
        yield from self.exact(-.55, -3.65, .83)
        self.checkpoint("north arm of SPIRBRIT", ("SPIRBRIT",))
        yield from self.exact(-.55, 1.43, 2)
        self.phase = "waiting for the low north platform"
        yield from self.wait_for(lambda: -2 < self.spiral_platform()[0] < -1.76 and
                                self.spiral_platform()[2] > 1.2, 18)
        yield from self.hold(.73, "down")
        self.phase = "riding the original platform to the west exit"
        yield from self.wait_for(lambda: self.spiral_platform()[0] < -7.65 and
                                -5.51 < self.spiral_platform()[2] < -5.05, 5)
        yield from self.hold(.65, "down", "ctrl")
        yield from self.exact(-11.1, -5.84, .6)
        self.checkpoint("returned to DONKSPIT", ("DONKSPIT",))

    def deliver_carrot(self):
        yield from self.exact(-14.75, -5.85, 1.65)
        yield from self.exact(-14.75, 2.49, 3)
        yield from self.exact(-19.6, 2.49, 1.7)
        self.checkpoint("entered the room with Francis", ("DONKEYT",))
        yield from self.exact(-19.72, 18.37, 5.5)
        yield from self.exact(-23.35, 18.35, 1.7)
        yield from self.exact(-23.35, 13.20, 2.4)
        self.checkpoint("placed the carrot behind Francis", ("DONKEYT",))
        if not self.active("SCARROT"):
            raise ValueError("missing the original carrot delivery action")
        yield from self.exact(-20.17, 13.8, 1.6)
        yield from self.exact(-20.17, -11.42, 8.6)
        yield from self.exact(-23.35, -11.43, 2.2)
        yield from self.exact(-23.35, -13.20, 2.4)
        self.checkpoint("crossed the north exit cleared by Francis", ("CANHALLT",))


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "CANHALLT" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or float(row["health"]) < .3):
        raise ValueError("did not clear the original Francis route with three lives")
    with (output / "entities.csv").open(newline="") as source:
        if not any(row["id"] == "SCARROT" and row["home_room"] == "DONKEYT" and
                   row["active"] == "1" for row in csv.DictReader(source)):
            raise ValueError("missing the original action exposing the carrot behind Francis")


control = LairFrancis().control
