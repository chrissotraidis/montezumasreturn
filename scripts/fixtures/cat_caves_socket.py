"""Extend the first-key route back to the original Cat Caves socket.

Set MONTE_ENTITY_ANONYMOUS_ROOM=BLOWHALZ to read the wind platform positions.
This run installs one of the three keys; it does not complete the level.
"""
import csv
import json

from fixtures.cat_caves import CatCaves, verify as verify_key


class CatCavesSocket(CatCaves):
    def platform_axis(self, height, axis):
        for row in self.frame.entities.get("", ()):
            if (row["home_room"] == "BLOWHALZ" and row["y"]
                    and abs(float(row["y"]) - height) < .02):
                return float(row[axis])
        raise ValueError("wind platform missing from read-only BLOWHALZ telemetry")

    def play(self):
        yield from super().play()
        yield from self.point(62.55, 267.25)
        for x, z in ((62.2, 264.57), (59.4, 263.58), (56.42, 262.83), (54.92, 261.32),
                    (54.65, 258.45), (55.60, 256.15), (57.55, 254.30), (60.30, 253.2),
                    (60.35, 249.9)):
            yield from self.point(x, z, tol=.22)
        self.checkpoint("return to Tony", ("CCBHALLZ",))
        yield from self.point(64.8, 247.9)
        yield from self.point(68.6, 245.35)
        yield from self.point(72.0, 245.35)
        self.checkpoint("return to stalactite shelf", ("STALFALZ",))
        yield from self.point(77.2, 248.0)
        yield from self.point(82.1, 255.5)
        yield from self.point(91.78, 255.3)
        yield from self.point(96.44, 261.4)
        yield from self.hop(98.5, 261.42, 32.90, "return ramp foot")
        yield from self.point(98.05, 265.2)
        yield from self.point(98.55, 271.7)
        yield from self.point(99.1, 278.0)
        self.checkpoint("return to weapon hall", ("WTPNHALZ",))
        yield from self.point(104.4, 278.0)
        yield from self.point(107.5, 278.1)
        yield from self.point(107.45, 284.6)
        yield from self.point(107.6, 287.25)
        self.checkpoint("return to wind platforms", ("BLOWHALZ",))
        yield from self.aim(2.44)
        self.phase = "wait for BLHL1 at west shelf"
        yield from self.wait_for(lambda: self.platform_axis(40.208, "x") < 111.9, 14)
        yield from self.point(111.1, 290.1, True, tol=.30, seconds=1.25)
        yield from self.hold(.24)
        self.checkpoint("boarded west platform on return")
        if not 40.90 < self.f("player_y") < 41.50:
            raise ValueError("missed returning west platform")
        yield from self.aim(1.20)
        self.phase = "ride BLHL1 back toward BLHL2"
        yield from self.wait_for(
            lambda: (self.platform_axis(40.208, "x") > 125.0
                     and self.platform_axis(39.239, "z") < 293.0),
            13,
        )
        yield from self.point(127.2, 294.05, tol=.27, seconds=1.0)
        yield from self.hold(.25)
        self.checkpoint("overlapping wind platforms")
        yield from self.hold(.72)
        yield from self.point(129.35, 294.10, tol=.26, seconds=1.45)
        self.phase = "drop from west platform onto east platform"
        yield from self.wait_for(lambda: 39.9 < self.f("player_y") < 40.5, 2.5)
        self.checkpoint("returned to first platform")
        yield from self.aim(1.55)
        self.phase = "ride BLHL2 to east platform"
        yield from self.wait_for(lambda: self.f("player_z") > 297.75, 13)
        yield from self.point(130.37, 298.92, True, tol=.27, seconds=1.2)
        yield from self.point(133.8, 298.95)
        self.checkpoint("returned to Tony hall", ("LTHALLZ",))
        yield from self.point(135.0, 300.45)
        yield from self.point(134.98, 305.6)
        self.checkpoint("return to west hall", ("LEDHALLZ",))
        yield from self.point(134.9, 307.05)
        yield from self.point(139.1, 309.36, True)
        yield from self.point(142.35, 308.75)
        yield from self.point(146.05, 305.86, True)
        yield from self.point(149.3, 305.2)
        self.checkpoint("returned to DWAYZ with key", ("DWAYZ",))
        yield from self.point(153.32, 307.5)
        yield from self.point(153.40, 310.45)
        yield from self.point(153.39, 312.20, tol=.18)
        yield from self.hold(1.2)
        if not any(e["active"] == "1" for e in self.frame.entities.get("KEY0", ())):
            raise ValueError("DWAYZ did not show the installed key")
        if not any(e["active"] == "0" for e in self.frame.entities.get("DOOR0", ())):
            raise ValueError("DWAYZ did not disable the matching lock")
        self.checkpoint("installed KEY in ZONE0")


control = CatCavesSocket().control


def verify(output):
    """Verify the installed key and its matching lock in the original trace."""
    verify_key(output, end_room="DWAYZ")
    end = json.loads((output / "report.json").read_text())
    end_tick = int(end["tick"])
    states = {}
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if row["room"] != "DWAYZ" or row["home_room"] != "DWAYZ":
                continue
            if row["id"] not in {"KEY0", "ZONE0", "DOOR0", "DOOR1", "DOOR2"}:
                continue
            transitions = states.setdefault(row["id"], [])
            if not transitions or transitions[-1][1:] != (row["object"], row["active"]):
                transitions.append((tick, row["object"], row["active"]))
    for name, before, after in (("KEY0", "0", "1"), ("ZONE0", "1", "0"),
                                ("DOOR0", "1", "0")):
        history = states.get(name, ())
        if (len(history) < 2 or history[-2][1] != history[-1][1]
                or (history[-2][2], history[-1][2]) != (before, after)):
            raise ValueError(f"missing original DWAYZ socket transition for {name}")
    if any(not states.get(name) or states[name][-1][2] != "1" for name in ("DOOR1", "DOOR2")):
        raise ValueError("expected two other DWAYZ locks to remain active")
