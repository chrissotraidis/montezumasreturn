"""Use original keyboard inputs to earn the first Cat Caves key.

Run the private feedback driver with --guest-args="-wrec.wpr rec" and
--clock-step 8. This stock stage start reaches RPPUSHZ and opens its
blade door, then returns through it. It does not select a campaign
profile or finish the level.
"""
import csv
import json
import math

from fixtures.temple_waterway import Temple


class CatCaves(Temple):
    def __init__(self):
        super().__init__()
        self.opening = None
        self.start_lives = None

    def point(self, x, z, jump=False, tol=.25, seconds=4):
        yield from self.go(x, z, seconds, tol, jump, settle=.15)
        self.checkpoint(f"aimed for {(x, z)}")

    def enemy(self, name):
        return next((e for key, items in self.frame.entities.items() if key.upper() == name
                     for e in items if e["active"] == "1" and e["health"]), None)

    def fight_limits(self, name):
        return 1.1, .57, 1.47

    def fight(self, name, points, seconds=32):
        yield from CatCaves.fight_until(self, name, lambda: self.f("score") >= points, seconds)

    def fight_until(self, name, defeated, seconds):
        end = self.t + seconds
        approach,retreat,strike=self.fight_limits(name)
        attack_start = -5
        while not defeated() and self.t < end:
            e = self.enemy(name)
            if e is None:
                yield ()
                continue
            x, _, z, h = self.xyzh()
            dx, dz = float(e["x"]) - x, float(e["z"]) - z
            d = math.hypot(dx, dz)
            a = math.remainder(math.atan2(dx, -dz) - h, math.tau)
            keys = []
            if abs(a) > .11:
                keys.append("right" if a > 0 else "left")
            if d > approach and abs(a) < .52:
                keys.append("up")
            elif d < retreat and abs(a) < .65:
                keys.append("down")
            if d < strike and abs(a) < .4 and self.t - attack_start > .25:
                attack_start = self.t
            if self.t - attack_start < .092:
                keys.append("shift")
            yield keys
        self.checkpoint(f"fought {name}")
        if not defeated():
            raise ValueError(f"failed to beat {name}")

    def hop(self, x, z, floor, label):
        px, _, pz, _ = self.xyzh()
        yield from self.aim(math.atan2(x - px, pz - z))
        yield from self.point(x, z, True, tol=.34, seconds=1.25)
        yield from self.hold(.25)
        self.checkpoint(label)
        if self.f("player_y") < floor:
            raise ValueError(f"did not land on {label}")

    def play(self):
        start_score = int(self.row["score"])
        self.phase = "waiting for Cat Caves fall"
        yield from self.wait_for(lambda: self.room == "DWAYZ" and self.f("player_y") < 39.44, 12)
        yield from self.hold(.22)
        self.checkpoint("landed in DWAYZ")
        yield from self.point(150.1, 305.17)
        yield from self.point(147.28, 305.18)
        self.checkpoint("west hall",("LEDHALLZ",))
        yield from self.aim(-2.52)
        yield from self.point(146.05, 305.86)
        yield from self.point(142.35, 308.75, True)
        yield from self.point(139.1, 309.36)
        yield from self.aim(-.65)
        yield from self.point(134.9, 307.08, True)
        yield from self.point(134.86, 303.4)
        self.checkpoint("Tony hall",("LTHALLZ",))
        yield from self.point(135.05, 300.14)
        yield from self.fight("LTTONY", start_score + 4000)
        yield from self.point(134.8, 298.96)
        yield from self.point(130.75, 298.96)
        self.checkpoint("cleared the first cat",("BLOWHALZ",))
        yield from self.aim(-1.55)
        yield from self.point(127.65, 298.28)
        yield from self.aim(-.66)
        self.phase = "ride BLHL2 toward BLHL1"
        yield from self.wait_for(lambda: self.t >= 27.32, 3)
        # Match the original platforms where the two travel paths overlap.
        self.checkpoint("before transfer")
        yield from self.point(125.55, 291.88, True,tol=.28, seconds=.76)
        yield from self.hold(.20)
        self.checkpoint("after transfer")
        if not 40.9 < self.f("player_y") < 41.5:
            raise ValueError("did not land on BLHL1")
        yield from self.hold(.55)
        yield from self.aim(-.90)
        self.phase = "ride BLHL1 west"
        yield from self.wait_for(lambda: self.f("player_x") < 112.6, 8)
        self.checkpoint("approaching west shelf")
        yield from self.point(108.1, 288.7, True,tol=.25, seconds=1.12)
        yield from self.point(108.0, 284.6)
        self.checkpoint("weapon hall",("WTPNHALZ",))
        yield from self.point(107.45, 280.7)
        yield from self.point(107.52, 278.1)
        yield from self.point(101.2, 278.0)
        yield from self.point(99.13, 275.4)
        self.checkpoint("stalactite hall",("STALFALZ",))
        yield from self.point(98.55, 271.7)
        yield from self.point(98.05, 265.2)
        yield from self.point(96.44, 261.4)
        yield from self.point(94.12, 254.16)
        yield from self.point(91.65, 252.51, seconds=3)
        self.checkpoint("first stalactite trigger")
        yield from self.point(92.15, 248.2, seconds=3)
        yield from self.point(87.62, 249.77, seconds=3)
        yield from self.point(84.93, 246.92, seconds=3)
        yield from self.point(81.86, 248.15, seconds=3)
        self.checkpoint("stalactites triggered")
        # Circle back along the floor and use the five fallen steps.
        yield from self.point(82.1, 255.5)
        yield from self.point(91.78, 255.3)
        yield from self.hop(91.8, 252.35, 33.35, "stalactite 1")
        yield from self.point(91.8, 251.58, tol=.27)
        yield from self.hop(91.85, 247.92, 34.13, "stalactite 2")
        yield from self.point(90.98, 248.11, tol=.25)
        yield from self.hop(87.82, 249.68, 34.92, "stalactite 3")
        yield from self.hop(85.01, 247.05, 35.53, "stalactite 4")
        yield from self.hop(81.91, 248.20, 36.04, "stalactite 5")
        yield from self.hop(77.89, 248.0, 36.34, "exit ledge")
        yield from self.point(72.0, 245.35)
        yield from self.point(68.4, 245.33)
        self.checkpoint("reached second Tony",("CCBHALLZ",))
        yield from self.point(65.0, 248.8)
        yield from self.point(60.65, 250.0)
        yield from self.point(60.3, 253.2)
        self.checkpoint("left Tony by the side route",("CURVCAVZ",))
        yield from self.cross_curved_cave()
        yield from self.point(62.54, 267.2)
        self.checkpoint("bouncer corridor",("CKWHALLZ",))
        yield from self.point(59.22, 270.63, seconds=2.4)
        yield from self.point(62.53, 268.11, seconds=2.4)
        yield from self.point(63.05, 270.71, seconds=3)
        self.phase = "bounce to RPPUSHZ"
        yield from self.wait_for(lambda: self.room == "RPPUSHZ", 2)
        self.checkpoint("entered first keyholder chamber")
        yield from self.point(62.57, 274.55)
        defeat_score = int(self.row["score"]) + 2500
        key_score = defeat_score + 100
        yield from self.fight("RPKING", defeat_score, seconds=50)
        yield from self.hold(1.4)
        self.checkpoint("first keyholder defeated")
        self.phase = "approaching the original KEY drop"
        deadline = self.t + 9
        while self.t < deadline and int(self.row["score"]) < key_score:
            key = next((e for e in self.frame.entities.get("KEY", ()) if
                        e["home_room"] == "RPPUSHZ" and e.get("enabled",e["active"]) == "1" and e["x"]), None)
            if not key:
                yield ()
                continue
            x, _, z, h = self.xyzh()
            dx, dz = float(key["x"]) - x, float(key["z"]) - z
            f = dx * math.sin(h) - dz * math.cos(h)
            r = dx * math.cos(h) + dz * math.sin(h)
            keys = []
            if abs(f) > .10:
                keys.append("up" if f > 0 else "down")
            if abs(r) > .10:
                keys.append("x" if r > 0 else "z")
            yield keys
        self.checkpoint("collected the first KEY")
        if int(self.row["score"]) != key_score:
            raise ValueError("original KEY pickup did not award 100")
        yield from self.hold(2.1)
        self.checkpoint("RPPUSHZ blades reopened")
        trigger = next((e for e in self.frame.entities.get("CRUNCH", ())
                        if e["home_room"] == "RPPUSHZ"), None)
        if trigger is None or trigger["active"] != "0":
            raise ValueError("key did not disable the chamber's blade trigger")
        yield from self.point(60.8, 273.3, seconds=3)
        yield from self.point(61.7, 272.0, seconds=2)
        yield from self.point(61.78, 270.69, seconds=2)
        self.phase = "leave through the opened blades"
        yield from self.wait_for(lambda: self.room == "CKWHALLZ", 3)
        self.checkpoint("walked out past the opened blades")

    def cross_curved_cave(self):
        yield from self.point(57.55, 254.30, tol=.23)
        yield from self.point(55.60, 256.15, tol=.21)
        yield from self.point(54.65, 258.45, tol=.23)
        yield from self.point(54.92, 261.32, tol=.24)
        yield from self.point(56.42, 262.83, tol=.22)
        yield from self.point(59.4, 263.58, tol=.22)
        yield from self.point(62.2, 264.57, tol=.22)

    def control(self, frame):
        if not frame.campaign:
            return ()
        self.frame = frame
        if self.row["replay"] != "0" or self.row["level"].lower() != "rec":
            raise ValueError("expected ordinary Cat Caves gameplay")
        if self.start_lives is None:
            self.start_lives = int(self.row["lives"])
        if int(self.row["lives"]) < self.start_lives:
            self.checkpoint("lost life")
            raise ValueError("lost life")
        return next(self.plan, None)


