"""Approach a native non-enemy torchbearer without striking it.

Shared key-only diagnostic for the original and portable engine; it does
not inject actor positions, health or outcomes.
"""
import math


def control(frame):
    row=frame.campaign
    if not row:
        return ()
    stage=float(row["stage_seconds"])
    targets=frame.entities.get("GCGEORGE2",[])
    if stage>=20:
        if not targets:
            raise ValueError("missing non-enemy land controller")
        return None
    if stage<9 or row["room"]!="NGCAVE" or not targets:
        return ()
    target=targets[0]
    dx=float(target["x"])-float(row["player_x"])
    dz=float(target["z"])-float(row["player_z"])
    distance=math.hypot(dx,dz)
    angle=math.remainder(math.atan2(dx,-dz)-float(row["yaw"]),math.tau)
    keys=[]
    if angle>.12: keys.append("right")
    if angle<-.12: keys.append("left")
    if abs(angle)<.3:
        if distance>2: keys.append("up")
        if distance<1.5: keys.append("down")
    return keys
