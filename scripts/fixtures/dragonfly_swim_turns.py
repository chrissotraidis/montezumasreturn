"""Exercise underwater pitch, yaw, release and both strokes after the opening dive."""
from fixtures.dragonfly_native_opening_arc import control as opening


def control(frame):
    if not frame.campaign:
        return ()
    time = float(frame.campaign["stage_seconds"])
    if time < 7.55:
        return opening(frame)
    for end, keys in ((8.15, ("down", "right")), (8.55, ("down",)), (8.85, ("ctrl",)),
                      (9.35, ()), (9.75, ("up", "left")), (10.05, ("space",)), (10.85, ())):
        if time < end:
            return keys
    return None
