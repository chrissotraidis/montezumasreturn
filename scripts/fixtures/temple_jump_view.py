"""Hold the original downward glance through a jump, airborne punch and kick."""


def control(frame):
    tick = frame.tick
    if tick >= 555:
        return None
    keys = []
    if tick >= 355:
        keys.append("pagedown")
    if any(start <= tick < start + 14 for start in (390, 450, 510)):
        keys.append("ctrl")
    if 458 <= tick < 466:
        keys.append("shift")
    if 518 <= tick < 526:
        keys.append("space")
    return keys
