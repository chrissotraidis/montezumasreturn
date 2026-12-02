"""Look down and strafe in both directions on the opening cave floor."""

import csv
import math


def control(frame):
    return keys_at(frame.tick)


def keys_at(tick):
    if tick >= 500:
        return None
    keys = ["pagedown"] if tick >= 355 else []
    for start, stop, key in ((390, 397, "x"), (418, 425, "z"),
                             (448, 455, "x"), (455, 465, "z")):
        if start <= tick < stop:
            keys.append(key)
    return keys


def verify(output):
    def trace(file, **fields):
        with (output / file).open() as stream:
            return {int(row["tick"]): row for row in csv.DictReader(stream)
                    if all(row[key] == value for key, value in fields.items())}

    poses = trace("animation.csv", id="PLAYER_LEGS", node="0")
    velocities = trace("entities.csv", id="PLAYER")
    states = trace("campaign.csv")
    intervals = ((391, 402, "MNTRSH"), (419, 435, "MNTLSH"), (449, 455, "MNTRSH"),
                 (456, 457, "MNTLSH"), (459, 475, "MNTLSH"))
    for start, stop, name in intervals:
        frame = 0.
        for tick in range(start, stop + 1):
            v = velocities[tick]
            speed = math.sqrt(sum(float(v[axis])**2 for axis in ("vx", "vy", "vz")))
            frame = (frame + min(1., speed/3.5)*30*float(states[tick]["sim_dt"])) % 20.999
            if poses[tick]["current"] != name or abs(float(poses[tick]["current_frame"])-frame) > .002:
                raise ValueError(f"unexpected strafe pose at tick {tick}")
    for tick in (390, 403, 418, 436, 448, 458, 476):
        if poses[tick]["current"] not in ("MNTRSTAN", "MNTLSTAN"):
            raise ValueError(f"expected standing legs at tick {tick}")
