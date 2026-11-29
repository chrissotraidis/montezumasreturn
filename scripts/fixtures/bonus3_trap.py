"""Ride both trapezes and three vertical bouncers before crossing TRAP's upper bridge."""
from fixtures.bonus9_perfect import steer


class Trap:
    def __init__(self):
        self.phase = "first bouncer"

    def control(self, frame):
        row = frame.campaign
        if not row:
            return ()
        if row["state"] != "3":
            return None
        items = {int(item["object"]): item for item in frame.entities.get("TREASURE", ())}
        x, vy = float(row["player_x"]), float(row["vy"])
        riding = row["rope_horizontal"] == "1"
        phase = self.phase

        if phase == "first bouncer" and items.keys().isdisjoint(range(34, 42)):
            phase = "first pillar"
        if phase == "first pillar" and 0 not in items:
            phase = "catch eastbound"
        if phase == "catch eastbound" and riding:
            phase = "ride east"
        if phase == "ride east" and x > 11.9:
            phase = "release east"
        if phase == "release east" and x > 13 and not riding:
            phase = "east platform"
        if phase == "east platform" and items.keys().isdisjoint(EAST_GEMS):
            phase = "catch westbound"
        if phase == "catch westbound" and riding:
            phase = "ride west"
        if phase == "ride west" and x < 2.5:
            phase = "release west"
        if phase == "release west" and 1 not in items:
            phase = "second bouncer"
        if phase == "second bouncer" and items.keys().isdisjoint(range(42, 50)) and vy > 2:
            phase = "third bouncer"
        if phase == "third bouncer" and items.keys().isdisjoint(range(50, 58)) and vy > 2:
            phase = "roof"
        if phase == "roof" and 4 not in items:
            phase = "slope"
        if phase == "slope" and 5 not in items:
            phase = "bridge"
        if phase == "bridge" and 33 not in items and x > 12.3 and vy > 4:
            phase = "final ledge"
        self.phase = phase

        if riding:
            return ("ctrl",) if phase in ("release east", "release west") else ()
        tx, tz = TARGETS[phase]
        for index in GEMS.get(phase, ()):
            if index in items:
                tx, tz = float(items[index]["x"]), float(items[index]["z"])
                break
        keys = steer(row, tx, tz, speed=10, gain=7)
        if phase in ("first bouncer", "catch eastbound") and int(row["tick"]) % 28 < 8:
            keys.append("ctrl")
        if phase == "catch westbound" and x < 14.03:
            keys.append("ctrl")
        return keys


EAST_GEMS = (3, 12, 11, 10, 9, 13, 14, 15, 2)
GEMS = {
    "east platform": EAST_GEMS,
    "slope": (*range(16, 22), 5),
    "bridge": (23, 22, 24, *range(25, 34)),
    "final ledge": (7, 6, 8),
}
TARGETS = {
    "first bouncer": (-.57, -2.51),
    "first pillar": (-.41, .41),
    "catch eastbound": (2, .42),
    "ride east": (14.8, .42),
    "release east": (14.8, .42),
    "east platform": (14.8, 15),
    "catch westbound": (12.27, 15),
    "ride west": (-.4, 15),
    "release west": (-.4, 15),
    "second bouncer": (-.56, 20.27),
    "third bouncer": (-.56, 25.41),
    "roof": (-.4, 30.71),
    "slope": (14.9, 30.76),
    "bridge": (15, -9.04),
    "final ledge": (4.44, -9.04),
}

control = Trap().control
