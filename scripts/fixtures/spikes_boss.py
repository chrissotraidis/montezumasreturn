"""Defeat the three skulls and take the original T2X diagnostic exit."""

import csv
import math

from fixtures.temple_boss import TempleBoss
from fixtures.steering import steer_world


class SpikesBoss(TempleBoss):
    steer = steer_world
    skull_approach = 1.04
    skull_retreat = .57
    skull_strike = 1.48

    def enter_arena(self):
        self.phase = "approach original skull arena"
        yield from self.steer((148.91, 76.55), 4.5)
        self.checkpoint("dropped into skull arena", ("SKBROOMX", "SKBROOM"))
        yield from self.steer((154.84, 76.56), 2.65)
        self.checkpoint("woke the original skulls")

    def fight_skulls(self):
        death = set()
        saw = set()
        lives = int(self.row["lives"])
        last_punch = -4.0
        started = self.t
        while self.t < started + 115:
            if int(self.row["lives"]) < lives:
                self.checkpoint("original skull arena respawn")
                lives = int(self.row["lives"])
                yield from self.enter_arena()
            x, _, z, h = self.xyzh()
            choices = []
            for name in ("SKB0", "SKB1", "SKB2"):
                e = next((e for e in self.frame.entities.get(name, ()) if e["active"] == "1" and e["health"]), None)
                if e and float(e["health"]) > 0:
                    saw.add(name)
                    dx, dz = float(e["x"]) - x, float(e["z"]) - z
                    choices.append((math.hypot(dx, dz), dx, dz))
                elif name in saw and name not in death:
                    death.add(name)
                    self.checkpoint(f"defeated {name}")
            if death == {"SKB0", "SKB1", "SKB2"}:
                return
            if not choices:
                yield ()
                continue
            d, dx, dz = min(choices)
            a = math.remainder(math.atan2(dx, -dz) - h, math.tau)
            keys = []
            if abs(a) > .11:
                keys.append("right" if a > 0 else "left")
            if d > self.skull_approach and abs(a) < .52:
                keys.append("up")
            elif d < self.skull_retreat and abs(a) < .65:
                keys.append("down")
            if d < self.skull_strike and abs(a) < .43 and self.t - last_punch > .25:
                last_punch = self.t
            if self.t - last_punch < .092:
                keys.append("shift")
            yield keys
        raise ValueError("original skull fight did not finish")

    def play(self):
        yield from self.hold(.85)
        self.checkpoint("stock alternate skull arena start", ("SWITCHDX",))
        yield from self.enter_arena()
        yield from self.fight_skulls()
        self.phase = "wait for the skull death counter to open the door"
        yield from self.hold(13)
        yield from self.steer((160.76, 76.555), 4.0)
        yield from self.steer((163.15, 76.55), 2.35, jump=True)
        yield from self.steer((167.24, 76.554), 2.05)
        yield from self.wait_for(lambda: self.room in ("T2DOWNX", "T2DOWN") and self.f("player_y") < -33, 7)
        self.checkpoint("falling into original skull finish")


control = SpikesBoss().control

    

def verify(output):
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["level"] == "t2x" and row["room"] == "T2DOWNX"
                   and row["campaign_enabled"] == "0" and row["replay"] == "0"
                   and row["state"] == "4" and row["exit_flag"] == "1"
                   and int(row["lives"]) > 0 for row in csv.DictReader(file)):
            raise ValueError("the original alternate skull finish did not fire")
    door = []
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["home_room"] == "SKBROOMX" and row["id"] == "SKDEND" and row["y"]:
                door.append(float(row["y"]))
    if not door or max(door) - min(door) < 1.65:
        raise ValueError("the three original skull deaths did not raise the exit door")
