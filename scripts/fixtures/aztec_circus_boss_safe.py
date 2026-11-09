"""Finish the stock Aztec Circus boss layout without losing a life.

Use aztec_circus_boss.py's feedback settings and trace KG0 and KG1.
"""

import csv
import math

from fixtures.aztec_circus_boss import AztecCircusBoss, verify as verify_finish


class AztecCircusBossSafe(AztecCircusBoss):
    def press_hammer(self, index, *, wait=True):
        front = 27.24 if index == 0 else 45.0
        back = 25.57 if index == 0 else 46.74
        if wait:
            deadline = self.t + 16
            next_jump = jump_end = 0
            while self.t < deadline:
                x, y, z, _ = self.xyzh()
                king_x, _, king_z = self.entity_xyz("KINGG")
                if (-42 < king_x < -34.9 and abs(king_z - 36.12) < 1.9 and
                        abs(x + 38.45) < .35 and abs(z - back) < .3 and y < 106.55):
                    break
                distances = [
                    math.hypot(float(row["x"]) - x, float(row["z"]) - z)
                    for name in ("KG0", "KG1") for row in self.frame.entities.get(name, ())
                    if row["active"] == "1" and row["x"]
                ]
                if distances and min(distances) < 1.88 and self.t >= next_jump and y < 106.55:
                    jump_end = self.t + .22
                    next_jump = self.t + .78
                yield self.steering(-38.45, back, jump=self.t < jump_end, maximum=3.55)
            else:
                raise ValueError("did not reach the original hammer timing window")

        health = self.king_health()
        yield from self.drive(-38.45, front, 1.15, jump=True)
        yield from self.hold(.48)
        self.checkpoint(f"hammer {index}: King George health {self.king_health():g}")
        if self.king_health() != health - 3:
            raise ValueError("the original hammer did not hit King George")
        yield from self.drive(-38.45, back, .72, jump=True)


def verify(output):
    verify_finish(output)
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["level"] == "flingyx" and row["room"] == "ENDIT" and
                   row["exit_flag"] == "1" and row["state"] == "4" and row["lives"] == "3"
                   for row in csv.DictReader(file)):
            raise ValueError("did not finish the original boss layout with all three lives")


control = AztecCircusBossSafe().control
