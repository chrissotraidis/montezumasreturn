"""Original Mac probe: which way do punches and pushes move the statue head?

Replays the private keys.csv of an earlier native statue-head run
(MONTE_STATUE_KEYS, e.g. build/native/cat-statue-push-01/keys.csv) until the
head rests on the north walkway with Max beside it. Then Max stands west of
the head, faces south-east and punches four times, then walks into it from
the west for three seconds. STATHEAD is logged after each action.
Run with --guest-args="-wrec.wpr rec" --clock-step 8 and an empty menu.
"""

import csv
import os
from pathlib import Path

from fixtures.cat_caves_native_statue_head import CatCavesNativeStatueHead
from verify_native_feedback import KEYS


class CatCavesNativeStatuePunch(CatCavesNativeStatueHead):
    def __init__(self):
        super().__init__()
        with Path(os.environ["MONTE_STATUE_KEYS"]).open() as source:
            self.changes = {int(row["sequence"]): tuple(filter(None, row["held_for_next_tick"].split(":")))
                            for row in csv.DictReader(source)}
        self.held = ()
        self.branched = False
        self.dropped_at = None

    def control(self, frame):
        if frame.campaign is None:
            return ()
        self.frame = frame
        if not self.branched:
            row = next(iter(frame.entities.get("STATHEAD", ())), None)
            if row and float(row["y"]) < 41.5 and self.dropped_at is None:
                self.dropped_at = self.t
            if self.dropped_at is not None and self.t - self.dropped_at > 1.5 and self.f("player_z") > 282.6:
                self.branched = True
                self.plan = self.branch()
            else:
                self.held = self.changes.get(frame.sequence, self.held)
                if any(key not in KEYS for key in self.held):
                    raise ValueError("statue recording ended before the head dropped")
                return self.held
        return next(self.plan, None)

    def branch(self):
        yield from self.hold(.5)
        self.describe("branched from the recording")
        hx, _, hz = self.head()
        yield from self.point(hx - .95, 285.3, tol=.12, seconds=5)
        yield from self.aim(.785)
        self.describe("west of the head facing south-east")
        for k in range(4):
            yield from self.hold(.1, "shift")
            yield from self.hold(.6)
            self.describe(f"after punch {k + 1}")
        hx, _, hz = self.head()
        yield from self.point(hx - 1.0, min(hz, 285.35), tol=.12, seconds=5)
        yield from self.aim(1.5708)
        self.describe("west of the head facing east")
        for k in range(12):
            yield from self.hold(.25, "up")
            self.describe(f"pushing east +{(k + 1) * .25:.2f}s")

    def head(self):
        e = next(iter(self.frame.entities.get("STATHEAD", ())))
        return float(e["x"]), float(e["y"]), float(e["z"])

    def point(self, x, z, *args, **kwargs):
        if (x, z) == (107.45, 280.7) and not self.done:
            yield from super(CatCavesNativeStatueHead, self).point(107.45, 280.7)
            yield from super(CatCavesNativeStatueHead, self).point(107.5, 278.1)
            yield from self.approach_pedestals()
            self.describe("on the third pedestal")
            yield from self.air_point(126.6, 283.6, duration=1.3, jump_hold=.6)
            yield from self.hold(2.5)
            hx, _, hz = self.head()
            self.describe("head on the walkway")
            yield from super(CatCavesNativeStatueHead, self).point(hx - .95, 285.3, tol=.12, seconds=5)
            yield from self.aim(.785)
            self.describe("west of the head facing south-east")
            for k in range(4):
                yield from self.hold(.1, "shift")
                yield from self.hold(.6)
                self.describe(f"after punch {k + 1}")
            hx, _, hz = self.head()
            yield from super(CatCavesNativeStatueHead, self).point(hx - 1.0, min(hz, 285.35), tol=.12, seconds=5)
            yield from self.aim(1.5708)
            self.describe("west of the head facing east")
            for k in range(12):
                yield from self.hold(.25, "up")
                self.describe(f"pushing east +{(k + 1) * .25:.2f}s")
            self.done = True
            return
        yield from super(CatCavesNativeStatueHead, self).point(x, z, *args, **kwargs)


control = CatCavesNativeStatuePunch().control
