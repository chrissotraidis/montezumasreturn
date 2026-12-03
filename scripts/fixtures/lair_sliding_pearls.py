"""Collect the six alternating pearls while crossing the FLATSLIT platforms."""
from fixtures.lair_shaft_pearls import ENTITY_FRAMES, ENTITY_NAMES, LairShaftPearls


class LairSlidingPearls(LairShaftPearls):
    def cross_sliding_platforms(self):
        for keys in super().cross_sliding_platforms():
            x = self.f("player_x")
            if self.room == "FLATSLIT" and 16.5 < x < 51.18 and "down" in keys:
                # Max faces east and travels backwards across the six decks.
                # Start strafing toward the next pearl before each landing.
                index = min(5, max(0, int((48.5 - x) / 5.1)))
                target_z = -14.28 if index % 2 else -17.28
                vz = float(self.frame.entities["PLAYER"][0]["vz"])
                correction = 6 * (target_z - self.f("player_z")) - vz
                if abs(correction) > .22:
                    keys = [*keys, "x" if correction > 0 else "z"]
            yield keys


control = LairSlidingPearls().control
