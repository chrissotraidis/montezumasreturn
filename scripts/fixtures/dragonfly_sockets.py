"""Bring both original discs back to HICHAIR and activate its lifts."""

import csv
import json

from fixtures.dragonfly_write import DragonflyWrite


class DragonflySockets(DragonflyWrite):
    def play(self):
        yield from super().play()
        yield from self.return_to_hichair()
        yield from self.install_discs()

    def cross_dome_bank(self):
        yield from self.steer_water(-16.72, -6.77, 2.05)

    def return_to_hichair(self):
        for x, z, seconds in (
            (-29.12, -17.10, .68), (-27.60, -16.08, .73),
            (-25.68, -14.88, .87), (-24.70, -12.98, .76),
            (-24.67, -9.55, 1.25), (-22.77, -7.65, 1.17),
        ):
            yield from self.steer_water(x, z, seconds)
        self.checkpoint("returned to the DOME high bank", ("DOME",))
        yield from self.cross_dome_bank()
        yield from self.hold(.33, "ctrl", "up")
        self.phase = "descending through the DOME air shaft"
        yield from self.swim_to(-16.675, -21.97, -6.76, 14, .48)
        self.checkpoint("at the ARCH tunnel", ("ARCH",))
        yield from self.return_from_arch()

    def return_from_arch(self):
        self.phase = "swimming back to DRAIN"
        yield from self.swim_to(-16.675, -21.96, 12.38, 13, .47)
        self.checkpoint("below the DRAIN opening", ("DRAIN",))
        self.phase = "ascending DRAIN toward HICHAIR"
        yield from self.swim_to(-16.675, 4.30, 12.42, 14, .59)
        yield from self.hold(.7, "ctrl")
        self.checkpoint("replenished air at HICHAIR surface", ("HICHAIR",))

    def active(self, name):
        return any(row["active"] == "1" for row in self.frame.entities.get(name, ()))

    def south_bank(self, seconds):
        # The side banks are above the waterline. Surface at the long
        # shallow ramp and walk around the edge of the pool from there.
        self.phase = "swimming along the pool to the shallow ramp"
        yield from self.swim_to(-16.64, 3.61, 43.3, seconds, .53,
                                lambda: self.f("player_z") > 41.9 and self.f("player_y") > 2.8)
        yield from self.swim_to(-16.64, 5.55, 45.28, 5, .40,
                                lambda: self.row["locomotion"] == "3" and self.f("player_y") > 4.55)
        yield from self.go(-16.63, 47.18, 4.8, .25)
        yield from self.aim(0)
        if self.f("player_y") < 5.8:
            raise ValueError("did not reach the dry shore")
        self.checkpoint("landed on the HICHAIR shore")

    def install_discs(self):
        yield from self.hold(.70, "up", "ctrl")
        yield from self.south_bank(29)
        yield from self.steer_water(-24.87, 47.65, 2.7)
        yield from self.steer_water(-24.86, 18.54, 9.15)
        if not self.active("DISCSL"):
            raise ValueError("west disc was not installed")
        self.checkpoint("placed the west disc")
        for keys in self.steer_water(-24.87, 47.5, 9.0):
            if self.f("lives") < 3:
                break
            yield keys
        if self.f("lives") < 3:
            self.checkpoint("lost a life after placing the west disc")
            self.phase = "waiting for the original pool respawn"
            yield from self.wait_for(lambda: self.room == "HICHAIR"
                                     and self.row["locomotion"] == "2"
                                     and 23 < self.f("player_z") < 34, 18)
            if not self.active("DISCSL"):
                raise ValueError("the original west socket did not persist through respawn")
            self.checkpoint("original HICHAIR pool respawn")
            yield from self.south_bank(20)
        yield from self.steer_water(-8.24, 47.52, 5.2)
        yield from self.steer_water(-8.24, 18.55, 9.15)
        if not self.active("DISCSR"):
            raise ValueError("east disc was not installed")
        self.checkpoint("placed the east disc")
        yield from self.hold(2)
        self.checkpoint("both original disc sockets active")

    def control(self, frame):
        if frame.campaign is None:
            return ()
        self.frame = frame
        if self.row["level"] != "water" or self.row["replay"] != "0":
            raise ValueError("expected original Dragonfly Dungeon gameplay")
        if self.f("lives") < 2:
            raise ValueError("unexpected second death in Dragonfly Dungeon")
        return next(self.plan, None)


control = DragonflySockets().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if end["room"] != "HICHAIR" or int(end["lives"]) < 2:
        raise ValueError("expected to install both discs in the original pool room")
    states = {"DISCSL": set(), "DISCSR": set()}
    heights = {"RUSTL": set(), "RUSTH": set()}
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["home_room"] != "HICHAIR":
                continue
            entity = row["id"]
            if entity in states:
                states[entity].add(row["active"])
            if entity in heights and row["y"] and all(s == {"0", "1"} for s in states.values()):
                heights[entity].add(float(row["y"]))
    if (any(s != {"0", "1"} for s in states.values())
            or any(not h or max(h) - min(h) < 4 for h in heights.values())):
        raise ValueError("did not observe both original discs and both moving lifts")
