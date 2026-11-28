"""Ordinary input for the original CIRCDRP button, tooth and return.

Trace PLAYER,CIRCLER,CBUTTZL,TRAPPY and anonymous CIRCDRP transforms.
"""

import math


ORBIT_CENTER = (-58.083069, 38.550645)


def orbit_rows(route):
    return [row for row in route.frame.entities.get("CIRCLER", ())
            if row["home_room"] == "CIRCDRP" and row["x"] and row["z"]]


def orbit_position(row):
    return float(row["x"]), float(row["z"])


def orbit_object(route, identifier):
    return orbit_position(next(row for row in orbit_rows(route) if row["object"] == identifier))


def predict_reverse_orbit(position, seconds):
    cx, cz = ORBIT_CENTER
    angle = math.atan2(position[0] - cx, position[1] - cz) - .60 * seconds
    return cx + 5.8 * math.sin(angle), cz + 5.8 * math.cos(angle)


def ride_orbit(route, identifier, arrived, seconds, *, allow_fall=False):
    end = route.t + seconds
    while route.t < end:
        point = orbit_object(route, identifier)
        if arrived(point):
            return
        if route.f("player_y") < 6.76:
            if allow_fall:
                return
            raise ValueError("fell off original orbiting platform")
        # Keep inside the orbit to avoid being wedged against the room wall.
        inside = tuple(center + .89 * (coord - center)
                       for center, coord in zip(ORBIT_CENTER, point))
        yield next(route.drive(inside, .019, maximum=4.05))
    raise ValueError("original circling platform did not approach its target")


def orbit_in_window(route, window, seconds):
    route.phase = "wait for the original circling platform"
    matches = lambda: [row for row in orbit_rows(route) if window(*orbit_position(row))]
    yield from route.wait_for(lambda: bool(matches()), seconds)
    return matches()[0]["object"]


def left_door_open(route):
    return any(row["active"] == "0" for row in route.frame.entities.get("CBUTTZL", ())
               if row["home_room"] == "CIRCDRP")


