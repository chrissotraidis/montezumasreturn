"""Key-only contact with a moving torch flame, shared by native and host.

Native: MONTE_ENTITY_ANONYMOUS_ROOM=NGCAVE MONTE_ENTITY_MATRIX=1,
--entity-ids 'PLAYER,GCGEORGE*' --clock-step 8 --seconds 65 --close-on-stop.
Host: MR64_ATTACHMENT_ENTITIES=1. At most five real kick inputs; no injected
positions, damage, health or object outcomes.
"""
import csv
import math

previous_health = None
small_losses = 0
strikes = 0
kick_until = next_kick = 0


def control(frame):
    global previous_health, small_losses, strikes, kick_until, next_kick
    row = frame.campaign
    if not row:
        return ()
    stage, health = float(row["stage_seconds"]), float(row["health"])
    if previous_health is not None and 1e-6 < previous_health-health < .02:
        small_losses += 1
    previous_health = health
    if small_losses >= 6:
        return None
    if stage > 45:
        raise ValueError("no sustained flame contact before timeout")
    targets = frame.entities.get("GCGEORGE2", [])
    if stage < 9 or row["room"] != "NGCAVE" or not targets:
        return ()
    target = targets[0]
    if float(target["health"]) <= 0:
        raise ValueError("guard defeated before the fire contact proof")
    center = [float(target[k]) for k in ("x", "y", "z")]
    flames = [r for r in frame.entities.get("", ()) if r.get("home_room") == "NGCAVE" and r.get("x")
              and sum((float(r[k])-center[i])**2 for i, k in enumerate(("x", "y", "z"))) < 4]
    if not flames:
        return ()
    flame = min(flames, key=lambda r: sum((float(r[k])-center[i])**2
                                        for i, k in enumerate(("x", "y", "z"))))
    x, z, yaw = (float(row[k]) for k in ("player_x", "player_z", "yaw"))
    dx, dz = float(flame["x"])-x, float(flame["z"])-z
    angle = math.remainder(math.atan2(dx, -dz)-yaw, math.tau)
    keys = []
    if angle > .12: keys.append("right")
    if angle < -.12: keys.append("left")
    if abs(angle) < .4 and math.hypot(dx, dz) > .08: keys.append("up")
    if (stage > 13 and strikes < 5 and stage >= next_kick and
            math.hypot(center[0]-x, center[2]-z) < 1.9):
        kick_until, next_kick = stage+.12, stage+1
        strikes += 1
    if stage < kick_until: keys.append("shift")
    return keys


def verify(output):
    with (output/"campaign.csv").open() as source:
        rows = list(csv.DictReader(source))
    small = [float(a["health"])-float(b["health"]) for a, b in zip(rows, rows[1:])
             if 1e-6 < float(a["health"])-float(b["health"]) < .02]
    if len(small) < 6 or rows[-1]["lives"] != "3" or rows[-1]["score"] != "0":
        raise ValueError("expected repeated small native health loss with no death/reward")
