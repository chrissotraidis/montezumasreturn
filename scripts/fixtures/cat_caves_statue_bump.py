"""Probe: punch the SCHNOZRZ statue head onto the sunken third pedestal.

In the original, the bumper under the sunken third pedestal threw Max across
the pit to (128.01, 41.20, 273.55), beside the headless statue's trigger zone
(x 126.78-127.18, z 272.55-273.17). Movables also take bumper impulses, so
the head may be meant to ride the same bumper.
"""

import math

from fixtures.cat_caves_statue_wall import CatCavesStatueWall, ENTITY_NAMES as WALL_NAMES

ENTITY_NAMES = WALL_NAMES
PEDESTAL = (126.67, 280.71)


class CatCavesStatueBump(CatCavesStatueWall):
    target = PEDESTAL

    def cross_weapon_hall(self):
        from fixtures.cat_caves_wind_pearls import CatCavesWindPearls
        yield from CatCavesWindPearls.cross_weapon_hall(self)
        yield from self.approach_pedestals()
        self.checkpoint("entered the concealed statue room", ("SCHNOZRZ",))
        # Leave the sinking third pedestal for the north walkway.
        yield from self.air_point(126.6, 283.6, duration=1.3, jump_hold=.6)
        yield from self.hold(2.0)
        self.describe("head dropped")
        yield from self.punch_head(self.target, 90)
        raise ValueError("probe stop")

    def head_row(self):
        return next(iter(self.frame.entities.get("STATHEAD", ())), None)

    def punch_head(self, target, seconds):
        tx, tz = target
        deadline = self.t + seconds
        punches = 0
        while self.t < deadline:
            row = self.head_row()
            hx, hy, hz = float(row["x"]), float(row["y"]), float(row["z"])
            if hy < 38 or hy > 43.5:
                self.describe(f"head left the walkway after {punches} punches")
                for _ in range(int(4 / .016)):
                    yield ()
                    r = self.head_row()
                    if int(self.t * 10) % 3 == 0:
                        self.describe(f"head flight v=({r.get('vx')},{r.get('vy')},{r.get('vz')})")
                return
            dx, dz = tx - hx, tz - hz
            dist = math.hypot(dx, dz)
            ux, uz = dx / dist, dz / dist
            if hz > 284.9:
                # Against the north wall Max cannot stand behind the head;
                # punch it diagonally off the wall first.
                ux, uz = math.copysign(.7071, dx), -.7071
            # A strike pushes along Max's facing. Pick a standing point beside
            # the head, on the walkway, with the head inside the strike window
            # (0.2-1.87 ahead, within 1.12 across) when facing the target.
            x, _, z, yaw = self.xyzh()
            best = None
            for k in range(144):
                a = (k % 72) * math.tau / 72
                radius = .95 if k < 72 else 1.1
                sx, sz = hx + radius * math.cos(a), hz + radius * math.sin(a)
                if not (self.walk_lo <= sz <= self.walk_hi):
                    continue
                ahead = (hx - sx) * ux + (hz - sz) * uz
                across = abs((hx - sx) * uz - (hz - sz) * ux)
                if ahead < .35 or across > 1.0:
                    continue
                cost = math.hypot(x - sx, z - sz) + 2 * across
                if best is None or cost < best[0]:
                    best = (cost, sx, sz)
            if best is None:
                raise ValueError(f"no punch position for head at ({hx:.2f},{hz:.2f})")
            _, sx, sz = best
            ahead_now = (hx - x) * ux + (hz - z) * uz
            across_now = abs((hx - x) * uz - (hz - z) * ux)
            if math.hypot(x - sx, z - sz) > .12 and not (.3 <= ahead_now <= 1.5 and across_now <= 1.0):
                yield from self.walk_clear((hx, hz), sx, sz)
                for _ in range(8):
                    yield ()
                continue
            desired = math.remainder(math.atan2(ux, -uz) - yaw, math.tau)
            if abs(desired) > .07:
                yield ["right" if desired > 0 else "left"]
                continue
            for _ in range(6):
                yield ["shift"]
            for _ in range(30):
                yield ()
            punches += 1
            r = self.head_row()
            self.describe(f"punch {punches} dist={dist:.2f}")
        raise ValueError("did not get the statue head off the walkway")

    walk_lo, walk_hi = 282.75, 285.45

    def walk_clear(self, head, sx, sz):
        """Step toward (sx, sz) without touching the head (0.85 contact)."""
        hx, hz = head
        for _ in range(int(1.2 / .016)):
            x, _, z, yaw = self.xyzh()
            gx, gz = sx, sz
            # Detour around the head when the straight line passes too close.
            vx, vz = sx - x, sz - z
            length = math.hypot(vx, vz)
            if length < .08:
                return
            t = max(0, min(1, ((hx - x) * vx + (hz - z) * vz) / (length * length)))
            cx, cz = x + vx * t, z + vz * t
            if math.hypot(cx - hx, cz - hz) < 1.0 and t < 1:
                ox, oz = cx - hx, cz - hz
                n = math.hypot(ox, oz) or 1
                gx, gz = hx + ox / n * 1.25, hz + oz / n * 1.25
            p = self.frame.entities["PLAYER"][0]
            wx, wz = max(-1.6, min(1.6, (gx - x) * 2.5)), max(-1.6, min(1.6, (gz - z) * 2.5))
            ex, ez = wx - float(p["vx"]), wz - float(p["vz"])
            fwd = ex * math.sin(yaw) - ez * math.cos(yaw)
            side = ex * math.cos(yaw) + ez * math.sin(yaw)
            keys = []
            if abs(fwd) > .25:
                keys.append("up" if fwd > 0 else "down")
            if abs(side) > .25:
                keys.append("x" if side > 0 else "z")
            yield keys


control = CatCavesStatueBump().control