class MonkeySecondToothRoute:
    def land_on_right_button(self):
        yield from self.drive((-51.94, 38.53), 1.37, maximum=4.6)

    def open_tooth_door(self):
        """Reach the left button via the original rope and right reverser."""
        yield from self.drive((-58.10, 45.93), 2.45)
        self.checkpoint("at the south edge of original CIRCDRP orbit", ("CIRCDRP",))
        target = (-58.10, 44.40)
        nearest = lambda: min(orbit_rows(self), key=lambda row: math.dist(orbit_position(row), target))
        self.phase = "wait to board the original CIRCDRP orbit"
        yield from self.wait_for(lambda: math.dist(orbit_position(nearest()), target) < 1.10, 15)
        token = nearest()["object"]
        yield from self.drive(lambda: orbit_object(self, token), .91, jump=True, maximum=5.0)
        self.checkpoint("boarded original CIRCDRP orbit")
        if self.f("player_y") < 6.76:
            raise ValueError("missed the original circling platform")
        # The side landing stops Max; drop to the safe floor by the rope.
        yield from ride_orbit(self, token, lambda p: p[0] > -52.45 and p[1] < 38.75, 9,
                             allow_fall=True)
        yield from self.drive((-51.10, 41.46), 1.45)
        yield from self.aim(math.pi / 2)
        yield from self.hold(.25, "ctrl")
        self.phase = "grab and climb the original CIRCDRP recovery rope"
        yield from self.wait_for(lambda: self.row["locomotion"] == "4", 1.25, "up")
        yield from self.wait_for(lambda: self.f("player_y") > 9.62, 4, "up")
        # On the rope the turn keys orbit it in the opposite direction.
        for _ in range(15):
            error = math.remainder(-.43 - self.f("yaw"), math.tau)
            if abs(error) < .034:
                break
            yield from self.seq((min(.30, max(.034, (abs(error) - .04) / 3.05)),
                                 "left" if error > 0 else "right"), (.16,))
        yield from self.hold(.095, "ctrl")
        yield from self.wait_for(lambda: self.row["locomotion"] != "4", .7)
        yield from self.land_on_right_button()
        yield from self.hold(.24)
        self.checkpoint("dismounted at the original right button and reversed the orbit")
        token = yield from orbit_in_window(self, lambda x, z: x > -52.75 and 37.18 < z < 37.72, 9)
        yield from self.drive(lambda: predict_reverse_orbit(orbit_object(self, token), .19),
                              1.29, jump=True, maximum=5.1)
        self.checkpoint("boarded the original reversed orbit")
        yield from ride_orbit(self, token, lambda p: p[0] < -63.45 and 39.72 < p[1] < 40.49, 12)
        yield from self.drive((-64.24, 38.55), 1.06, jump=True, maximum=5.0)
        self.checkpoint("opened the original timed second-tooth door")
        if not left_door_open(self):
            raise ValueError("did not press the original left button")

    def get_tooth_and_slide(self):
        score = self.f("score")
        yield from self.drive((-58.08, 27.31), 1.46)
        if self.f("score") == score:
            yield from self.drive((-58.08, 27.12), .92, jump=True)
        self.checkpoint("collected the original second tooth")
        if self.f("score") != score + 100:
            raise ValueError("did not receive the original second-tooth award")
        yield from self.drive((-58.08, 27.80), .56)
        self.phase = "drop through the original second-tooth trap"
        yield from self.wait_for(lambda: self.room == "FIGHTSLD", 6)
        self.checkpoint("dropped through the original tooth floor", ("FIGHTSLD",))
        for keys in self.drive((-48.68, 27.96), 4.4, maximum=5.0):
            if self.room == "SANDLAND":
                break
            yield keys
        self.checkpoint("slid into original SANDLAND", ("SANDLAND",))

    def from_left_to_tooth(self):
        # The teeth of the wall block a direct northward jump from the
        # left button. Use the lower floor, the rope, and the right button
        # to ride the northbound side while the original timer is open.
        self.phase = "cross the original lower floor to the rope during the door timer"
        for keys in self.drive((-51.08, 41.46), 4.70, maximum=6.30):
            error = math.remainder(math.pi / 2 - self.f("yaw"), math.tau)
            if (self.f("player_x") > -51.25 and abs(self.f("player_z") - 41.46) < .20
                    and abs(error) < .12):
                break
            turn = ("right" if error > 0 else "left",) if abs(error) > .10 else ()
            yield tuple(keys) + turn
        self.checkpoint("at original rope during the tooth door timer")
        yield from self.hold(.23, "ctrl")
        self.phase = "climb original recovery rope during the timer"
        yield from self.wait_for(lambda: self.row["locomotion"] == "4", 1.30, "up")
        yield from self.wait_for(lambda: self.f("player_y") > 9.55, 3, "up")
        end = self.t + 2.40
        while self.t < end:
            error = math.remainder(-.43 - self.f("yaw"), math.tau)
            if abs(error) < .15:
                break
            yield ("left" if error > 0 else "right",)
        yield from self.hold(.095, "ctrl")
        yield from self.wait_for(lambda: self.row["locomotion"] != "4", .45)
        yield from self.drive((-51.94, 38.53), 1.37, maximum=5.20)
        self.checkpoint("reversed the original orbit again before the tooth timer expired")
        token = yield from orbit_in_window(self, lambda x, z: x > -52.75 and 39.32 < z < 39.92, 6)
        yield from self.drive(lambda: predict_reverse_orbit(orbit_object(self, token), -.19),
                              1.24, jump=True, maximum=5.30)
        self.checkpoint("boarded northbound original orbit")
        if not 6.98 < self.f("player_y") < 7.55:
            raise ValueError("did not land on the original northbound orbit")
        self.phase = "ride the original northbound orbit to the tooth door"
        yield from ride_orbit(self, token, lambda p: p[0] < -55.95 and p[1] < 33.25, 6)
        self.phase = "move to the north edge of the original orbit before jumping"
        end = self.t + 2.40
        while self.t < end:
            x, z = orbit_object(self, token)
            if self.f("player_z") < 32.36 and abs(self.f("player_x") + 58.08) < .84:
                break
            if self.f("player_y") < 6.90:
                raise ValueError("fell off the northbound original orbit")
            yield next(self.drive((x - .10, z - .74), .019, maximum=4.55))
        else:
            raise ValueError("did not reach the north edge of the original orbit")
        self.checkpoint("at the north edge of the original orbit")
        yield from self.hold(.095, "up")
        yield from self.drive((-58.08, 29.62), 1.18, jump=True, maximum=5.30)
        self.checkpoint("landed by the original timed second-tooth door")
        if self.f("player_y") < 7.14 or self.f("player_z") > 30.50:
            raise ValueError("missed the original tooth ledge")
        yield from MonkeySecondToothRoute.get_tooth_and_slide(self)

    def take_second_tooth(self):
        yield from MonkeySecondToothRoute.open_tooth_door(self)
        yield from MonkeySecondToothRoute.from_left_to_tooth(self)

    def return_to_jaw(self):
        self.checkpoint("return with the original second tooth", ("SANDLAND",))
        for x, z, seconds in ((-48.25, 25.53, 1.30), (-44.98, 25.52, 1.65),
                              (-40.10, 25.49, 1.92), (-38.68, 25.56, 1.15)):
            yield from self.drive((x, z), seconds)
        self.checkpoint("at the foot of the original SANDLAND exit ramp")
        yield from self.hold(.14)
        yield from self.drive((-37.30, 25.56), 1.10, jump=True)
        yield from self.drive((-33.88, 25.55), 1.64)
        self.checkpoint("left original SANDLAND", ("APEFACE",))
        for x, z, seconds in ((-31.24, 25.53, 1.20), (-27.72, 24.19, 1.52),
                              (-27.71, 14.41, 3.85), (-27.58, 12.76, 1.03)):
            yield from self.drive((x, z), seconds)
        self.checkpoint("returned through original TOAPE", ("TOAPE",))
        for x, z, seconds in ((-27.99, 8.20, 1.65), (-30.86, 5.18, 1.54),
                              (-34.97, 5.17, 1.75)):
            yield from self.drive((x, z), seconds)
        self.checkpoint("returned with the tooth to original APE", ("APE",))
