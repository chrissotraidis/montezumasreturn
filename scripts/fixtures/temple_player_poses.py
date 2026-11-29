"""Ordinary retail key input for the opening body, strikes and directional gait."""


def control(frame):
    if frame.tick >= 930:
        return None
    for start, stop, keys in (
        (360, 366, ("shift",)), (395, 401, ("space",)),
        (430, 450, ("shift",)), (480, 485, ("shift",)),
        (515, 520, ("shift",)), (555, 565, ("ctrl",)),
        (600, 630, ("space",)), (650, 672, ("up",)),
        (690, 715, ("down",)), (735, 760, ("x",)),
        (780, 805, ("z",)), (820, 841, ("left",)),
        (850, 878, ("down",)), (890, 914, ("up", "z")),
    ):
        if start <= frame.tick < stop:
            return keys
    return ()
