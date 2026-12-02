"""Look down in the cave, walk forward, coast to rest and walk backward."""

import csv
import math


def control(frame):
    tick = frame.tick
    if tick >= 530:
        return None
    keys = ["pagedown"] if tick >= 355 else []
    if 390 <= tick < 414:
        keys.append("up")
    if 454 <= tick < 478:
        keys.append("down")
    return keys


def verify(output):
    with (output / "campaign.csv").open() as stream:
        states = {int(r["tick"]): r for r in csv.DictReader(stream)}
    with (output / "entities.csv").open() as stream:
        player = {int(r["tick"]): r for r in csv.DictReader(stream) if r["id"] == "PLAYER"}
    with (output / "animation.csv").open() as stream:
        legs = {int(r["tick"]): r for r in csv.DictReader(stream)
                if r["id"] == "PLAYER_LEGS" and r["node"] == "0"}
    for start, end in ((391, 424), (455, 488)):
        frame = 10
        for i in range(start, end + 1):
            yaw = float(states[i]["yaw"])
            velocity = math.sin(yaw)*float(player[i]["vx"]) - math.cos(yaw)*float(player[i]["vz"])
            rate = max(-50, min(50, velocity / .07))
            frame = (frame + rate * float(states[i]["sim_dt"])) % 38.999
            if legs[i]["current"] != "MNTWALK" or abs(frame - float(legs[i]["current_frame"])) > .002:
                raise ValueError(f"unexpected walking clip or frame at native tick {i}")
        if legs[end+1]["current"] not in ("MNTRSTAN", "MNTLSTAN"):
            raise ValueError("missing transition back to standing")
