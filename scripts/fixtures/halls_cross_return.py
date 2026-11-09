"""Install the earned Halls cross using the normal route in both directions.

Use halls_cross.py's feedback options and trace SCROSS and BLZONE.
"""

from contextlib import contextmanager

from fixtures.halls_cross import HallsCross
from fixtures.steering import steer_world


class _WorldView:
    def __init__(self, owner):
        self.owner = owner

    @property
    def t(self):
        return self.owner.t

    @property
    def frame(self):
        return self.owner.frame

    def xyzh(self):
        return tuple(float(self.owner.row[key]) for key in ("player_x", "player_y", "player_z", "yaw"))


class HallsCrossReturn(HallsCross):
    mirror = None

    @contextmanager
    def mirrored(self, x, z):
        # Reuse the outbound timings in coordinates rotated around the
        # bridge center. Steering still emits keys in the actual world.
        self.mirror = (x, z)
        try:
            yield
        finally:
            self.mirror = None

    def transform(self, x, z):
        if self.mirror is None:
            return x, z
        mx, mz = self.mirror
        return 2 * mx - x, 2 * mz - z

    def f(self, name):
        result = super().f(name)
        if self.mirror is not None and name in ("player_x", "player_z"):
            midpoint = self.mirror[0] if name == "player_x" else self.mirror[1]
            result = 2 * midpoint - result
        return result

    def steer(self, target, seconds, **options):
        if self.mirror is None:
            yield from steer_world(self, target, seconds, **options)
        else:
            def actual_target():
                return self.transform(*(target() if callable(target) else target))
            yield from steer_world(_WorldView(self), actual_target, seconds, **options)

    def orbit_platforms(self, room, pivot, center_z, rate, predict=0):
        actual_pivot, actual_z = self.transform(pivot, center_z)
        return [(obj, *self.transform(x, z)) for obj, x, z in
                super().orbit_platforms(room, actual_pivot, actual_z, rate, predict)]

    def deck_xz(self, obj, xoff=0, zoff=0):
        x, z = self.transform(*super().deck_xz(obj))
        return x + xoff, z + zoff

    def checkpoint(self, phase, expected=None):
        mirror = self.mirror
        self.mirror = None
        try:
            super().checkpoint(phase, expected)
        finally:
            self.mirror = mirror

    def back_to_fastlane(self):
        yield from self.steer((-104.11, -208.23), 2.55)
        yield from self.steer((-102.81, -208.23), .26, jump=True)
        yield from self.steer((-102.81, -208.23), .92)
        self.checkpoint("jumped the original guard-room exit", ("OTOUND",))
        for x, z, seconds in ((-99.65,-208.23,1.28),(-97.95,-208.15,.96)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("returned to the Fastlane west ledge", ("FASTLANE",))

    def reverse_fastlane(self):
        yield from self.aim(-2.624)
        with self.mirrored(self.FAST_PIVOTS[1], self.FAST_Z):
            yield from self.fastlane_bridge()
        yield from self.steer((-67.35,-208.22),.80)
        yield from self.steer((-65.72,-208.22),.88)
        self.checkpoint("returned across Fastlane", ("LLEAV",))

    def rooter_deck_offset(self, pivot, x, z):
        if (self.mirror is not None and pivot == self.ROOTER_PIVOTS[1] and
                x < pivot - .92 and z < self.ROOTER_Z - 1.25):
            return -1.08, -.52
        return super().rooter_deck_offset(pivot, x, z)

    def rooter_exit_jump(self):
        return (-59.23, -1.19, 4.28) if self.mirror is not None else super().rooter_exit_jump()

    def reverse_rooter(self):
        for x, z, seconds in ((-63.40,-208.19,1.05),(-63.40,-205.55,1.13),
                            (-63.40,-202.35,1.40),(-62.45,-202.35,.72)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("returned to the Rooter west ledge", ("ROOTER",))
        yield from self.aim(1.5716)
        with self.mirrored(self.ROOTER_PIVOTS[1], self.ROOTER_Z):
            yield from self.rooter_bridge()
        yield from self.steer((-31.50,-202.35),.74)
        yield from self.steer((-30.13,-202.35),.80)
        self.checkpoint("returned across Rooter", ("LLEEV",))

    def reverse_rotate(self):
        for x, z, seconds in ((-27.90,-202.35,1.12),(-27.90,-199.57,1.18),
                            (-28.14,-197.883,1.02)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("returned to the first bridge's west ledge", ("ROTATE",))
        yield from self.aim(1.5716)
        with self.mirrored(-16.629848, -197.843506):
            yield from self.across_rotating_bridge()
        yield from self.steer((-4.16,-197.79),.86)
        self.checkpoint("returned across the original rotating bridge", ("TTOO",))

    def return_to_ramps(self):
        for x, z, seconds in ((-3.60,-197.78,.63),(-3.03,-198.55,.73),(-2.81,-198.97,.68),
                            (-2.72,-199.47,.67),(-2.45,-199.65,.57),(-1.74,-199.61,.66),
                            (-1.55,-199.37,.58),(-1.45,-198.99,.58),(-1.34,-198.66,.54),
                            (-.27,-197.79,.88),(2.89,-197.79,1.28),(3.13,-194.96,1.32),
                            (3.13,-192.49,1.03),(5.98,-192.49,1.16)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("returned the original cross to RAMPS", ("RAMPS",))

    def install_cross(self):
        self.phase = "climbing the original cross ramps"
        z = -192.48
        yield from self.steer((7.80, z), .85)
        for i, (takeoff, land, height) in enumerate((
            (12.22, 16.89, 4.75), (22.52, 27.48, 9.30),
            (33.11, 38.06, 13.80), (43.67, 48.45, 18.20),
        ), 1):
            deadline = self.t + 5
            while self.t < deadline and self.f("player_x") < takeoff:
                yield from self.steer((land + .3, z), .01)
            self.checkpoint(f"jumping from original ramp {i}")
            yield from self.steer((land, z), .24, jump=True)
            for _ in range(7):
                yield from self.steer((land, z), .19)
            if self.f("player_y") < height:
                raise ValueError(f"missed original upper shelf {i}")
            self.checkpoint(f"landed above original ramp {i}")

        def enabled(name):
            rows = self.frame.entities.get(name, ())
            if not rows:
                raise ValueError(f"trace original object {name}")
            return any(row["active"] == "1" for row in rows)

        if enabled("SCROSS") or not enabled("BLZONE"):
            raise ValueError("the original cross socket should start empty")
        yield from self.steer((52.72, z), 1.65)
        if not enabled("SCROSS") or enabled("BLZONE"):
            raise ValueError("the original cross socket did not open its gate")
        self.checkpoint("installed the original cross and disabled its gate", ("RAMPUP",))
        # The installed cross sits on a solid pedestal. Go around its
        # north side before turning back toward the narrow exit.
        for x, target_z, seconds in ((52.22, -193.50, .72), (54.21, -193.50, .99),
                                      (55.62, z, .95), (60.52, z, 1.78)):
            yield from self.steer((x, target_z), seconds)
        self.checkpoint("used the opened cross gate", ("RAMPOUT",))

    def play(self):
        yield from super().play()
        yield from self.back_to_fastlane()
        yield from self.reverse_fastlane()
        yield from self.reverse_rooter()
        yield from self.reverse_rotate()
        yield from self.return_to_ramps()
        yield from self.install_cross()


control = HallsCrossReturn().control
