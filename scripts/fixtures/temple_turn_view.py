"""Look down and turn in place in both directions in Temple's opening cave."""


def control(frame):
    tick = frame.tick
    if tick >= 580:
        return None
    keys = ["pagedown"] if tick >= 355 else []
    for first, last, direction in ((390, 425, "left"), (460, 495, "right"),
                                   (530, 535, "left"), (535, 540, "right")):
        if first <= tick < last:
            keys.append(direction)
    return keys