control = CatCaves().control


def verify(output, *, end_room="CKWHALLZ", end_score="6600", end_lives="3"):
    """Require the same original drop to be collected and both blades to move."""
    end = json.loads((output / "report.json").read_text())
    if (end["level"].lower() != "rec" or end["room"] != end_room
            or end["replay"] != "0" or end["lives"] != end_lives or end["score"] != end_score):
        raise ValueError("Cat Caves did not reach the expected room, score, and lives")
    end_tick = int(end["tick"])
    with (output / "campaign.csv").open(newline="") as file:
        pickup = next((int(r["tick"]) for r in csv.DictReader(file)
                       if r["room"] == "RPPUSHZ" and r["score"] == "6600"), None)
    if pickup is None or pickup >= end_tick:
        raise ValueError("the original key award was not observed before stopping")
    key_before, key_after = set(), set()
    closed, opened = {}, {}
    trigger_closed = trigger_opened = False
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["home_room"] != "RPPUSHZ" or row["room"] != "RPPUSHZ":
                continue
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if row["id"] == "KEY":
                if tick < pickup and row["active"] == "1":
                    key_before.add(row["object"])
                if tick >= pickup and row["active"] == "0":
                    key_after.add(row["object"])
            elif row["id"] == "CRUNCH":
                trigger_closed |= tick < pickup and row["active"] == "1"
                trigger_opened |= tick >= pickup and row["active"] == "0"
            elif row["id"] == "BLADES":
                (closed if tick < pickup else opened)[row["object"]] = float(row["z"])
    moved = [address for address in closed.keys() & opened.keys()
             if abs(closed[address] - opened[address]) > 1.5]
    if not (key_before & key_after and trigger_closed and trigger_opened and len(moved) == 2):
        raise ValueError("missing original key pickup or opening blade evidence")
