"""Carry the two earned original Halls cubes to their stock sockets."""

import math

from fixtures.halls_north_cube import HallsNorthCube


class HallsNorthReturn(HallsNorthCube):
    def reverse_geer(self):
        self.phase = "returning from the original north cube guard"
        for x, z, seconds in ((-12.04, -322.50, 2.28), (-12.04, -317.15, 1.92)):
            yield from self.steer((x, z), seconds)
        yield from self.steer((-12.03, -315.62), .27, jump=True)
        yield from self.steer((-12.03, -315.62), 1.03)
        self.checkpoint("left the original north cube room", ("TOUND",))
        yield from self.steer((-12.02, -312.93), 1.24)
        yield from self.steer((-12.02, -311.53), 1.12)
        yield from self.steer((-13.35, -311.53), .88)
        yield from self.steer((-13.19, -309.64), 1.05)
        self.checkpoint("reached the original Geer north launch edge", ("GEER",))
        # Forward has a higher air speed than strafing. Face the jump
        # direction before crossing the last return gap.
        yield from self.aim(math.pi)
        self.geer_decks()
        yield from self.steer((-13.19, -309.64), .04)
        deadline = self.t + 13
        while self.t < deadline:
            y, z = self.geer_decks(.93)[2]
            if z < -304.42 and y < -.53:
                break
            yield from self.steer((-13.19, -309.64), .01)
        else:
            raise ValueError("missed the first original return Geer window")
        yield from self.gear_jump(2, -1.25, .93)

        for index in (2, 1):
            deadline = self.t + 14
            while self.t < deadline:
                sy, sz = self.geer_decks()[index]
                dy, dz = self.geer_decks(.76)[index - 1]
                _, y, z, _ = self.xyzh()
                if index == 1:
                    # The second return gap needs the deck's upward
                    # momentum, especially when the jump starts still.
                    window = (-.48 < sy < -.26 and z > sz + 1.61 and
                              self.geer_decks(.12)[index][0] > sy + .10 and (dz - 1.55) - z < 4)
                else:
                    window = sy < -.71 and z > sz + 1.34 and (dz - 1.55) - z < 3.15 and dy + .65 < y + .68
                if sz > self.GEER_PIVOTS[index] + 3.85 and abs(y - sy - .65) < .42 and window:
                    break
                if y < sy - 1.1:
                    raise ValueError(f"fell from original return Geer deck {index + 1}")
                yield from self.steer((-11.91, sz + 1.82), .01, maximum=4.1)
            else:
                raise ValueError("missed an original return Geer transfer window")
            if index == 1:
                # The camera is already facing south. A tiny sideways
                # correction caps forward air speed and can miss the
                # rising far deck; commit straight through touchdown.
                takeoff = self.t
                yield from self.hold(.28, "up", "ctrl")
                while self.t < takeoff + 2.05:
                    y, z = self.geer_decks()[0]
                    _, player_y, player_z, _ = self.xyzh()
                    if self.t > takeoff + .65 and .48 < player_y - y < .94 and player_z > z - 1.78:
                        break
                    # Landing at the trailing rim alone is insufficient;
                    # take another step onto the deck before braking.
                    yield ("up",)
                else:
                    raise ValueError("missed the first original Geer deck on return")
                self.checkpoint("boarded original Geer deck 1", ("GEER",))
            else:
                yield from self.gear_jump(index - 1, -1.52, .76)

        deadline = self.t + 14
        while self.t < deadline:
            sy, sz = self.geer_decks()[0]
            _, y, z, _ = self.xyzh()
            if z > -267.00 and y > .55 and self.geer_decks(.14)[0][0] > sy and abs(y - sy - .65) < .42:
                break
            if y < sy - 1.1:
                raise ValueError("fell from the final original return Geer deck")
            yield from self.steer((-11.91, sz + 1.70), .01, maximum=4.15)
        else:
            raise ValueError("missed the original Geer return exit window")
        yield from self.steer((-11.91, -262.90), .29, jump=True, maximum=4.25)
        yield from self.steer((-11.91, -262.90), 1.30, maximum=4.25)
        if self.f("player_y") < .32:
            raise ValueError("missed the original Geer return shelf")
        self.checkpoint("crossed the original Geer decks in reverse", ("GEER",))
        yield from self.steer((-10.71, -261.93), .99)
        yield from self.steer((-7.80, -261.93), .27, jump=True, maximum=4.25)
        yield from self.steer((-7.80, -261.93), 1.25, maximum=4.25)
        self.checkpoint("returned to the original conveyor approach", ("TOGEER",))

    def reverse_conveyors(self):
        self.phase = "crossing the original conveyors in reverse"
        yield from self.steer((-5.67, -261.93), 1.10)
        yield from self.steer((-5.67, -257.97), 1.80)
        yield from self.steer((-5.71, -255.78), 1.70)
        yield from self.measure_conveyors()
        deadline = self.t + 12
        while self.t < deadline:
            row = self.conveyors()[2]
            if float(row["z"]) < -253.03 and float(row["m11"]) * self.conveyor_direction < -.80:
                break
            yield from self.steer((-5.71, -255.78), .01)
        else:
            raise ValueError("missed the original return conveyor pickup")
        yield from self.board_conveyor(2, -.20, 1.30)

        for index in (2, 1):
            deadline = self.t + 18
            while self.t < deadline:
                destination, source = self.conveyors()[index - 1:index + 1]
                z = float(source["z"])
                _, y, pz, _ = self.xyzh()
                projected = self.conveyor_z(index - 1, destination, .91)
                if (z > -237.63 - 6 * index and projected - pz < 3.95 and
                        abs(pz - z) < .58 and .23 < y < .75 and abs(float(source["m11"])) > .72):
                    break
                if y < -.30:
                    raise ValueError("fell from an original return conveyor")
                moving_south = float(source["m11"]) * self.conveyor_direction > .82
                offset = .48 if moving_south and z > -238.55 - 6 * index else .12
                yield from self.steer((-5.71, z + offset), .01, maximum=4.1)
            else:
                raise ValueError("missed an original return conveyor transfer")
            yield from self.board_conveyor(index - 1, -.09, .91)

        deadline = self.t + 15
        while self.t < deadline:
            row = self.conveyors()[0]
            z = float(row["z"])
            _, y, pz, _ = self.xyzh()
            if pz > -237.48 and .24 < y < .75 and abs(pz - z) < .58 and abs(float(row["m11"])) > .75:
                break
            if y < -.30:
                raise ValueError("fell from the last original return conveyor")
            yield from self.steer((-5.71, z + .15), .01, maximum=4.1)
        else:
            raise ValueError("missed the original return conveyor exit window")
        yield from self.steer((-5.71, -234.20), .26, jump=True, maximum=4.2)
        yield from self.steer((-5.71, -234.20), 1.55, maximum=4.2)
        if self.f("player_y") < .45:
            raise ValueError("missed the original return conveyor shelf")
        self.checkpoint("crossed the three original conveyors in reverse", ("CONMAN",))
        yield from self.steer((-5.71, -231.70), 1.04)
        yield from self.steer((-3.01, -231.70), 1.28)
        self.checkpoint("exited the original conveyors", ("TOCONMAN",))

    def reverse_rings(self):
        self.phase = "crossing the original spinning rings in reverse"
        yield from self.steer((-1.24, -231.69), 1.10)
        yield from self.steer((-1.27, -228.92), 1.15)
        self.checkpoint("entered the original Ring corridor from the north", ("RING",))
        for index, takeoff in enumerate((-224.74, -219.74, -214.74), 1):
            deadline = self.t + 26
            while self.f("player_z") < takeoff + 2.70 and self.t < deadline:
                while (self.f("player_z") < takeoff or self.f("player_y") > .62) and self.t < deadline:
                    yield from self.steer((-1.30, takeoff + 2), .01, maximum=4.05)
                if self.t >= deadline:
                    break
                yield from self.steer((-1.30, takeoff + 3.90), .26, jump=True, maximum=4.10)
                yield from self.steer((-1.30, takeoff + 3.90), .88, maximum=4.10)
            if self.f("player_z") < takeoff + 2.70:
                raise ValueError(f"did not pass original return ring {index}")
            self.checkpoint(f"passed original return ring {index}")

    def return_to_hub(self):
        self.phase = "carrying the two original cubes to WSTART"
        for x, z, seconds in ((-1.27, -208.35, 1.70), (3.23, -208.35, 1.67),
                              (3.23, -203.08, 1.89), (-2.13, -203.08, 1.86),
                              (-2.15, -199.60, 1.54)):
            yield from self.steer((x, z), seconds)
        if self.f("health") < .75:
            yield from self.collect_return_melons()
        for x, z, seconds in ((-1.33, -199.68, .80), (-1.30, -197.79, 1.10),
                              (3.13, -197.79, 1.70),
                              (3.13, -192.48, 1.94), (-2.20, -192.48, 1.92),
                              (-2.20, -189.28, 1.31)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("returned both original cubes to WSTART", ("WSTART",))

    def collect_return_melons(self):
        # Both pickups are on the safe east shelf. No rotating deck is
        # required; return around the center divider in TTOO afterward.
        for x, z, seconds in ((-2.72, -199.47, .55), (-2.81, -198.97, .72),
                              (-3.03, -198.55, .68), (-3.60, -197.78, .73),
                              (-5.24, -197.79, 1.10), (-5.20, -199.19, 1.20),
                              (-5.20, -196.53, 1.20)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("visited both original east shelf watermelons", ("ROTATE",))
        for x, z, seconds in ((-5.20, -197.79, .83), (-4.14, -197.79, .82),
                              (-3.60, -197.78, .63), (-3.03, -198.55, .73),
                              (-2.81, -198.97, .68), (-2.72, -199.47, .67),
                              (-2.45, -199.65, .57), (-2.15, -199.65, .57)):
            yield from self.steer((x, z), seconds)

    def object_enabled(self, name):
        rows = self.frame.entities.get(name, ())
        if not rows:
            raise ValueError(f"trace original object {name}")
        return any(row["active"] == "1" for row in rows)

    def seat_cubes(self):
        self.phase = "using both original cube sockets"
        for index, z in enumerate((-187.74, -182.20), 1):
            cube = f"CUBE{index}"
            if self.object_enabled(cube):
                raise ValueError(f"original socket {index} already contained a cube")
            yield from self.steer((-1.56, z), 1.91)
            yield from self.steer((-.97, z), .80)
            if not self.object_enabled(cube):
                raise ValueError(f"did not fill original cube socket {index}")
            self.checkpoint(f"filled original cube socket {index}", ("WSTART",))

    def install_cubes(self):
        yield from self.seat_cubes()
        yield from self.steer((-1.82, -184.99), 1.46)
        yield from self.aim(math.pi / 2)
        yield from self.steer((.93, -184.99), 1.55)
        self.phase = "timing the original rotating boss door"
        yield from self.wait_for(lambda: abs(math.remainder(self.boss_door_angle() - 2.95, math.pi)) < .052, 3)
        yield from self.steer((8.03, -184.99), .30, jump=True, maximum=4.70)
        deadline = self.t + 2.4
        while self.room == "WSTART" and self.t < deadline:
            yield from self.steer((8.03, -184.99), .01, maximum=4.70)
        self.checkpoint("passed the opened original boss door", ("TOBOSS",))
        yield from self.steer((10.55, -185.02), 1.13)
        yield from self.steer((10.57, -175.48), 3.40)
        yield from self.steer((15.39, -175.48), 1.73)
        self.checkpoint("entered the original Montezuma arena", ("MROOM",))

    def boss_door_angle(self):
        row = next((r for r in self.frame.entities.get("MBDOOR", ()) if r.get("m00")), None)
        if row is None:
            raise ValueError("trace the original MBDOOR matrix")
        return math.atan2(float(row["m01"]), float(row["m00"])) % math.pi

    def play(self):
        yield from super().play()
        yield from self.reverse_geer()
        yield from self.reverse_conveyors()
        yield from self.reverse_rings()
        yield from self.return_to_hub()
        yield from self.install_cubes()


control = HallsNorthReturn().control
