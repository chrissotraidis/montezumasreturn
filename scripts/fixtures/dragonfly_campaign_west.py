"""Reach the west key and defeat the original pit guards in the campaign."""

from fixtures.dragonfly_campaign import DragonflyCampaign
from fixtures.dragonfly_west_key import DragonflyWestKey
from fixtures.guard_fight import punch_guard


class DragonflyCampaignWest(DragonflyCampaign, DragonflyWestKey):
    can_respawn = False

    def control(self, frame):
        if frame.campaign is None:
            return ()
        self.frame = frame
        if self.row["level"] != "water" or self.row["replay"] != "0":
            raise ValueError("expected original Dragonfly Dungeon gameplay")
        if self.f("lives") < (1 if self.can_respawn else 2):
            raise ValueError("too many deaths in Dragonfly Dungeon")
        return next(self.plan, None)

    def first_stone(self):
        yield from self.steer((-39.35, -13.79), 1.15, jump=True, maximum=4.25)
        # The earned approach lands closer to the sinking edge. Jump again
        # before Max loses his footing in the current.
        yield from self.steer((-39.23, -14.56), .27)

    def stone_jump(self, x, z, duration):
        if z == -17.91:
            yield from self.steer((x, z), 1.22, jump=True, maximum=4.45)
        else:
            yield from super().stone_jump(x, z, duration)

    def play(self):
        yield from super().play()
        self.can_respawn = True
        straight = getattr(self, "straight_strikes", False)
        # Straight strikes reach the pit guards from slightly farther out.
        gap = 1.18 if straight else 1.13
        for name in ("NICKPIT1", "NICKPIT2"):
            self.phase = f"defeating {name}"
            yield from punch_guard(self, name, 95, gap=gap, straight=straight)
            self.checkpoint(f"defeated {name}")
        yield from self.hold(3)
        self.checkpoint("finished the original NICKPIT battle")


control = DragonflyCampaignWest().control
