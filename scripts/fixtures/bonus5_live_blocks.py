"""Stomp the two floors of blocks using fixed 16 ms player inputs."""
from fixtures.bonus9_perfect import steer


# Landing points from the completed retail attract route, in stomp order.
LANDINGS = (
    (-3.268, -3.208), (0.179, -3.088), (3.074, -2.988), (2.36, 0.259),
    (1.896, 3.492), (0.036, 3.476), (-3.023, 2.318), (0.486, 0.282),
    (-0.264, -0.023), (0.118, 0.31), (-0.638, 0.443), (-0.838, 0.406),
    (-2.061, 0.324), (2.687, 0.579), (-0.264, 2.538), (-0.304, -2.288),
    (-4.696, -3.81), (0.042, -4.329), (3.19, -4.763), (3.76, 0.49),
    (3.662, 4.256), (0.153, 4.253), (-4.157, 3.388), (-4.01, -0.717),
    (-1.601, 1.174), (-1.488, -1.19), (0.627, -0.204), (2.493, 0.944),
    (1.401, -1.866),
)


def control(frame):
    row = frame.campaign
    if not row or row["state"] == "6":
        return None
    collected = int(row["treasure"])
    if collected == len(LANDINGS):
        return ()
    keys = steer(row, *LANDINGS[collected], speed=5.2)
    period = 80 if collected < 10 else 86
    if int(row["tick"]) % period < 19:
        keys.append("ctrl")
    return keys
