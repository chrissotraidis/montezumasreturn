"""Rat Race: drop through the 18 VATOR pearls from the high ledge.

The pearls hang in a column at x 117.01, 2 units west of the ledge Max reaches
from the lift. The original route clears the first weight off the floor button
by rolling it west against the wall, where it can never be pushed again. Here
it is rolled north instead, so after the drop it can lower the lift once more.
The second weight then holds the lowered cage exactly as in the original
route, and Max rides back up to TOPVAT.
"""

import math

from fixtures.rat_n64_landings import ENTITY_FRAMES, ENTITY_NAMES, RatLandings

COLUMN = (117.01, -21.98)
BUTTON = (118.55, -21.98)
CAGE_X = 124.77


class RatVatorPearls(RatLandings):
    vator_done = False
    returning = False
    # The weight rolls on about 1.4 units after the push: -21.75 parks it
    # near z -20.45, clear of the button with room for Max behind it.
    park_z = -21.75
    # On the fixed 16 ms clock 3.5 s lines SWEEP's rods up as in the
    # normal route (2.0 also works; 1.5, 2.25, 3.0 and 3.75 miss a beam).
    after_hold = 3.5

    def dribble(self, name, target, tol=.3, seconds=20):
        """Walk round a weight and tap it toward target until it rests there."""
        self.phase = f"dribbling {name} to {target}"
        tx, tz = target
        end = self.t + seconds
        last = self.ball(name)
        boost = 1.0
        before_pulse = None
        while self.t < end:
            bx, bz = self.ball(name)
            speed = math.hypot(bx - last[0], bz - last[1]) / .016
            last = (bx, bz)
            dist = math.hypot(tx - bx, tz - bz)
            if speed > 1.5:
                yield []
                continue
            if dist < tol:
                return
            dx, dz = (tx - bx) / dist, (tz - bz) / dist
            sx = min(128.3, max(117.05, bx - dx * 1.0))
            sz = min(-19.85, max(-23.5, bz - dz * 1.0))
            px, pz = self.f("player_x"), self.f("player_z")
            gap = math.hypot(px - bx, pz - bz)
            behind = -((px - bx) * dx + (pz - bz) * dz) / (gap or 1)
            if not (behind > .9 and gap < 1.25):
                # Orbit the weight toward the far side rather than walk into it.
                ux, uz = px - bx, pz - bz
                ul = math.hypot(ux, uz) or 1
                ux, uz = ux / ul, uz / ul
                wx, wz = sx - bx, sz - bz
                wl = math.hypot(wx, wz) or 1
                wx, wz = wx / wl, wz / wl
                if ux * wx + uz * wz < .64 and ul < 2.2:
                    mx, mz = ux + wx, uz + wz
                    ml = math.hypot(mx, mz)
                    if ml < .2:
                        mx, mz = -uz, ux
                        ml = 1
                    ox = min(128.3, max(117.05, bx + mx / ml * 1.25))
                    oz = min(-19.85, max(-23.5, bz + mz / ml * 1.25))
                    yield self.steer(ox, oz)
                else:
                    yield self.steer(sx, sz)
                continue
            if before_pulse and math.hypot(bx - before_pulse[0], bz - before_pulse[1]) < .05:
                boost = min(4.0, boost * 1.5)
            else:
                boost = 1.0
            before_pulse = (bx, bz)
            pulse = max(4, min(40, int(dist * 9 * boost)))
            for _ in range(pulse):
                yield self.steer(bx + dx * 1.2, bz + dz * 1.2)
            for _ in range(6):
                yield []
        raise ValueError(f"could not dribble {name} to {target}: {self.ball(name)}")

    def vator_left(self):
        return sum(1 for e in self.frame.entities.get("TREASURE", ()) if e["home_room"] == "VATOR")

    def lift_y(self):
        return float(self.obj("PULV2")["y"])

    def push_ball(self, name, axis, target, aligned):
        if (name, axis, target) == ("PDPUSHA", "x", 117.48) and not self.returning:
            yield from self.clear_first_weight_north()
            return
        yield from super().push_ball(name, axis, target, aligned)

    def clear_first_weight_north(self):
        bx, bz = self.ball("PDPUSHA")
        self.checkpoint(f"clearing the first weight north from {(bx, bz)}")
        yield from self.point(bx + 1.25, bz - 1.3, .7)
        yield from self.point(bx, bz - 1.3, .7)
        yield from super().push_ball("PDPUSHA", "z", self.park_z, bx)
        yield from self.hold(1.2)
        self.checkpoint(f"first weight parked north of the button: {self.ball('PDPUSHA')}")

    def jump(self, run, takeoff, land, duration=1.13):
        yield from super().jump(run, takeoff, land, duration)
        if land == (120.88, -21.98) and not self.vator_done:
            self.vator_done = True
            yield from self.vator_column()

    def vator_column(self):
        before = self.vator_left()
        self.checkpoint(f"before the drop: first weight {self.ball('PDPUSHA')}, second {self.ball('PDPUSHB')}, lift y {self.lift_y():.2f}")
        yield from self.point(119.45, -21.98, 1.2)
        self.phase = "dropping through the VATOR pearl column"
        start = self.t
        end = self.t + 3.5
        while self.t < end and self.f("player_y") > 1.4:
            keys = self.steer(*COLUMN)
            if self.t < start + .3:
                keys = ["ctrl", *keys]
            yield keys
        yield from self.hold(.6)
        self.checkpoint(f"VATOR column: pearls left {before}->{self.vator_left()}, health {self.f('health'):.2f}")
        self.returning = True
        yield from self.return_up()

    def return_up(self):
        # With the lift up the shaft floor is open. Bring the second weight
        # west of the shaft first: once the cage is down, the east side can
        # only be reached through it.
        yield from self.dribble("PDPUSHB", (121.4, -21.98), tol=.3)
        self.checkpoint(f"second weight west of the shaft: {self.ball('PDPUSHB')}")
        # First weight back onto the button from the strip north of it.
        yield from self.dribble("PDPUSHA", BUTTON)
        self.checkpoint(f"first weight back on the button: {self.ball('PDPUSHA')}")
        self.phase = "waiting for the first weight to lower the lift again"
        yield from self.wait_for(lambda: self.lift_y() < 11.84, 9)
        self.checkpoint(f"lift lowered again (y {self.lift_y():.2f})")
        # Second weight into the lowered cage from the west, as in the original.
        # Leave the button along the south wall so the first weight stays put.
        bx, bz = self.ball("PDPUSHB")
        yield from self.point(bx - 1.3, -23.25, 1.2)
        yield from self.point(bx - 1.3, bz, .8)
        yield from super().push_ball("PDPUSHB", "x", 123.92, -21.98)
        yield from self.point(122.6, -21.98, .8)
        yield from self.hold(1.0)
        self.checkpoint(f"second weight in the lowered cage: {self.ball('PDPUSHB')}")
        ax, az = self.ball("PDPUSHA")
        self.checkpoint(f"first weight before clearing: {(ax, az)}, lift y {self.lift_y():.2f}")
        # Clear the first weight off the button; the cage weight holds the lift.
        ax, az = self.ball("PDPUSHA")
        yield from self.point(ax + 1.25, az + 1.2, 1.4)
        yield from self.point(ax + 1.22, az, .6)
        yield from super().push_ball("PDPUSHA", "x", 117.48, az)
        yield from self.point(122.4, -21.98, 1.72)
        self.checkpoint(f"cage held by the second weight (lift y {self.lift_y():.2f})")
        if self.lift_y() > 12.18:
            raise ValueError("the second weight did not hold the lift on the return")
        yield from self.point(123.25, -21.93, .67)
        end = self.t + .87
        while self.t < end:
            yield ["ctrl", *self.steer(124.13, -21.77)]
        yield from self.hold(.12)
        bx, bz = self.ball("PDPUSHB")
        yield from self.point(bx - .91, bz + .39, .55)
        end = self.t + 3
        while self.t < end:
            bx, bz = self.ball("PDPUSHB")
            if self.lift_y() > 12.04:
                break
            yield self.steer(min(125.18, bx + 1.17), bz + .28)
        yield from self.point(CAGE_X, -21.98, .56)
        self.checkpoint(f"reboarded the lift (lift y {self.lift_y():.2f})")
        yield from self.wait_for(lambda: self.f("player_y") > 19.60, 12)
        yield from super().jump((124.55, -21.98), (124.02, -21.98), (120.88, -21.98), 1.03)
        # Re-align with the moving rods further on after the detour.
        yield from self.hold(self.after_hold)


control = RatVatorPearls().control

