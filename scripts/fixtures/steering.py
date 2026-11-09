"""World-space braking through the game’s original directional keys."""

import math


def steer_world(self, target, seconds, *, jump=False, maximum=3.8):
    """Brake toward a static or moving world XZ target using ordinary keys."""
    end = self.t + seconds
    while self.t < end:
        tx, tz = target() if callable(target) else target
        x, _, z, yaw = self.xyzh()
        p = self.frame.entities["PLAYER"][0]
        vx, vz = float(p["vx"]), float(p["vz"])
        dx = max(-maximum, min(maximum, 5.5 * (tx - x))) - vx
        dz = max(-maximum, min(maximum, 5.5 * (tz - z))) - vz
        forward = dx * math.sin(yaw) - dz * math.cos(yaw)
        right = dx * math.cos(yaw) + dz * math.sin(yaw)
        keys = []
        if abs(forward) > .23:
            keys.append("up" if forward > 0 else "down")
        if abs(right) > .23:
            keys.append("x" if right > 0 else "z")
        if jump:
            keys.append("ctrl")
        yield keys
