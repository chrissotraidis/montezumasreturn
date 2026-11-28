"""Take the west key and return through the original NICKPIT exit to TSQUARE."""
from dataclasses import replace

from fixtures.dragonfly_campaign_return import DragonflyCampaignReturn
from fixtures.dragonfly_n64_lifts import DragonflyN64Lifts, ENTITY_NAMES as LIFT_ENTITIES


class DragonflyWestApproach(DragonflyN64Lifts):
    def play(self):
        yield from super().play()
        yield from self.aim(0)


class DragonflyN64WestReturn(DragonflyCampaignReturn, DragonflyWestApproach):
    opening_pearls = DragonflyN64Lifts.opening_pearls
    enter_zing = DragonflyN64Lifts.enter_zing
    reach_write = DragonflyN64Lifts.reach_write
    write_disc = DragonflyN64Lifts.write_disc

    def control(self, frame):
        if frame.campaign and frame.campaign["rope_horizontal"] == "1":
            frame = replace(frame, campaign={**frame.campaign, "locomotion": "5"})
        return super().control(frame)


ENTITY_NAMES = (*LIFT_ENTITIES, "NICKPIT1", "NICKPIT2", "PITFLOOR", "PITWALK", "PITJUMP")
control = DragonflyN64WestReturn().control
