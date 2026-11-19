"""Carry the original SKEY across the return route and unlock the maze."""

import csv
import json
import math

from fixtures.spikes_key import SpikesKey, verify_key_trace


class SpikesReturn(SpikesKey):
    def play(self):
        yield from super().play()
        yield from self.return_from_endor()
        yield from self.return_over_boppers()
        yield from self.return_to_beach()
        yield from self.maze_branch()

    def return_through_hammers(self):
        yield from self.steer((92.84, 34.20), 2.0)
        yield from self.steer((94.58, 34.23), .85)
        self.checkpoint("returned to HOEAST", ("HOEAST",))
        yield from self.steer((95.38, 33.73), .61)
        yield from self.steer((96.13, 32.05), .88)
        yield from self.steer((96.13, 30.00), .85)
        yield from self.hold(.15, "ctrl")
        yield from self.steer((96.13, 27.13), 1.19, jump=True)
        self.checkpoint("passed the crusher on the way back")
        yield from self.steer((96.12, 24.33), 1.05)
        yield from self.steer((95.38, 22.70), .83)
        yield from self.steer((92.80, 21.89), 1.04)
        self.checkpoint("approached the east hammer", ("MCEAST",))
        self.phase = "return through the east hammer"
        yield from self.wait_hammer_south(91.16983)
        yield from self.steer((89.51, 21.89), 1.19)
        self.checkpoint("returned through the east hammer")
        self.phase = "return through the west hammer"
        yield from self.wait_hammer_south(87.93148)
        yield from self.steer((85.64, 21.89), 1.44)
        self.checkpoint("returned through the west hammer")

    def return_from_endor(self):
        yield from self.return_through_hammers()
        yield from self.leave_mceast_west()

    def leave_mceast_west(self):
        yield from self.steer((84.87, 21.92), .47)
        yield from self.hold(.13, "ctrl")
        yield from self.steer((84.87, 20.62), .82, jump=True)
        self.checkpoint("jumped the LILINK return lip")
        yield from self.steer((84.87, 17.36), 1.36)
        self.checkpoint("returned to LILINK", ("LILINK",))
        yield from self.steer((85.02, 12.2), 1.73)
        yield from self.steer((84.77, 8.58), 1.35)
        yield from self.steer((84.35, 7.35), .73)
        yield from self.steer((82.62, 7.28), .82)
        self.checkpoint("returned to the east BOPPER shelf", ("BOPPER",))

    def return_over_boppers(self):
        yield from self.aim(-math.pi / 2)
        for index, x in enumerate((79.32, 74.56, 69.93, 65.17), start=1):
            self.phase = f"reverse BOPPER bounce {index}"
            deadline = self.t + 3
            start = self.t
            while self.t < deadline:
                p = self.frame.entities["PLAYER"][0]
                if abs(float(p["x"]) - x) < 1.0 and float(p["vy"]) > 7.8:
                    break
                if float(p["y"]) < 11.65:
                    raise ValueError(f"fell between the reverse BOPPER platforms at {index}")
                yield from self.steer((x, 7.275), .026,
                                      jump=index == 1 and self.t < start + .7, maximum=4.25)
            else:
                raise ValueError(f"missed reverse BOPPER bounce {index}")
            self.checkpoint(f"hit original reverse BOPPER pad {index}")
        yield from self.steer((62.11, 7.27), 2.06)
        self.checkpoint("landed on the west BOPPER shelf")
        if self.f("player_y") < 13.4:
            raise ValueError("missed the west BOPPER shelf")

    def return_to_beach(self):
        yield from self.steer((62.09, 5.76), .93)
        self.checkpoint("returned to BALL", ("BALL",))
        yield from self.steer((62.07, -2.83), 3.36)
        yield from self.steer((61.58, -3.75), .75)
        yield from self.steer((57.36, -3.75), 1.7)
        self.checkpoint("returned to original BEACH shelf", ("BEACH",))


    def maze_branch(self):
        yield from self.steer((57.25, -3.75), .42)
        self.phase = "wait for the BEACH platform to return to the south shelf"
        last = self.platform_z()
        end = self.t + 14
        while self.t < end:
            z = self.platform_z()
            if z > -4.20 and z > last:
                break
            last = z
            yield ()
        else:
            raise ValueError("missed the south end of the BEACH platform")
        yield from self.steer(lambda: (54.887, self.platform_z()), 1.22, jump=True, maximum=4.1)
        yield from self.steer(lambda: (54.887, self.platform_z()), .35)
        self.checkpoint("boarded BEACH platform from the BALL side")
        if not 14.30 < self.f("player_y") < 14.56 or abs(self.f("player_x") - 54.887) > 1:
            raise ValueError("missed the return to the original BEACH platform")
        self.phase = "ride BEACH platform north to the maze"
        yield from self.wait_for(lambda: self.platform_z() < -11.23, 12)
        yield from self.steer((57.48, -11.72), 1.17, jump=True)
        yield from self.hold(.17)
        self.checkpoint("landed on the north BEACH shelf")
        if self.f("player_y") < 13.89:
            raise ValueError("missed the north BEACH shelf")
        yield from self.steer((59.56, -11.79), .98)
        yield from self.steer((59.73, -13.23), .76)
        yield from self.steer((59.73, -17.53), 1.58)
        self.checkpoint("entered MZENTER with the original SKEY", ("MZENTER",))
        self.phase = "open the actual skull maze lock"
        yield from self.wait_for(self.maze_unlocked, 4)
        self.checkpoint("installed SKEY in the original maze lock")

    def maze_unlocked(self):
        return self.active("SKINKEY")


control = SpikesReturn().control


def verify_return_trace(output, end_tick):
    verify_key_trace(output, end_tick)
    seen = False
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["room"] == "MZENTER" and row["id"] == "SKINKEY" and row["active"] == "1":
                seen = True
                break
    if not seen:
        raise ValueError("the original MZENTER lock did not receive SKEY")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "MZENTER" or end["replay"] != "0"
            or end["score"] != "2500" or end["lives"] != "3"):
        raise ValueError("did not reach the original maze lock with all three lives")
    verify_return_trace(output, int(end["tick"]))
