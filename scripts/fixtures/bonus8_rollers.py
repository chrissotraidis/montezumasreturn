"""Jump from the icy approach and collect rotating pearls inside the first drum."""
from fixtures.bonus9_perfect import steer

phase = "approach"
wait = 0.
landing_tick = 0


def control(frame):
    global phase, wait, landing_tick
    row = frame.campaign
    if not row:
        return ()
    if row["state"] != "3":
        return None
    x, tick = float(row["player_x"]), int(row["tick"])
    if phase == "approach":
        if x < 5.8 and abs(float(row["vx"])) < .25:
            wait += .016
        if wait < .6:
            return steer(row, 5.62, 0)
        phase = "jump"
    if phase == "jump":
        keys = steer(row, 2.24, 0)
        if 2.7 < x < 5.6:
            keys.append("ctrl")
        if x < 2.7:
            phase, landing_tick = "inside", tick
        return keys
    lane = (2.24, .03, -2.17)[min(2, int(row["treasure"]) // 6)]
    keys = steer(row, lane, 0)
    if (tick - landing_tick) % 9 < 4:
        keys.append("ctrl")
    return keys
