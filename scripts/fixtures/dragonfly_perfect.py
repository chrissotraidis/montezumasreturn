"""Collect all sixty WATER treasures from WENTER using ordinary controls."""
import math

from fixtures.dragonfly_dome_pearls import DragonflyDomePearls, ENTITY_NAMES


class DragonflyPerfect(DragonflyDomePearls):
    diverted = False

    def swim_toward(self, point, arrived, seconds):
        start = self.t
        while self.t < start + seconds:
            if arrived():
                return
            x, y, z, yaw = self.xyzh()
            dx, dy, dz = point[0] - x, point[1] - y, point[2] - z
            horizontal = math.hypot(dx, dz)
            angle = math.remainder(math.atan2(dx, -dz) - yaw, math.tau)
            target_pitch = math.atan2(dy, horizontal)
            pitch = self.f("pitch")
            keys = []
            if abs(angle) > .065 and horizontal > .25:
                keys.append("right" if angle > 0 else "left")
            if abs(target_pitch - pitch) > .065:
                keys.append("down" if target_pitch > pitch else "up")
            facing = math.cos(pitch) * math.cos(target_pitch) * math.cos(angle) + math.sin(pitch) * math.sin(target_pitch)
            if facing > .4:
                keys.append("ctrl")
            yield keys
        raise ValueError("swim timed out during " + self.phase)

    def return_from_arch(self):
        self.phase = "collecting the ARCH basin pearls"
        for ident in ("42", "43", "44", "41"):
            pearl = self.pearl(ident)
            point = tuple(float(pearl[axis]) for axis in "xyz")
            yield from self.swim_toward(point, lambda: self.pearl(ident) is None, 20)
        # The deep sweep exhausts Max's air. The earned checkpoint retains both discs.
        yield from self.wait_for(lambda: self.f("lives") == 2, 8)
        yield from self.wait_for(lambda: self.room == "HICHAIR" and self.row["locomotion"] == "2", 12)
        yield from self.pitch_to(1.52, 2)
        yield from self.wait_for(lambda: self.f("air") > .99 and self.row["locomotion"] == "3", 12, "ctrl")

    def leave_east_socket(self):
        yield from self.steer_water(-16.68, 18.18, 3.8, True)
        if self.row["locomotion"] == "3":
            yield from self.hold(.46, "ctrl", "up")

    def ride_lifts(self):
        self.phase = "waiting in the water beside the low HICHAIR lift"
        def in_reach():
            return self.f("player_y") > 2.9 and self.lift("RUSTL") < 3
        def surfaced():
            return self.row["locomotion"] != "2"
        start = self.t
        while self.t < start + 28:
            if abs(self.f("player_x") + 16.68) < .65 and abs(self.f("player_z") - 12) < .7 and in_reach():
                break
            if not surfaced():
                for keys in self.swim_toward((-16.68, 5.15, 12), surfaced, 12):
                    yield keys
                    if in_reach():
                        break
            else:
                yield from self.steer_water(-16.68, 12, .06)
        self.phase = "boarding the lift from the surface"
        start = self.t
        while self.t < start + 14:
            if self.f("player_y") > 6.3 and abs(self.f("player_z") - 10) < 1.6:
                break
            if not surfaced():
                yield from self.swim_toward((-16.68, 5.25, 9.95), surfaced, 10)
            else:
                yield from self.steer_water(-16.68, 9.95, .06)
        else:
            raise ValueError("missed the low lift")
        yield from self.ride_boarded_lift()

    def cross_upper_slab(self):
        before = int(self.row["treasure"])
        for x in (-22.82, -10.26):
            yield from self.steer((x, 10.46), 2.48, jump=True)
            yield from self.steer((x, 15.13), 1.85)
            yield from self.steer((x, 10.46), 1.85)
            yield from self.steer((-16.70, 10.46), 2.31, jump=True)
        if int(self.row["treasure"]) != before + 2:
            raise ValueError("missed the two upper HICHAIR pearls")
        yield from super().cross_upper_slab()

    def land_nj_shelf(self):
        if self.diverted:
            yield from super().land_nj_shelf()
            return
        self.diverted = True
        before = int(self.row["treasure"])
        start = self.t
        while self.t < start + 12 and self.f("player_y") > -20:
            yield from self.steer((50.506, -55.185), .026, maximum=5.4)
        if int(self.row["treasure"]) != before + 9:
            raise ValueError("missed the NJ pearl column")
        if self.row["locomotion"] == "3":
            yield from self.hold(.46, "ctrl", "up")
        yield from self.swim_to(50.77, -18.85, -45.72, 16, .5, lambda: self.f("player_z") > -46)
        yield from self.swim_to(50.77, -17.09, -45.73, 8, .4,
                                lambda: self.row["locomotion"] == "3" and self.f("player_y") > -18.3)
        yield from self.aim(0)
        yield from self.jump_nj_return_bumper()
        yield from self.rise_nj()

    def jump_nj_return_bumper(self):
        if self.row["locomotion"] == "2":
            yield from self.swim_to(50.77, -20.25, -46.15, 12, .44)
            yield from self.pitch_to(1.52, 1.6)
            yield from self.wait_for(lambda: self.row["locomotion"] == "3", 6, "ctrl")
        yield from super().jump_nj_return_bumper()


control = DragonflyPerfect().control
