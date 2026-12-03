"""Collect the original normal Lair carrot using its movable bouncer.

Use MONTE_ENTITY_ANONYMOUS_ROOM=TICTACT,SPIRBRIT,BOUNCE and
--entity-ids='PLAYER,BOUNCEA,BOUNCEB,TIC*,UPPL*,SLID,REPE'.
"""

import csv
import json

from fixtures.lair_carrot import LairCarrot


class LairCarrotPickup(LairCarrot):
    def play(self):
        yield from super().play()
        yield from self.move_bouncer()
        yield from self.ride_exit_rope()
        yield from self.pick_up_carrot()

    def player_velocity(self, axis):
        return float(self.frame.entities["PLAYER"][0]["v" + axis])

    def room_entity(self, name, room):
        rows = [row for row in self.frame.entities.get(name, ()) if row["home_room"] == room]
        if len(rows) != 1:
            raise ValueError(f"expected one original {name} in {room}; include it in --entity-ids")
        return rows[0]

    def bouncer(self):
        for row in self.frame.entities.get("", ()):
            if row["home_room"] == "BOUNCE" and row["vx"] and 65 < float(row["x"]) < 84:
                return float(row["x"]), float(row["z"])
        raise ValueError("include BOUNCE in MONTE_ENTITY_ANONYMOUS_ROOM to observe the bouncer")

    carrot_bouncer_x = 71.74

    def move_bouncer(self):
        yield from self.exact(78.95, 1.30, 6.25)
        yield from self.exact(80.51, 1.28, 1.05)
        self.phase = "pushing the bouncer north"
        end = self.t + 6
        while self.bouncer()[1] >= -8.2 and self.t < end:
            error = self.bouncer()[0] - self.f("player_x")
            direction = max(-2.8, min(2.8, error * 8)) - self.player_velocity("x")
            keys = ["z"]
            if abs(direction) > .16:
                keys.append("up" if direction > 0 else "down")
            yield keys
        if self.bouncer()[1] >= -8.2:
            raise ValueError("could not push the original bouncer north")
        yield from self.hold(.55)
        bx, bz = self.bouncer()
        yield from self.exact(bx + 2, bz + 1.7, 1.05)
        yield from self.exact(bx + 1.95, bz, .95)
        yield from self.push_bouncer_west(self.carrot_bouncer_x)
        self.checkpoint("moved the bouncer below the entrance ledge", ("BOUNCE",))

    def push_bouncer_west(self, stop_x):
        self.phase = "pushing the bouncer toward the entrance ledge"
        end = self.t + 10
        while self.bouncer()[0] > stop_x and self.t < end:
            _, bz = self.bouncer()
            error = bz - self.f("player_z") + max(-.28, min(.28, (8.4 + bz) * .27))
            direction = max(-2.6, min(2.6, error * 9)) - self.player_velocity("z")
            keys = ["down"]
            if abs(direction) > .21:
                keys.append("x" if direction > 0 else "z")
            yield keys
        if self.bouncer()[0] > stop_x:
            raise ValueError("could not push the original bouncer west")
        yield from self.hold(.65)

    def ride_exit_rope(self):
        yield from self.exact(67.19, -11.05, 3.65)
        yield from self.aim(0)
        self.phase = "catching the rising rope"
        yield from self.wait_for(lambda: self.row["locomotion"] == "5", 2, "up", "ctrl")
        yield from self.dismount_to_entrance_ledge()

    def dismount_to_entrance_ledge(self):
        self.phase = "riding the rope up"
        yield from self.wait_for(lambda: float(self.room_entity("REPE", "BOUNCE")["y"]) > 6.48, 5)
        yield from self.hold(.38, "z")
        self.phase = "waiting for the rope swing toward the entrance ledge"
        yield from self.wait_for(lambda: self.f("player_z") > -12.25 and
                                self.player_velocity("z") > 0, 5, "down")
        yield from self.hold(1.06, "down", "ctrl")
        self.checkpoint("dismounted the rope onto the entrance ledge", ("BOUNCE",))
        yield from self.go(65.9, -8.42, 2, .18)
        yield from self.aim(1.57)
        if self.f("player_y") < 5.5:
            raise ValueError("missed the original entrance ledge")

    def pick_up_carrot(self):
        # Run off the lip onto the plate, then preserve forward speed during the bounce.
        starting_score = self.f("score")
        self.phase = "jumping down onto the bouncer"
        yield from self.wait_for(lambda: self.f("player_x") > 67.02, 2, "up")
        yield from self.wait_for(lambda: self.f("player_y") > 7.2, 2.5, "up", "ctrl")
        self.checkpoint("launched from the original bouncer", ("BOUNCE",))
        end = self.t + 4.8
        while self.f("player_x") < 84.45 and self.t < end:
            keys = ["up"]
            dz = max(-1.8, min(1.8, (-8.36 - self.f("player_z")) * 5)) - self.player_velocity("z")
            if abs(dz) > .55:
                keys.append("x" if dz > 0 else "z")
            yield keys
        self.checkpoint("above the glass enclosure", ("BOUNCE",))
        yield from self.exact(84.77, -8.36, 2.2)
        self.checkpoint("collected the carrot and lowered the glass", ("BOUNCE",))
        if self.f("score") - starting_score != 100 or float(self.room_entity("SLID", "BOUNCE")["y"]) >= 5:
            raise ValueError("missing the original 100-point carrot pickup and glass action")


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "BOUNCE" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or int(row["score"]) != 7200):
        raise ValueError("did not collect the original normal Lair carrot with three lives")
    with (output / "entities.csv").open(newline="") as source:
        if not any(row["id"] == "SLID" and row["home_room"] == "BOUNCE" and float(row["y"]) < 5
                   for row in csv.DictReader(source)):
            raise ValueError("missing the original carrot pickup's action lowering the glass")


control = LairCarrotPickup().control
