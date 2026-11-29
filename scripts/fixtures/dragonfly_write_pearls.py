"""Collect the eleven WRITE pearls and complete Dragonfly from its normal entrance."""
from fixtures.dragonfly_live_finish import DragonflyLiveFinish, ENTITY_NAMES


class DragonflyWritePearls(DragonflyLiveFinish):
    swarm_gap = 1.04
    lift_delay = 1.5

    def pearl(self, ident):
        return next((item for item in self.frame.entities.get("TREASURE", ())
                     if item["object"] == ident), None)

    def surface_for_air(self, pitch_seconds, height):
        yield from self.pitch_to(1.52, pitch_seconds)
        yield from self.wait_for(lambda: self.f("air") > .99 and self.f("player_y") > height, 12, "ctrl")

    def dive_from_surface(self):
        for duration in (.48, .77, .90, 1.25):
            for keys in self.hold(duration, "ctrl", "up"):
                if self.row["locomotion"] == "2":
                    return
                yield keys
            if self.row["locomotion"] == "2":
                return
            yield from self.hold(.25)

    def write_disc(self):
        # Cross the bridge to reach the separate pool on its south side.
        stack = [item for item in self.frame.entities.get("TREASURE", ()) if item["home_room"] == "WRITE"]
        if len(stack) != 11:
            raise ValueError("expected eleven pearls in the WRITE pool")
        stack.sort(key=lambda item: float(item["y"]), reverse=True)
        before = int(self.row["treasure"])
        yield from self.steer_water(-34.15, -17.89, 1.4)
        yield from self.steer_water(-34.15, -21.05, 1.6)
        for entry in stack:
            ident = entry["object"]
            item = self.pearl(ident)
            if not item:
                continue
            if self.f("air") < .5:
                yield from self.surface_for_air(2, 5.12)
            if self.row["locomotion"] == "3" and float(item["y"]) < self.f("player_y") - 1:
                yield from self.dive_from_surface()
            self.phase = "collecting a WRITE pearl"
            position = tuple(float(item[axis]) for axis in "xyz")
            yield from self.swim_to(*position, 14, .4, lambda: self.pearl(ident) is None)
        if int(self.row["treasure"]) != before + 11:
            raise ValueError("WRITE pearl stack incomplete")
        self.checkpoint("collected the WRITE pearl stack", ("WRITE",))
        yield from self.surface_for_air(2.65, 5.15)
        yield from self.aim(0)
        yield from self.steer_water(-33.44, -21., 1.45)
        yield from self.hold(.2)
        yield from self.steer_water(-36.3, -21.1, 1.15, True)
        yield from self.steer_water(-35.85, -19.12, 1.28)
        yield from self.steer_water(-35.64, -17.82, 1., True)
        yield from super().write_disc()

    def steer_water(self, target_x, target_z, seconds, jumping=False):
        start = self.t
        for keys in super().steer_water(target_x, target_z, seconds, jumping):
            on_bank = self.room == "HICHAIR" and self.f("player_y") >= 5.9 and abs(target_x) > 19
            if on_bank and self.row["locomotion"] == "1" and int((self.t - start) * 62.5) % 47 < 4:
                keys = [*keys, "ctrl"]
            yield keys

    def wait_for_lift(self):
        yield from self.hold(self.lift_delay)

    def ride_lifts(self):
        yield from self.wait_for_lift()
        yield from super().ride_lifts()


control = DragonflyWritePearls().control
