"""Steer toward a moving guard and punch with the original keyboard controls."""

import math


def punch_guard(self, name, seconds, *, gap=.98, attacks=("shift",), straight=False):
    # straight: with MR64_PLAYER_OPENING the cartridge samples turn input when
    # a punch starts (retail turning strikes), so drop turns on that frame.
    start = self.t
    end = self.t + seconds
    previous_yaw = self.f("yaw")
    attack = -99
    saw = False
    while self.t < end:
        target = next((r for r in self.frame.entities.get(name, ())
                       if r["active"] == "1" and r["health"]), None)
        if target is None:
            if saw:
                return
            yield ()
            continue
        saw = True
        if float(target["health"]) <= 0:
            yield from self.hold(.85)
            return
        x, y, z, yaw = self.xyzh()
        player = self.frame.entities["PLAYER"][0]
        tx = float(target["x"]) + .15 * float(target["vx"])
        tz = float(target["z"]) + .15 * float(target["vz"])
        dx, dz = tx-x,tz-z
        distance = math.hypot(dx,dz)
        desired = math.remainder(math.atan2(dx,-dz)-yaw,math.tau)
        turn = math.remainder(yaw-previous_yaw,math.tau)
        previous_yaw = yaw
        keys = []
        if abs(desired-3.2*turn) > .11:
            keys.append("right" if desired-3.2*turn > 0 else "left")
        scale = max(-1.45,min(3.45,(distance-gap)*5)) / max(.001,distance)
        u,v = dx*scale-float(player["vx"]),dz*scale-float(player["vz"])
        fwd = u*math.sin(yaw)-v*math.cos(yaw)
        side = u*math.cos(yaw)+v*math.sin(yaw)
        if abs(fwd) > .26:
            keys.append("up" if fwd > 0 else "down")
        if abs(side) > .26:
            keys.append("x" if side > 0 else "z")
        if abs(desired) < .43 and distance < 1.48 and self.t - attack > .28:
            attack = self.t
            if straight:
                keys = [k for k in keys if k not in ("left", "right")]
        if self.t - attack < .098:
            keys.append(attacks[int((self.t - start) / 8) % len(attacks)])
        yield keys
    raise ValueError(f"failed to defeat {name} with original inputs")
