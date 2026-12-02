"""Four diagonal button combinations from ordinary movement in the Temple cave."""


def control(frame):
    return keys_at(frame.tick)


def keys_at(tick):
    if tick >= 528:
        return None
    keys = ["pagedown"] if tick >= 355 else []
    for start, move, side in ((390, "up", "x"), (422, "down", "z"),
                              (454, "up", "z"), (486, "down", "x")):
        if start <= tick < start + 8:
            keys.extend((move, side))
    return keys


def verify(output):
    import csv
    import math

    def rows(filename, **fields):
        with (output / filename).open() as stream:
            return {int(r["tick"]): r for r in csv.DictReader(stream)
                    if all(r[key] == value for key, value in fields.items())}
    legs = rows("animation.csv", id="PLAYER_LEGS", node="0")
    player = rows("entities.csv", id="PLAYER")
    states = rows("campaign.csv")
    for start, stop, direction in ((391, 407, 1), (423, 440, -1), (455, 472, 1), (487, 504, -1)):
        phase = 10.
        for tick in range(start, stop+1):
            velocity = player[tick]
            speed = math.sqrt(sum(float(velocity[axis])**2 for axis in ("vx", "vy", "vz")))
            phase = (phase + direction * min(50., speed/.07) * float(states[tick]["sim_dt"])) % 38.999
            if legs[tick]["current"] != "MNTWALK" or abs(phase-float(legs[tick]["current_frame"])) > .002:
                raise ValueError(f"incorrect diagonal stride at tick {tick}")
        if legs[stop+1]["current"] not in ("MNTRSTAN", "MNTLSTAN"):
            raise ValueError(f"expected standing at tick {stop+1}")

    verify_releases(legs, .032, ((408, 422, "MNTRSTAN", 0, 9.6),
                                (441, 454, "MNTRSTAN", 0, 9.6),
                                (473, 486, "MNTLSTAN", .96, 9.999),
                                (505, 529, "MNTRSTAN", 0, 9.6)))


def verify_releases(legs, dt, intervals):
    for first, last, clip, initial, held in intervals:
        for tick in range(first, last + 1):
            row = legs[tick]
            frame = min(initial + (tick - first) * 60 * dt, held)
            if row["current"] != clip or abs(float(row["current_frame"]) - frame) > .002:
                raise ValueError(f"unexpected resting foot or frame at tick {tick}")
