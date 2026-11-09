"""Ordinary input for Monkey Madness's cannon and nine spinning decks.

Trace PLAYER,SPHEAD1,SPHEAD2,SPHEAD3,SPDOOR and set
MONTE_ENTITY_ANONYMOUS_ROOM=FIRECATC for the moving deck transforms.
"""

import math

from fixtures.steering import steer_world


FIRE_CENTER = (-35.299595, 51.333881)
FIRE_DECK_Y = -2.699814


class MonkeyCannonRoute:
    drive = steer_world

    def launch_from_ape(self):
        self.checkpoint("at the third original spearhead", ("APEFACE",))
        # The spearhead jump ends over the lower hall. Use the east ramp
        # around the steep central lip to return to the cannon approach.
        yield from self.hold(.65)
        for x, z, seconds in ((-25.51, 20.85, 1.22), (-25.58, 24.82, 1.54),
                              (-27.67, 24.18, 1.18)):
            yield from self.drive((x, z), seconds)
        self.checkpoint("climbed the original east side of the APEFACE ramp")
        yield from self.aim(math.pi)
        yield from self.drive((-27.56, 27.84), 1.39)
        yield from self.drive((-27.56, 29.45), 1.05)
        self.checkpoint("entered original APECANON", ("APECANON",))
        yield from self.drive((-27.56, 31.55), 1.23)
        self.phase = "wait for all three original spearhead sockets"
        yield from self.wait_for(self.cannon_door_open, 5)
        self.checkpoint("opened original SPDOOR with all three spearheads")
        yield from self.drive((-27.55, 32.15), .60)
        yield from self.drive((-27.55, 34.77), 1.24)
        yield from self.hold(1.60)
        for keys in self.drive((-27.54, 42.9), 4.2):
            if self.room == "FIRECATC":
                break
            yield keys
        self.checkpoint("entered original FIRECATC", ("FIRECATC",))
        yield from self.drive((-34.85, 48.40), 2.40)

    def cannon_door_open(self):
        return (all(any(row["active"] == "1" for row in self.frame.entities.get(f"SPHEAD{i}", ()))
                    for i in (1, 2, 3))
                and any(row["z"] and float(row["z"]) > 31.60
                        for row in self.frame.entities.get("SPDOOR", ())))

    def fire_deck(self, index, radius, lead=0):
        row = next(row for row in self.frame.entities.get("", ())
                   if row["home_room"] == "FIRECATC" and row["y"]
                   and abs(float(row["y"]) - (FIRE_DECK_Y + index)) < .08)
        cx, cz = FIRE_CENTER
        angle = math.atan2(float(row["x"]) - cx, float(row["z"]) - cz)
        angle += (.50 if index % 2 == 0 else -.50) * lead
        return cx + radius * math.sin(angle), cz + radius * math.cos(angle)

    def distance_xz(self, target):
        return math.hypot(self.f("player_x") - target[0], self.f("player_z") - target[1])

    def climb_fire_decks(self):
        self.phase = "wait below the first original spinning deck"
        yield from self.wait_for(lambda: self.distance_xz(self.fire_deck(0, 4.08, .55)) < .90, 14)
        yield from self.drive(lambda: self.fire_deck(0, 4.08, .12), .99, jump=True, maximum=4.55)
        self.checkpoint("boarded original FIRECATC deck 0")
        if self.f("player_y") < FIRE_DECK_Y + .43:
            raise ValueError("missed first original spinning deck")
        for index in range(8):
            # The nine decks alternate inner and outer paddles. Wait for
            # their nearest edges to overlap before jumping up one floor.
            here = 3.52 if index % 2 == 0 else 2.36
            there = 2.28 if index % 2 == 0 else 3.61
            self.phase = f"align original FIRECATC decks {index} and {index + 1}"
            start = self.t
            while self.t < start + 11:
                p = self.fire_deck(index, here, .10)
                q = self.fire_deck(index + 1, there, .52)
                if self.t > start + .25 and self.distance_xz(p) < .57 and self.distance_xz(q) < 1.63:
                    break
                if self.f("player_y") < FIRE_DECK_Y + index + .35:
                    raise ValueError(f"fell off original deck {index}")
                yield next(self.drive(p, .017, maximum=2.50))
            else:
                raise ValueError(f"could not align original decks {index} and {index + 1}")
            yield from self.drive(lambda: self.fire_deck(index + 1, there, .13), .93,
                                  jump=True, maximum=4.85)
            self.checkpoint(f"jumped to original FIRECATC deck {index + 1}")
            if self.f("player_y") < FIRE_DECK_Y + index + 1 + .43:
                raise ValueError(f"missed original deck {index + 1}")

    def leave_fire_decks(self):
        self.phase = "ride the highest original deck to the west exit ledge"
        end = self.t + 16
        while self.t < end:
            target = self.fire_deck(8, 4.78, .07)
            future_z = self.fire_deck(8, 4.78, .27)[1]
            if (self.f("player_x") < -39.94 and abs(self.f("player_z") - 51.33) < .44
                    and future_z > 51.33):
                break
            if self.f("player_y") < 5.60:
                raise ValueError("fell off the original top deck")
            error = math.remainder(-math.pi / 2 - self.f("yaw"), math.tau)
            keys = list(next(self.drive(target, .018, maximum=2.55)))
            if abs(error) > .12:
                keys.append("right" if error > 0 else "left")
            yield keys
        else:
            raise ValueError("did not align top deck with the original exit")
        self.checkpoint("at the west edge of original deck 8")
        yield from self.hold(.115, "up")
        yield from self.drive((-44.03, 51.33), 1.31, jump=True, maximum=5.15)
        self.checkpoint("jumped from the top deck to the original west ledge")
        if self.f("player_y") < 6.20:
            raise ValueError("did not reach original west ledge")
        yield from self.drive((-47.85, 51.33), 1.63)
        self.checkpoint("entered original CATCHALL", ("CATCHALL",))
        yield from self.drive((-50.84, 51.29), 1.46)
        yield from self.drive((-51.62, 49.81), 1.05)
        yield from self.drive((-51.65, 46.15), 1.48)
        self.checkpoint("entered original CIRCDRP", ("CIRCDRP",))

    def reach_tooth_room(self):
        yield from self.launch_from_ape()
        yield from self.climb_fire_decks()
        yield from self.leave_fire_decks()
