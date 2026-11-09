"""Complete the original Spikes 'n' Skulls route with keyboard input."""

import csv

from fixtures.spikes_boss import SpikesBoss
from fixtures.spikes_escape import SpikesEscape, verify_escape_trace


class SpikesComplete(SpikesEscape):
    enter_arena = SpikesBoss.enter_arena
    fight_skulls = SpikesBoss.fight_skulls

    def after_boppers(self):
        yield from super().after_boppers()
        yield from self.ride_conveyor()
        yield from self.finish_skulls()

    def plates(self):
        return {
            e["object"]: (float(e["x"]), float(e["y"]))
            for e in self.frame.entities.get("", ())
            if e["home_room"] == "CONVOY" and e["active"] == "1" and e["x"] and e["y"] and e["z"]
            and 114.1 < float(e["x"]) < 134.65 and 32.7 < float(e["y"]) < 41.5
            and abs(float(e["z"]) - 76.5481262) < .015
        }

    def ride_conveyor(self):
        yield from self.aim(1.5707963)
        yield from self.steer((112.76, 76.548), .62)
        self.phase = "wait for the closest original conveyor plate"
        prior = self.plates()
        limit = self.t + 12
        while self.t < limit:
            current = self.plates()
            selected = next((obj for obj, (x, y) in current.items()
                             if 114.55 < x < 115.14 and 35.70 < y < 36.49
                             and x < prior.get(obj, (0, 0))[0]), None)
            if selected is not None:
                break
            prior = current
            yield ()
        else:
            raise ValueError("no approaching CONVOY plate")
        target = lambda: (self.plates()[selected][0], 76.548)
        self.checkpoint(f"jumping toward the descending conveyor plate {self.plates()[selected]}")
        yield from self.steer(target, 1.63, jump=True, maximum=4.3)
        self.checkpoint("landed on the original conveyor plate")
        self.phase = "ride the conveyor plate uphill"
        end = self.t + 14
        while self.t < end:
            x, y = self.plates()[selected]
            if self.f("player_x") > 132.4 and self.f("player_y") > 36.0:
                break
            if self.f("player_y") < y - .75 or abs(self.f("player_x") - x) > 1.55:
                raise ValueError(f"lost the original conveyor plate at {(x,y)}")
            yield from self.steer(target, .026, maximum=4.0)
        else:
            raise ValueError("plate did not reach the original east shelf")
        self.checkpoint("rode the plate above the last CONVOY rail")
        self.phase = "jump to the original SwitchD shaft"
        yield from self.steer((135.66, 76.56), 2.48, jump=True)
        yield from self.wait_for(lambda: self.room == "SWITCHD", 8)
        self.checkpoint("dropped into original SwitchD", ("SWITCHD",))

    def finish_skulls(self):
        yield from self.steer((145.43,76.56),3.8)
        self.checkpoint("crossed the original skull boss checkpoint",("SWITCHD",))
        yield from self.enter_arena()
        yield from self.fight_skulls()
        self.phase = "wait on the west side for the counted skull deaths"
        yield from self.steer((150.12,75.15),3.7)
        yield from self.wait_for(lambda: self.height("SKDEND") > -14.65, 12)
        self.checkpoint("all three original skull deaths raised the exit")
        yield from self.steer((157.10,74.95),2.53)
        yield from self.steer((160.76,76.555),2.20)
        yield from self.steer((163.15,76.55),2.35,jump=True)
        yield from self.steer((167.24,76.554),2.05)
        yield from self.wait_for(lambda: self.room == "T2DOWN" and self.f("player_y") < -33, 7)
        self.checkpoint("falling into original normal skull finish",("T2DOWN",))


control = SpikesComplete().control


def verify_boss_trace(output):
    finish = None
    path = ("CONVOY", "SWITCHD", "SKBROOM", "T2DOWN")
    current = 0
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["level"] != "t2" or row["replay"] != "0":
                continue
            if current < len(path) and row["room"] == path[current]:
                current += 1
            if current == len(path) and row["room"] == "T2DOWN":
                if row["state"] == "4" and row["exit_flag"] == "1" and int(row["lives"]) > 0:
                    finish = int(row["tick"])
                    break
    if finish is None:
        raise ValueError("the original normal Spikes 'n' Skulls exit did not fire")
    skulls = {key: set() for key in ("SKB0", "SKB1", "SKB2")}
    door = []
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > finish:
                break
            if row["home_room"] != "SKBROOM":
                continue
            if row["id"] in skulls and row["health"]:
                skulls[row["id"]].add(float(row["health"]))
            if row["id"] == "SKDEND" and row["y"]:
                door.append(float(row["y"]))
    if not door or max(door) - min(door) < 1.65:
        raise ValueError("the original normal skull exit door did not rise")
    if any(not hp or max(hp) < 5 or min(hp) > 0 for hp in skulls.values()):
        raise ValueError("missing one of the original skull defeats")
    return finish


def verify(output):
    verify_escape_trace(output, verify_boss_trace(output))
